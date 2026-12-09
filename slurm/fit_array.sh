#!/bin/bash
#SBATCH -A pi_adowney_olin_edu
#SBATCH -p cpu,cpu-preempt
#SBATCH --requeue
#SBATCH -q normal
#SBATCH -c 4
#SBATCH --mem=6G      # provisional: resize to about 1.5x the peak from sacct
#SBATCH -t 02:00:00   # provisional: resize from a smoke task, then sacct (about 2x the longest task)
#SBATCH -J hw_fit
#SBATCH -o logs/slurm-fit-%A_%a.out
#
# Conventions: ~/.claude/skills/unity/SKILL.md (cpu-preempt with --requeue; fits are idempotent).
# One fit per array task; each line of the list is the argument string for scripts/fit_binary.py,
# e.g. "--variant APC --data S3". No %N throttle (CultureWar unity_workflow.md: QoS normal).
#   N=$(grep -cvE '^\s*(#|$)' slurm/synthetic.txt)
#   sbatch --array=0-$((N-1)) slurm/fit_array.sh slurm/synthetic.txt
# Env overrides: HW_TUNE HW_DRAWS HW_SEED
set -euo pipefail
HW_ROOT="${HW_ROOT:-/work/pi_adowney_olin_edu/HomophobiaWVS}"
# shellcheck source=/dev/null
source "${HW_ROOT}/slurm/hwvs_env.sh"
hw_activate
hw_stamp
ARGS="$(hw_line_from_list "${1:?list file}" "${SLURM_ARRAY_TASK_ID:?need --array}")"
echo "FIT=${ARGS}"
# shellcheck disable=SC2086
python scripts/fit_binary.py ${ARGS} --tune "${HW_TUNE}" --draws "${HW_DRAWS}" --sampler-seed "${HW_SEED}"
