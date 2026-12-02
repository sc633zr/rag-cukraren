import json
import os
import queue
import sys
import threading
import time
import webbrowser
from collections import Counter
from contextlib import asynccontextmanager 
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PYTHON = ROOT / ".venv" / "bin" / "python"

if __name__ == "__main__" and VENV_PYTHON.exists() and Path(sys.prefix).resolve() != ROOT / ".venv":
    os.execv(VENV_PYTHON, [str(VENV_PYTHON), str(ROOT / "server.py")])

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

sys.path.insert(0, str(ROOT / "src"))
from config import EMBED_MODEL, LLM_MODEL, LLM_NAME, PORT
import ollama_server
from ingest import list_documents
from llm import chat, ollama_status, warm_up
from rag import RAG

@asynccontextmanager
async def lifespan(_: FastAPI):
    """Spolu so serverom sa spustí aj zastaví Ollama."""
    ollama = ollama_server.start()
    threading.Thread(target=warm_up, daemon=True).start()
    url = f"http://localhost:{PORT}"
    print(f"RAG Cukráreň beží na {url} ", flush=True)
    threading.Timer(1.0, webbrowser.open, [url]).start()    # otvorí stránku v prehliadači
    try:
        yield
    finally:
        ollama_server.stop(ollama)


app = FastAPI(title="RAG Cukráreň", lifespan=lifespan)
app.mount("/vendor", StaticFiles(directory=ROOT / "web" / "vendor"), name="vendor")

rag = RAG()
llm_lock = threading.Lock()

SUGGESTED = [
    "Čo máte v ponuke?",
    "Koľko stojí tiramisu?",
    "Z čoho je tiramisu?",
    "Aké plnky do tort si môžem vybrať?",
    "Máte aj bezlepkové torty?",
    "Ako môžem zaplatiť?",
    "Koľko stojí cheesecake?",
    "Aké alergény má čokoládová plnka do torty?",
]


def concept_docs(concept: str, limit: int = 3) -> list[dict]:
    hits = [c for c in rag.chunks if concept in c["concepts"]]
    per_doc = Counter(c["source"] for c in hits)
    return [{"source": s, "count": n,
             "sample": next(c for c in hits if c["source"] == s)["text"][:260]} for s, n in per_doc.most_common(limit)]


def sse(event: str, data) -> str:    # odosielanie správ zo servera
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/", response_class=HTMLResponse)
def index():
    return (ROOT / "web" / "index.html").read_text(encoding="utf-8")


@app.get("/api/info")
def info():
    ok, models = ollama_status()
    return {"ollama": ok, "llm": LLM_NAME,
            "llm_ready": any(m.startswith(LLM_MODEL) for m in models),
            "embed_ready": any(m.startswith(EMBED_MODEL) for m in models),
            "suggested": SUGGESTED}


@app.get("/api/menu")
def menu():
    """Ponuka cukrárne = produkty s cenou v ontológii (+ hmotnosť a zloženie)."""
    out = []
    for item in rag._offer():
        match = rag.catalog.find(item["name"])
        out.append({"name": item["name"], "price": item["price"], "weight": item["weight"],
                    "ingredients": item["ingredients"],
                    "has_allergens": any(p.allergens is not None for p in match.exact + match.partial)})
    return sorted(out, key=lambda x: x["name"])


class AskBody(BaseModel):
    question: str
    history: list[dict] = []


