#!/usr/bin/env bash
# Cluster environment — paths aligned with the site sample.sh (GROMACS + OpenMPI).
# Source from run_all_md_pipeline_36_slurm.sh or the SLURM wrapper.
#
# Fixes "opal_init:startup:internal-failure" + help files under /usr/lib64/openmpi:
# - Point OpenMPI at the intended install (OPAL_PREFIX).
# - Prepend this OpenMPI's lib dirs; optionally strip system /usr/lib64/openmpi from LD_LIBRARY_PATH.
# - grompp uses serial GROMPP_BIN (gmx_d), not gmx_mpi_d.

export GROMACS_SOFT_ROOT="${GROMACS_SOFT_ROOT:-/home/soft/gromacs2024}"
export MPIRUN_PREFIX="${MPIRUN_PREFIX:-/soft/libraries/openmpi/3.1.6}"

# OpenMPI must resolve components and help text from THIS tree, not /usr/lib64/openmpi
export OPAL_PREFIX="${MPIRUN_PREFIX}"
export OMPI_HOME="${MPIRUN_PREFIX}"

# Remove system OpenMPI library dirs from LD_LIBRARY_PATH (they often win via ordering / rpath).
_strip_system_openmpi_from_ld() {
  local old="${LD_LIBRARY_PATH:-}"
  [[ -z "${old}" ]] && return 0
  local new=""
  local IFS=':'
  local -a parts
  read -ra parts <<< "${old}"
  local p
  for p in "${parts[@]}"; do
    [[ -z "${p}" ]] && continue
    case "${p}" in
      *"/usr/lib64/openmpi"* | *"/usr/lib/openmpi"* ) continue ;;
    esac
    if [[ -z "${new}" ]]; then
      new="${p}"
    else
      new="${new}:${p}"
    fi
  done
  export LD_LIBRARY_PATH="${new}"
}

if [[ "${STRIP_SYSTEM_OPENMPI_LD:-1}" == "1" ]]; then
  _strip_system_openmpi_from_ld
fi

# OpenMPI + GROMACS libs first (order: MPI lib64, MPI lib, GROMACS libs)
_ompi_ld=""
for _ompi_lib in "${MPIRUN_PREFIX}/lib64" "${MPIRUN_PREFIX}/lib"; do
  if [[ -d "${_ompi_lib}" ]]; then
    _ompi_ld="${_ompi_ld:+${_ompi_ld}:}${_ompi_lib}"
  fi
done
export LD_LIBRARY_PATH="${GROMACS_SOFT_ROOT}/libs:${_ompi_ld}${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}"

export PATH="${MPIRUN_PREFIX}/bin:${GROMACS_SOFT_ROOT}/gromacs/bin:${PATH}"

# mdrun (MPI, double precision) — matches sample.sh
export GMX_CLUSTER_BIN="${GMX_CLUSTER_BIN:-${GROMACS_SOFT_ROOT}/gromacs/bin/gmx_mpi_d}"

# grompp: serial — NOT gmx_mpi_d
if [[ -n "${GROMPP_BIN:-}" ]]; then
  :
elif [[ -x "${GROMACS_SOFT_ROOT}/gromacs/bin/gmx_d" ]]; then
  export GROMPP_BIN="${GROMACS_SOFT_ROOT}/gromacs/bin/gmx_d"
elif [[ -x "${GROMACS_SOFT_ROOT}/gromacs/bin/gmx" ]]; then
  export GROMPP_BIN="${GROMACS_SOFT_ROOT}/gromacs/bin/gmx"
else
  export GROMPP_BIN="${GMX_CLUSTER_BIN}"
fi

export MPIRUN_BIN="${MPIRUN_BIN:-${MPIRUN_PREFIX}/bin/mpirun}"
