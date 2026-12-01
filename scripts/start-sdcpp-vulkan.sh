#!/usr/bin/env bash
# Starts stable-diffusion.cpp's server on Vulkan with an Automatic1111-compatible
# API, so Matrix Studio can use it as the "Automatic1111 / Forge" engine.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SDCPP_BIN="${SDCPP_BIN:-$ROOT/Data/Engines/StableDiffusionCpp/src/build/bin/sd-server}"
MODELS="${SDCPP_MODELS:-$ROOT/Data/Models}"
MODEL="${SDCPP_MODEL:-$(find "$MODELS/StableDiffusion" -maxdepth 1 -name '*.safetensors' | sort | head -n 1)}"
# vulkan0 and vulkan1 are the two RX 5600 XT cards; vulkan2 is the Intel iGPU.
BACKEND="${SDCPP_BACKEND:-vulkan0}"
PORT="${SDCPP_PORT:-7860}"
[[ -x "$SDCPP_BIN" ]] || { echo "Falta $SDCPP_BIN. Compila stable-diffusion.cpp con -DSD_VULKAN=ON." >&2; exit 1; }
[[ -f "$MODEL" ]] || { echo "No hay checkpoint en $MODELS/StableDiffusion." >&2; exit 1; }
mkdir -p "$ROOT/Runtime/sdcpp"
cd "$ROOT/Runtime/sdcpp"
exec "$SDCPP_BIN" --listen-ip 127.0.0.1 --listen-port "$PORT" \
  --model-dir "$MODELS" --lora-model-dir "$MODELS/Lora" \
  -m "$MODEL" --backend "$BACKEND" "$@"
