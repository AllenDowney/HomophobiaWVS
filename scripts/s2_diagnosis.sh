#!/bin/bash
# S2 sampler diagnosis (model_plan.md): one change at a time, M1 on synthetic S2, local, under the memory cap.
cd "$(dirname "$0")/.."
run() { systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 --quiet .venv/bin/python scripts/fit_binary.py --variant M1 --data S2 "$@" 2>&1 | grep -v -i warn | tail -1; }
run --old-d --noncentered-g --tune 1500 --tag a_baseline
run --noncentered-g --tune 1500 --tag b_dfix
run --tune 1500 --tag c_dfix_gc
run --tune 4000 --tag d_tune4000
run --tune 16000 --tag e_tune16000
