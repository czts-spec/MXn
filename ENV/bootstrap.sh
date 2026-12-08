#!/usr/bin/env bash
# One-shot environment setup for a fresh Claude sandbox (Ubuntu, no root needed for conda part).
# usage: bash ENV/bootstrap.sh && source ENV/env.sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
pip install --break-system-packages -q ase scipy numpy spglib phonopy matplotlib 2>&1 | tail -1 || true
export MAMBA_ROOT_PREFIX="$HOME/mamba"
if [ ! -x "$HOME/micromamba" ]; then
  curl -sL -o "$HOME/micromamba" https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-linux-64
  chmod +x "$HOME/micromamba"
fi
if [ ! -x "$MAMBA_ROOT_PREFIX/envs/qe/bin/pw.x" ]; then
  "$HOME/micromamba" create -y -q -n qe -c conda-forge qe      # QE 7.x prebuilt (apt QE 6.7 is BROKEN: crashes on any pseudopotential)
fi
echo "bootstrap done: $("$MAMBA_ROOT_PREFIX/envs/qe/bin/pw.x" -h 2>&1 | head -1 | cut -c1-60)"; echo "now: source $ROOT/ENV/env.sh"
