import io
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from config import TESSDATA_DIR

MIN_TEXT = 80        # strana s menším počtom znakov a s obrázkom sa považuje za naskenovanú
DARK = 110           # prah tmavého bodu pri hľadaní čiar tabuľky


def clean(text: str) -> str:
    text = re.sub(r"-[ \t]*\n[ \t]*(?=[a-záäčďéíĺľňóôŕšťúýž])", "", text)   # rozdelené slová
    return re.sub(r"\s+", " ", text).strip()


def is_scanned(page: pymupdf.Page) -> bool:
    return len(page.get_text().strip()) < MIN_TEXT and bool(page.get_images())


def page_image(page: pymupdf.Page) -> Image.Image:
    """Najväčší obrázok strany v pôvodnom rozlíšení, odtiene sivej."""
    xref = max(page.get_images(), key=lambda i: i[2] * i[3])[0]
    data = page.parent.extract_image(xref)["image"]
    return Image.open(io.BytesIO(data)).convert("L")


def _ocr_api(): #  na čítanie slovenského textu z obrázkov.     
    import tesserocr
    if not (TESSDATA_DIR / "slk.traineddata").exists():
        raise RuntimeError(f"Chýba {TESSDATA_DIR / 'slk.traineddata'} (pozri README, Inštalácia).")
    return tesserocr.PyTessBaseAPI(path=f"{TESSDATA_DIR}/", lang="slk", psm=tesserocr.PSM.SINGLE_BLOCK)


def _read(api, image: Image.Image) -> str:
    if min(image.size) < 8:
        return ""
    api.SetImage(image.resize((image.width * 3, image.height * 3), Image.LANCZOS))
    return clean(api.GetUTF8Text())


def _lines(mask: np.ndarray) -> list[tuple[int, int]]:
 
    out: list[list[int]] = []
    for i in np.flatnonzero(mask):
        if out and i - out[-1][1] <= 3:
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return [(a, b) for a, b in out]


@lru_cache(maxsize=64)
def scanned_table(path: Path, page_no: int) -> tuple[tuple[str, ...], ...]:
    """Riadky orámovanej tabuľky na naskenovanej strane; každá bunka sa číta samostatne."""
    with pymupdf.open(path) as doc:
        image = page_image(doc[page_no - 1])
    dark = np.asarray(image) < DARK
    cols = _lines(dark.mean(axis=0) > 0.5)
    if len(cols) < 3:
        return ()
    rows = _lines(dark[:, cols[0][0]:cols[-1][1]].mean(axis=1) > 0.7)
    table = []
    with _ocr_api() as api:
        for (_, top), (bottom, _) in zip(rows, rows[1:]):
            if bottom - top < 10:
                continue
            table.append(tuple(_read(api, image.crop((left + 2, top + 2, right - 1, bottom - 1)))
                               for (_, left), (right, _) in zip(cols, cols[1:])))
    return tuple(table)


def page_texts(path: Path) -> list[tuple[int, str]]:
    """Text každej strany; naskenované strany sa prečítajú cez Optical Character Recognition"""
    out = []
    with pymupdf.open(path) as doc:
        for number, page in enumerate(doc, start=1):
            if is_scanned(page):
                table = scanned_table(path, number)
                if table:
                    text = " ".join(" | ".join(c for c in row if c) + "." for row in table)
                else:
                    with _ocr_api() as api:
                        text = _read(api, page_image(page))
            else:
                text = clean(page.get_text())
            if text:
                out.append((number, text))
    return out
