import os
import signal
import subprocess
import time
from urllib.parse import urlparse

from config import OLLAMA_URL, ROOT
from llm import ollama_status

BINARY = ROOT / "tools" / "ollama" / "ollama"
LOG_FILE = ROOT / "tools" / "ollama.log"
START_TIMEOUT = 60      


def start() -> subprocess.Popen | None:
    """Spustí Ollamu, ak ešte nebeží"""
    if ollama_status()[0]:
        return None
    if not BINARY.exists():
        print(f"Ollama sa nenašla: {BINARY} (pozri README, Inštalácia).")
        return None
    home = ROOT / "tools" / "home"
    home.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "HOME": str(home), "OLLAMA_MODELS": str(ROOT / "models"),
           "OLLAMA_HOST": urlparse(OLLAMA_URL).netloc, "OLLAMA_NO_CLOUD": "1"}
    with LOG_FILE.open("w") as log:
        # vlastná skupina procesov: pri zastavení sa ukončia aj procesy s modelmi
        process = subprocess.Popen([str(BINARY), "serve"], env=env, stdout=log, stderr=log, start_new_session=True)
    deadline = time.monotonic() + START_TIMEOUT
    while not ollama_status()[0]:
        if process.poll() is not None or time.monotonic() > deadline:
            print(f"Ollamu sa nepodarilo spustiť, podrobnosti: {LOG_FILE}")
            break
        time.sleep(0.5)
    return process


def stop(process: subprocess.Popen | None) -> None:
    """Zastaví Ollamu a uvoľní modely z pamäte."""
    if process is None or process.poll() is not None:
        return
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
