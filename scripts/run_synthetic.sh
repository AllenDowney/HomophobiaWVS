#!/bin/bash
# Synthetic checks S1-S9 (S6 waits for the ordinal model), two lanes in parallel, each under the memory cap.
cd "$(dirname "$0")/.."
run() { systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 --quiet .venv/bin/python scripts/fit_binary.py "$@" 2>&1 | grep -v -i warn | tail -1; }
lane1() { run --variant M1 --data S1; run --variant APC --data S1; run --variant M2 --data S1; run --variant M1 --data S4 --house-region; run --variant M1 --data S5; run --variant M1 --data S8; }
lane2() { run --variant M2 --data S2; run --variant APC --data S2; run --variant M1 --data S2; run --variant APC --data S3; run --variant APC --data S7; run --variant APC --data S9; }
lane1 > data/models/lane1.log & lane2 > data/models/lane2.log & wait
echo done
