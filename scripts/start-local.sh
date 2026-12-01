#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export MATRIX_STUDIO_DATA_DIR="${MATRIX_STUDIO_DATA_DIR:-$ROOT/Runtime}"
export MATRIX_STUDIO_COMFY_DIR="${MATRIX_STUDIO_COMFY_DIR:-$ROOT/Data/Engines/ComfyUI}"
export MATRIX_STUDIO_COMFY_PYTHON="${MATRIX_STUDIO_COMFY_PYTHON:-$MATRIX_STUDIO_COMFY_DIR/venv/bin/python}"
# Override with 0 after installing and validating a compatible GPU backend.
export MATRIX_STUDIO_COMFY_CPU="${MATRIX_STUDIO_COMFY_CPU:-1}"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}"
mkdir -p "$MATRIX_STUDIO_DATA_DIR"
cd "$ROOT"
exec "$MATRIX_STUDIO_COMFY_PYTHON" MatrixStudio/server.py "$@"
