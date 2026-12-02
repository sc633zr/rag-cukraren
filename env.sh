# Nastavenie prostredia: všetko ostáva v priečinku projektu.
# Použitie: source env.sh
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export PATH="$ROOT/tools/bin:$ROOT/tools/ollama:$PATH"
export OLLAMA_MODELS="$ROOT/models"
export OLLAMA_HOST="127.0.0.1:11434"
export OLLAMA_NO_CLOUD=1
export UV_CACHE_DIR="$ROOT/tools/cache/uv"
export UV_PYTHON_INSTALL_DIR="$ROOT/tools/python"
export UV_PYTHON_PREFERENCE=only-managed
export UV_PYTHON_INSTALL_BIN=0
