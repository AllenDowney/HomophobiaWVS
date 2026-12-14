#!/bin/bash
#SBATCH -p cpu,cpu-preempt
#SBATCH --requeue
#SBATCH -q normal
#SBATCH -c 4
#SBATCH --mem=6G      # 55 countries x 43 years of D, 320 surveys
#SBATCH -t 02:00:00
#SBATCH -J hw_time_hier
#SBATCH -o logs/slurm-time-hier-%j.out
#
# The hierarchical time model for the review figures (ivs/models/time_hier.py). One fit; arguments pass through:
#   sbatch slurm/time_hier.sh --tune 6000 --draws 6000 --target-accept 0.97   (35 minutes)
set -euo pipefail
HW_ROOT="${HW_ROOT:-${SLURM_SUBMIT_DIR:?submit from the sandbox root}}"   # the account is the Slurm default
# shellcheck source=/dev/null
source "${HW_ROOT}/slurm/hwvs_env.sh"
hw_activate
hw_stamp
python scripts/fit_time_hier.py "$@"
