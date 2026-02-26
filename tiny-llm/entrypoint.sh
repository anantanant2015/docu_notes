#!/bin/sh
set -e

MODEL_PATH="${TINYLLAMA_MODEL_PATH:-/models/mistral-tiny-q4.gguf}"
MODEL_URL="${TINYLLAMA_MODEL_URL:-https://huggingface.co/Second-state/Mistral-tiny-500M-GGUF/resolve/main/mistral-tiny-q4.gguf}"
PORT="${TINYLLAMA_PORT:-8080}"
CTX_SIZE="${TINYLLAMA_CTX_SIZE:-1024}"
BATCH_SIZE="${TINYLLAMA_BATCH_SIZE:-64}"
THREADS="${TINYLLAMA_THREADS:-2}"

mkdir -p "$(dirname "$MODEL_PATH")"

if [ ! -f "$MODEL_PATH" ]; then
  echo "[tiny-llm] model not found at $MODEL_PATH, downloading..."
  curl -L "$MODEL_URL" -o "$MODEL_PATH"
fi

echo "[tiny-llm] starting llama-server on port $PORT"
exec /usr/local/bin/llama-server \
  -m "$MODEL_PATH" \
  --port "$PORT" \
  --ctx-size "$CTX_SIZE" \
  --batch-size "$BATCH_SIZE" \
  --threads "$THREADS" \
  --n-gpu-layers 0 \
  "$@"
