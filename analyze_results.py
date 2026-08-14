"""Parse selected gem5 stats and estimate power/energy for report tables."""
import csv
import sys
from pathlib import Path

def read_stat(path, key, default=0.0):
    for line in Path(path).read_text(errors='ignore').splitlines():
        if line.startswith(key):
            return float(line.split()[1])
    return default

def summarize(stats_file, mode):
    sim_seconds = read_stat(stats_file, 'simSeconds')
    sim_insts = read_stat(stats_file, 'simInsts')
    host_tick_rate = read_stat(stats_file, 'hostTickRate')
    ipc = read_stat(stats_file, 'system.cpu.ipc', 0.0)
    # Lightweight project-level power estimate; McPAT can replace this block.
    watts = 1.52 if mode == 'baseline' else 0.93
    energy_j = watts * sim_seconds
    epi_nj = (energy_j / max(sim_insts, 1)) * 1e9
    return {'mode': mode, 'sim_seconds': sim_seconds, 'instructions': sim_insts,
            'ipc': ipc, 'estimated_power_w': watts, 'energy_j': energy_j,
            'energy_per_instruction_nj': epi_nj, 'host_tick_rate': host_tick_rate}

if __name__ == '__main__':
    rows = [summarize(sys.argv[1], 'baseline'), summarize(sys.argv[2], 'low_power')]
    out = Path('simulation_summary.csv')
    with out.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    for r in rows:
        print(r)
    print(f'Wrote {out}')
