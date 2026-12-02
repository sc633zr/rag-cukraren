import json
import re
import time
from pathlib import Path

import numpy as np

from catalog import extract_products
from config import CHUNK_OVERLAP, CHUNK_SIZE, DOCS_DIR, EMBED_MODEL, INDEX_DIR
from llm import embed
from pdf import page_texts

BATCH = 32


def list_documents() -> list[Path]:
    return sorted(DOCS_DIR.glob("*.pdf"))


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Delenie po vetách do chunkov najviac ~size znakov; susedné chunky sa prekrývajú."""
    pieces = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        while len(sentence) > size:                       # veľmi dlhá "veta" (tabuľky, zoznamy)
            cut = sentence.rfind(" ", 0, size)
            cut = cut if cut > 0 else size
            pieces.append(sentence[:cut])
            sentence = sentence[cut:].strip()
        pieces.append(sentence)
    chunks, current = [], ""
    for piece in pieces:
        if current and len(current) + len(piece) > size:
            chunks.append(current)
            tail = current[-overlap:]
            current = tail[tail.find(" ") + 1:]            # prekryv začína celým slovom
        current = f"{current} {piece}".strip()
    if current:
        chunks.append(current)
    return chunks


def build_index() -> None:
    start = time.time()
    chunks, products = [], []
    for doc in list_documents():
        new = [{"source": doc.name, "page": page, "text": chunk}
               for page, text in page_texts(doc) for chunk in chunk_text(text)]
        found = extract_products(doc)
        chunks += new
        products += [p.as_dict() for p in found]
        print(f"{doc.name}: {len(new)} chunkov, {len(found)} výrobkov")
    if not chunks:
        print("V priečinku data/pdfs nie sú žiadne dokumenty.")
        return

    print(f"Počítam embeddingy ({EMBED_MODEL}) pre {len(chunks)} chunkov ...")
    vectors = []
    for i in range(0, len(chunks), BATCH):
        vectors += embed([c["text"] for c in chunks[i:i + BATCH]])
    emb = np.array(vectors, dtype=np.float32)
    emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9   # po normalizácii kosínus = skalárny súčin

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    for name, data in (("chunks.json", chunks), ("catalog.json", products)):
        (INDEX_DIR / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    np.save(INDEX_DIR / "embeddings.npy", emb)
    print(f"Hotovo za {round(time.time() - start)} s: {len(chunks)} chunkov, {len(products)} výrobkov -> {INDEX_DIR}")


if __name__ == "__main__":
    build_index()
