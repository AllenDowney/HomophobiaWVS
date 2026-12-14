#!/bin/bash
#SBATCH -p cpu,cpu-preempt
#SBATCH --requeue
#SBATCH -q normal
#SBATCH -c 4
#SBATCH --mem=6G      # smoke task peak 3.8 GB (with warmup kept); warmup no longer kept
#SBATCH -t 01:30:00   # smoke task (tune 4000, 1000 draws): 9 min; tune 16000 + 4000 draws est. ~35 min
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
HW_ROOT="${HW_ROOT:-${SLURM_SUBMIT_DIR:?submit from the sandbox root}}"   # the account is the Slurm default
# shellcheck source=/dev/null
source "${HW_ROOT}/slurm/hwvs_env.sh"
hw_activate
hw_stamp
ARGS="$(hw_line_from_list "${1:?list file}" "${SLURM_ARRAY_TASK_ID:?need --array}")"
echo "FIT=${ARGS}"
# shellcheck disable=SC2086
TUNE_ARG=(--tune "${HW_TUNE}"); [[ "${ARGS}" == *"--tune "* ]] && TUNE_ARG=()
python scripts/fit_binary.py ${ARGS} "${TUNE_ARG[@]}" --draws "${HW_DRAWS}" --sampler-seed "${HW_SEED}"
