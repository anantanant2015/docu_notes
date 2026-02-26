#!/bin/sh
set -e

MODEL_PATH="${TINYLLAMA_MODEL_PATH:-/models/mistral-tiny-q4.gguf}"
MODEL_URL="${TINYLLAMA_MODEL_URL:-https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF/resolve/main/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf}"
PORT="${TINYLLAMA_PORT:-8080}"
CTX_SIZE="${TINYLLAMA_CTX_SIZE:-1024}"
BATCH_SIZE="${TINYLLAMA_BATCH_SIZE:-64}"
THREADS="${TINYLLAMA_THREADS:-2}"

mkdir -p "$(dirname "$MODEL_PATH")"

if [ ! -f "$MODEL_PATH" ]; then
  echo "[tiny-llm] model not found at $MODEL_PATH, downloading..."
  curl -fL --retry 3 "$MODEL_URL" -o "$MODEL_PATH"
fi

MAGIC="$(head -c 4 "$MODEL_PATH" 2>/dev/null || true)"
if [ "$MAGIC" != "GGUF" ]; then
  echo "[tiny-llm] invalid model file at $MODEL_PATH (expected GGUF header)"
  rm -f "$MODEL_PATH"
  exit 1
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
