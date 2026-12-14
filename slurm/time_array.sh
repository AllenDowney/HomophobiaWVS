#!/bin/bash
#SBATCH -p cpu,cpu-preempt
#SBATCH --requeue
#SBATCH -q normal
#SBATCH -c 4
#SBATCH --mem=3G      # time-only fits: seconds each
#SBATCH -t 00:20:00
#SBATCH -J hw_time
#SBATCH -o logs/slurm-time-%A_%a.out
#
# Conventions: ~/.claude/skills/unity/SKILL.md (cpu-preempt with --requeue; fits are idempotent).
# One fit per array task; each line of the list is the argument string for scripts/fit_time.py,
# e.g. "--country Japan --tune 4000 --draws 2000". No %N throttle (CultureWar unity_workflow.md: QoS normal).
#   N=$(grep -cvE '^\s*(#|$)' slurm/time.txt)
#   sbatch --array=0-$((N-1)) slurm/time_array.sh slurm/time.txt
set -euo pipefail
HW_ROOT="${HW_ROOT:-${SLURM_SUBMIT_DIR:?submit from the sandbox root}}"   # the account is the Slurm default
# shellcheck source=/dev/null
source "${HW_ROOT}/slurm/hwvs_env.sh"
hw_activate
hw_stamp
ARGS="$(hw_line_from_list "${1:?list file}" "${SLURM_ARRAY_TASK_ID:?need --array}")"
echo "FIT=${ARGS}"
# shellcheck disable=SC2086
python scripts/fit_time.py ${ARGS}
