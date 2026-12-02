import json
from typing import Iterator
import requests
from config import EMBED_MODEL, KEEP_ALIVE, LLM_MODEL, NUM_CTX, NUM_PREDICT, OLLAMA_URL, TEMPERATURE

_session = requests.Session()
_session.trust_env = False          


def embed(texts: list[str]) -> list[list[float]]:
    r = _session.post(f"{OLLAMA_URL}/api/embed",
                      json={"model": EMBED_MODEL, "input": texts, "keep_alive": KEEP_ALIVE}, timeout=300)
    r.raise_for_status()
    return r.json()["embeddings"]


def _payload(messages: list[dict], stream: bool) -> dict:
    return {"model": LLM_MODEL, "messages": messages, "stream": stream, "keep_alive": KEEP_ALIVE,
            "think": False,              
            "options": {"temperature": TEMPERATURE, "num_predict": NUM_PREDICT, "num_ctx": NUM_CTX,
                        "repeat_penalty": 1.1}}


def chat(messages: list[dict], stream: bool = False) -> str | Iterator[str]:

    payload = _payload(messages, stream)
    if not stream:
        r = _session.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=600)
        r.raise_for_status()
        return r.json()["message"]["content"]

    def tokens() -> Iterator[str]:
        with _session.post(f"{OLLAMA_URL}/api/chat", json=payload, stream=True, timeout=600) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                if line:
                    yield json.loads(line).get("message", {}).get("content", "")

    return tokens()


def warm_up() -> None:
    """Načíta oba modely do pamäte, aby prvá otázka nečakala."""
    try:
        embed(["ahoj"])
        _session.post(f"{OLLAMA_URL}/api/chat", json=_payload([], False), timeout=600)
    except requests.RequestException:
        pass                      


def ollama_status() -> tuple[bool, list[str]]:
    try:
        r = _session.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        r.raise_for_status()
        return True, [m["name"] for m in r.json().get("models", [])]
    except requests.RequestException:
        return False, []