@app.post("/api/ask")
def ask(body: AskBody):
    question = body.question.strip()
    if not question:
        raise HTTPException(400, "Prázdna otázka")

    def stream():
        t0 = time.perf_counter()
        try:
            yield sse("stage", {"stage": "retrieve"})
            plan = rag.prepare(question, body.history)
            concepts, hits = plan.concepts, plan.sources
            neigh = sorted(rag.onto.neighbours(concepts) - set(concepts))
            yield sse("concepts", {"concepts": concepts, "neighbours": neigh,
                                   "sk": {c: rag.onto.labels_sk.get(c, "") for c in concepts + neigh}})
            sem = set(rag._sem_facts)
            yield sse("facts", {"facts": [{"text": f, "semantic": f in sem} for f in plan.facts.splitlines()
                                          if f != "(žiadne)"]})
            yield sse("sources", {"sources": [
                {"source": h.source, "page": h.page, "text": h.text,
                 "cos": round(h.cosine, 3), "bm25": round(h.bm25, 2), "ranks": h.ranks, "concepts": h.concepts}
                for h in hits]})
            t_ret = time.perf_counter() - t0

            yield sse("stage", {"stage": "generate", "retrieve_s": round(t_ret, 1)})
            n_tok, t_first = 0, None
            parts = queue.Queue()

            def generate():
                try:
                    if plan.messages:
                        with llm_lock:
                            for part in chat(plan.messages, stream=True):
                                parts.put(("token", part))
                        if plan.appendix:                    # presné údaje pod odpoveďou modelu
                            parts.put(("token", "\n\n" + plan.appendix))
                    else:
                        parts.put(("token", plan.text))
                except Exception as e:  
                    parts.put(("error", e))
                parts.put(("end", None))

            threading.Thread(target=generate, daemon=True).start()
            while True:
                try:
                    kind, part = parts.get(timeout=15)
                except queue.Empty:
                    yield ": ping\n\n"
                    continue
                if kind == "end":
                    break
                if kind == "error":
                    raise part
                if part:
                    if t_first is None:
                        t_first = time.perf_counter()
                    n_tok += 1
                    yield sse("token", {"t": part})
            t_end = time.perf_counter()
            gen_s = (t_end - t_first) if t_first else 0
            yield sse("done", {"total_s": round(t_end - t0, 1),
                               "tok_per_s": round(n_tok / gen_s, 1) if gen_s else 0,
                               "model": LLM_NAME if plan.messages else "bez jazykového modelu"})
        except Exception as e:  
            yield sse("error", {"message": str(e)})

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/graph")
def graph(min_mentions: int = 2):
    g = rag.onto.graph
    nodes = [{"id": n, "label": n, "kind": d.get("kind", "class"), "sk": rag.onto.labels_sk.get(n, ""),
              "data": d.get("data", {})} for n, d in g.nodes(data=True)]
    edges = [{"from": s, "to": o, "label": d.get("label", ""), "kind": d.get("kind", "relation")}
             for s, o, d in g.edges(data=True)]
    per_doc: dict[str, Counter] = {}
    for c in rag.chunks:
        per_doc.setdefault(c["source"], Counter()).update(c["concepts"])
    docs = []
    for doc, cnt in per_doc.items():
        docs.append({"id": "doc:" + doc, "label": doc})
        edges += [{"from": "doc:" + doc, "to": k, "label": "", "kind": "mentions", "value": n}
                  for k, n in cnt.items() if n >= min_mentions and k in g]
    return {"nodes": nodes, "docs": docs, "edges": edges}


@app.get("/api/concept/{name}")
def concept(name: str):
    if name.startswith("doc:"):
        doc = name[4:]
        cnt = Counter(k for c in rag.chunks if c["source"] == doc for k in c["concepts"])
        return {"name": doc, "kind": "document", "concepts": cnt.most_common(12),
                "chunks": sum(c["source"] == doc for c in rag.chunks)}
    if name not in rag.onto.graph:
        raise HTTPException(404, "Neznámy pojem")
    d = rag.onto.graph.nodes[name]
    return {"name": name, "kind": d.get("kind"), "sk": rag.onto.labels_sk.get(name, ""),
            "data": d.get("data", {}), "facts": rag.onto.facts.get(name, []),
            "docs": concept_docs(name)}


@app.get("/api/docs")
def docs():
    out = []
    for p in list_documents():
        chunks = [c for c in rag.chunks if c["source"] == p.name]
        cnt = Counter(k for c in chunks for k in c["concepts"])
        out.append({"name": p.name, "size_kb": round(p.stat().st_size / 1024),
                    "pages": max((c["page"] for c in chunks), default=0), "chunks": len(chunks),
                    "concepts": [k for k, _ in cnt.most_common(8)]})
    return out


@app.get("/api/pdf/{name}")
def pdf(name: str):
    allowed = {p.name: p for p in list_documents()}
    if name not in allowed:
        raise HTTPException(404, "Dokument neexistuje")
    return FileResponse(allowed[name], media_type="application/pdf" if name.endswith(".pdf") else None)


if __name__ == "__main__":
    import socket
    import uvicorn

    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", PORT)) == 0:
            sys.exit(f"Port {PORT} je obsadený (aplikácia už beží?). Zastavenie: ./stop.sh")
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning", timeout_graceful_shutdown=5)
