# Shared Unity / Slurm paths for HomophobiaWVS (sourced by job scripts).
# Adapted from CultureWar 408bb44 slurm/cw_env.sh. Own conda env (HomophobiaWVS), not CultureWar's.
: "${HW_ROOT:=${SLURM_SUBMIT_DIR:?submit from the sandbox root}}"
: "${HW_WORK:=$(dirname "${HW_ROOT}")}"   # the sandbox sits in the work folder
: "${HW_CONDA:=${HW_WORK}/miniforge3}"
# Production sampling defaults (CultureWar Task 156: adaptation is the lever).
: "${HW_TUNE:=4000}"
: "${HW_DRAWS:=4000}"
: "${HW_SEED:=0}"
hw_activate() {
  export TMPDIR="${HW_WORK}/tmp"
  mkdir -p "$TMPDIR" "${HW_ROOT}/logs" "${HW_ROOT}/data/models"
  # shellcheck source=/dev/null
  source "${HW_CONDA}/etc/profile.d/conda.sh"
  conda activate HomophobiaWVS
  cd "${HW_ROOT}"
}
hw_stamp() {
  echo "HOST=$(hostname) DATE=$(date -Is) SLURM_JOB_ID=${SLURM_JOB_ID:-na} TASK=${SLURM_ARRAY_TASK_ID:-na} CPUS=${SLURM_CPUS_ON_NODE:-na}"
  [[ -f "${HW_ROOT}/UNITY_SYNC_STAMP" ]] && cat "${HW_ROOT}/UNITY_SYNC_STAMP" || echo "UNITY_SYNC_STAMP missing: push first"
  python -c "import pymc, nutpie, arviz; print('pymc', pymc.__version__, 'nutpie', nutpie.__version__, 'arviz', arviz.__version__)"
}
hw_line_from_list() {   # list_file task_id -> that line (0-based, skipping blanks and comments)
  mapfile -t lines < <(grep -vE '^\s*(#|$)' "$1")
  (( $2 >= 0 && $2 < ${#lines[@]} )) || { echo "task $2 out of range (n=${#lines[@]}) for $1" >&2; exit 1; }
  echo "${lines[$2]}"
}
