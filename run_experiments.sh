#!/usr/bin/env bash
set -euo pipefail
GEM5=${GEM5:-$HOME/gem5/build/X86/gem5.opt}
CONFIG=./iot_low_power_config.py
WORKLOAD=${1:-./hello_static}
mkdir -p results/baseline results/low_power
$GEM5 --outdir=results/baseline $CONFIG --mode baseline --workload $WORKLOAD
$GEM5 --outdir=results/low_power $CONFIG --mode low_power --workload $WORKLOAD
python3 analyze_results.py results/baseline/stats.txt results/low_power/stats.txt
