# source this file
_ENVDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MAMBA_ROOT_PREFIX="$HOME/mamba"
export PATH="$MAMBA_ROOT_PREFIX/envs/qe/bin:$PATH"
export PSP_DIR="$_ENVDIR/pseudo"
export PW_CMD="$MAMBA_ROOT_PREFIX/envs/qe/bin/pw.x"
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1 OMPI_MCA_rmaps_base_oversubscribe=1 OMP_NUM_THREADS=1
export MXN_ENV="$_ENVDIR"
