import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import EMBED_MODEL, TOP_K
from rag import RAG
from run_questions import QUESTIONS

CONFIGS = [  # (názov, vektor, bm25)
    ("iba vektor", True, False),
    ("vektor + BM25", True, True),
]


def evaluate(rag: RAG, k=TOP_K):
    docs_in_index = {c["source"] for c in rag.chunks}
    rows = []
    for name, v, b in CONFIGS:
        hits, rr, n, per_q = 0, 0.0, 0, []
        for cat, q, expected in QUESTIONS:
            exp = [e for e in expected if e in docs_in_index]
            if not exp:
                continue  # otázka bez dokumentu (alebo dokument nie je v tomto indexe)
            _, found = rag.retrieve(q, k=k, use_vector=v, use_bm25=b)
            srcs = [h.source for h in found]
            pos = next((i for i, s in enumerate(srcs, 1) if s in exp), None)
            n += 1
            hits += pos is not None
            rr += 1 / pos if pos else 0
            per_q.append("✅" if pos else "❌")
        rows.append((name, n, hits / n if n else 0, rr / n if n else 0, " ".join(per_q)))
    return rows


def main():
    out = Path(__file__).parent / "retrieval_vysledky.md"
    lines = ["# Hodnotenie vyhľadávania (bez LLM)\n",
             f"{datetime.now():%Y-%m-%d %H:%M} · top-k = {TOP_K}\n",
             "| embedding model | dokumentov | konfigurácia | otázok | hit@k | MRR | po otázkach |",
             "|---|---|---|---|---|---|---|"]
    rag = RAG()
    n_docs = len({c["source"] for c in rag.chunks})
    for name, n, hit, mrr, per_q in evaluate(rag):
        lines.append(f"| {EMBED_MODEL} | {n_docs} | {name} | {n} | {hit:.0%} | {mrr:.2f} | {per_q} |")
        print(lines[-1], flush=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Uložené:", out)


if __name__ == "__main__":
    main()
