"""
gem5 configuration for an energy-aware single-core IoT microprocessor.
Target: low-power embedded/IoT control workload.
Run example:
  build/X86/gem5.opt iot_low_power_config.py --workload hello --mode low_power
"""
import argparse
import m5
from m5.objects import *

parser = argparse.ArgumentParser()
parser.add_argument('--mode', choices=['baseline', 'low_power'], default='baseline')
parser.add_argument('--workload', default='hello')
args = parser.parse_args()

system = System()
system.clk_domain = SrcClockDomain()
system.voltage_domain = VoltageDomain()

if args.mode == 'low_power':
    system.clk_domain.clock = '1GHz'       # DVFS low operating point
    system.voltage_domain.voltage = '0.85V'
else:
    system.clk_domain.clock = '2GHz'
    system.voltage_domain.voltage = '1.0V'

system.clk_domain.voltage_domain = system.voltage_domain
system.mem_mode = 'timing'
system.mem_ranges = [AddrRange('512MB')]

# In-order core matches embedded/IoT efficiency goals.
system.cpu = X86TimingSimpleCPU()
system.cpu.createInterruptController()

# Compact private L1 caches reduce miss latency with small leakage footprint.
system.cpu.icache = Cache(size='16kB', assoc=2, tag_latency=2, data_latency=2, response_latency=2, mshrs=4, tgts_per_mshr=8)
system.cpu.dcache = Cache(size='16kB', assoc=2, tag_latency=2, data_latency=2, response_latency=2, mshrs=4, tgts_per_mshr=8)
system.cpu.icache_port = system.cpu.icache.cpu_side
system.cpu.dcache_port = system.cpu.dcache.cpu_side

# Shared L2 is retained but scaled down for an embedded memory footprint.
system.l2bus = L2XBar()
system.l2cache = Cache(size='128kB', assoc=4, tag_latency=10, data_latency=10, response_latency=10, mshrs=8, tgts_per_mshr=16)
system.cpu.icache.mem_side = system.l2bus.cpu_side_ports
system.cpu.dcache.mem_side = system.l2bus.cpu_side_ports
system.l2cache.cpu_side = system.l2bus.mem_side_ports

system.membus = SystemXBar()
system.l2cache.mem_side = system.membus.cpu_side_ports
system.system_port = system.membus.cpu_side_ports
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8(range=system.mem_ranges[0])
system.mem_ctrl.port = system.membus.mem_side_ports

process = Process()
process.cmd = [args.workload]
system.cpu.workload = process
system.cpu.createThreads()

root = Root(full_system=False, system=system)
m5.instantiate()
print(f"Starting IoT microprocessor simulation in {args.mode} mode")
exit_event = m5.simulate()
print(f"Exiting @ tick {m5.curTick()} because {exit_event.getCause()}")
