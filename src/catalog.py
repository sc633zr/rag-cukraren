import re
from dataclasses import asdict, dataclass
from pathlib import Path

import pymupdf

from pdf import clean, is_scanned, scanned_table
from text import fold


@dataclass
class Product:
    name: str
    source: str
    page: int
    ingredients: str = ""
    allergens: str | None = None     # None = dokument alergény pri výrobku neuvádza
    traces: str = ""
    description: str = ""
    weight: str = ""
    procedure: str = ""              # postup prípravy (recepty)

    def as_dict(self) -> dict:
        return asdict(self)


def _cell(value: str | None) -> str:
    return clean(value or "").replace(" )", ")").replace("( ", "(").strip(" ,")


def _strip_codes(value: str) -> str:
    """'Lepok (1), mlieko (7)' -> 'lepok, mlieko'"""
    return re.sub(r"\s*\([\d, ]+\)", "", value).strip(" ,/").lower()


def _column(header: list[str], *keys: str) -> int | None:
    return next((i for i, h in enumerate(header) if any(k in h for k in keys)), None)


NAME_HEADERS = ("nazov", "druh", "plnky", "korpusy")
DATA_HEADERS = ("zlozenie", "alergen", "obsahuje alergen")



def _tables(page: pymupdf.Page) -> list:
    """Všetky tabuľky strany"""
    found = list(page.find_tables().tables)
    for area in page.cluster_drawings():
        if area.height < 40 or any(pymupdf.Rect(t.bbox).intersects(area) for t in found):
            continue
        found += page.find_tables(clip=area + (-2, -2, 2, 2)).tables
    return found


def from_tables(page: pymupdf.Page, source: str, number: int, codes: dict[str, str]) -> list[Product]:
    """Tabuľky, ktorých hlavička obsahuje stĺpec so zložením alebo s alergénmi."""
    out = []
    for table in _tables(page):
        rows = [[_cell(c) for c in row] for row in table.extract()]
        head_at = next((i for i, r in enumerate(rows)
                        if fold(r[0]).startswith(NAME_HEADERS)
                        and any(fold(c).startswith(DATA_HEADERS) and len(c) < 30 for c in r[1:])), None)
        if head_at is None:
            continue
        header = [fold(c) for c in rows[head_at]]
        comp = _column(header, "zlozenie")
        alg = _column(header, "obsahuje alergen") if _column(header, "obsahuje alergen") is not None \
            else next((i for i, h in enumerate(header) if h.startswith("alergen")), None)
        trace = _column(header, "moze obsahovat", "muze obsahovat")
        desc = _column(header, "popis")
        weight = _column(header, "porce", "porci")
        group = header[0] if header[0] in ("plnky", "korpusy") else ""
        for row in rows[head_at + 1:]:
            name = row[0]
            if group and fold(name) in ("plnky", "korpusy"):
                group = fold(name)
                continue
            if not name or sum(bool(c) for c in row) < 2:
                continue
            product = Product(name, source, number)
            if comp is not None:
                product.ingredients = row[comp]
            if desc is not None:
                product.description = row[desc]
            if weight is not None and row[weight]:
                product.weight = f"{row[weight]} g"
            if alg is not None:
                product.allergens = _strip_codes(row[alg]) or "žiadne uvedené"
            elif m := re.search(r"\(([\d, ]+)\)", name):       # alergény ako čísla pri názve
                product.allergens = ", ".join(codes.get(c.strip(), c.strip()) for c in m.group(1).split(","))
            elif "alergen" in header[0]:
                product.allergens = "žiadne uvedené"
            if trace is not None:
                product.traces = _strip_codes(row[trace])
            name = re.sub(r"\s+\d+ pumpičk.*|\s+\d+ (?:g|ml)$", "", name)      # veľkosť porcie
            product.name = re.sub(r"\s*\([\d, ]+\)", "", name).strip()
            if group:
                product.name = f"{product.name} {'plnka' if group == 'plnky' else 'korpus'}"
            if len(product.name) <= 90:
                out.append(product)
    return out


# naskenované tabuľky
def from_scanned(path: Path, number: int, columns: dict[str, int]) -> list[Product]:
    """Stĺpce sa určia z hlavičky; strany bez hlavičky preberajú rozloženie predchádzajúcej."""
    out = []
    for row in scanned_table(path, number):
        header = [fold(c) for c in row]
        if _column(header, "zlozenie") is not None and _column(header, "alergen") is not None:
            columns.update(name=_column(header, "vyrob", "nazov"), comp=_column(header, "zlozenie"),
                           alg=_column(header, "alergen"))
            continue
        if not columns or max(columns.values()) >= len(row):
            continue
        name, comp, alg = (row[columns[k]].strip(" .,|") for k in ("name", "comp", "alg"))
        if name and comp:
            out.append(Product(name, path.name, number, ingredients=comp, allergens=alg.lower() or None))
    return out


# recepty
def _page_lines(page: pymupdf.Page) -> list[tuple[str, float]]:
    return [("".join(s["text"] for s in line["spans"]).strip(), max(s["size"] for s in line["spans"]))
            for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]


def _title(raw: str) -> str:
    """'S ACHEROVA TORTA' -> 'Sacherova torta' ( prvé písmeno býva oddelené)."""
    raw = raw.split("/")[0].strip(" :").replace(" -", "-")
    if m := re.match(r"^(\w) ?(?=(\w))", raw):
        rest = raw[m.end():]
        if raw[1] == " ":
            raw = rest if fold(m.group(1)) == fold(m.group(2)) else m.group(1) + rest
    return raw.capitalize()


def _headings(lines: list[tuple[str, float]]) -> list[str]:
    """Nadpisy receptov (veľké písmo); samostatné prvé písmeno sa pripojí k ďalšiemu riadku."""
    out, initial = [], ""
    for t, size in lines:
        if t.isdigit() or not t.split("/")[0].isupper() or (size < 20 and not initial):
            continue
        if len(t) == 1:
            initial = t if size >= 28 else initial
        elif len(t) > 5:
            out.append(_title(f"{initial} {t}" if initial else t))
            initial = ""
    return out


def from_recipe_book(doc: pymupdf.Document, source: str) -> list[Product]:
    """Recepty s blokom 'Suroviny:' a veľkým nadpisom na tej istej strane; postup môže pokračovať ďalej."""
    pages = [_page_lines(page) for page in doc]
    flat = [(t, size, number) for number, lines in enumerate(pages, start=1) for t, size in lines]
    starts = [i for i, (t, _, _) in enumerate(flat) if t.startswith("Suroviny")]
    out, used = [], {}
    for k, start in enumerate(starts):
        number = flat[start][2]
        titles = _headings(pages[number - 1])
        if not titles:
            continue
        order = used[number] = used.get(number, -1) + 1
        end = starts[k + 1] if k + 1 < len(starts) else len(flat)
        ingredients, procedure, current = [], [], None
        current = ingredients
        for t, size, _ in flat[start + 1:end]:
            if re.match(r"^(G ?){3,}", t):                     # oddeľovač receptov
                break
            if size >= 13 or t.isdigit():                      # nadpisy a čísla strán
                continue
            if t.startswith("Postup"):
                current, t = procedure, t.split(":", 1)[-1].strip()
            current.append(t)
        text = clean("\n".join(ingredients))
        parts = re.split(r" (?=Do preosiatej|Pripravíme)", text, maxsplit=1)   # recept bez slova "Postup"
        steps = clean("\n".join(procedure)) or (parts[1] if len(parts) > 1 else "")
        if parts[0]:
            out.append(Product(titles[min(order, len(titles) - 1)], source, number,
                               ingredients=parts[0].strip(" ,"), procedure=steps))
    return out


QUANTITY = re.compile(r"^[\d½¼]+(?:[.,]\d+)?\s*(?:-\s*\d+\s*)?(?:g|kg|ml|l|ks|%)\b|^½|\b(?:aróma|farba|kôra)\b[^.]{0,40}$", re.I)


def from_ingredient_lists(doc: pymupdf.Document, source: str) -> list[Product]:
    """Učebné texty: riadok s názvom, pod ním suroviny s množstvom a potom 'Postup'."""
    lines = [(clean(l), number) for number, page in enumerate(doc, start=1)
             for l in page.get_text().splitlines() if l.strip()]
    out, i = [], 0
    while i < len(lines):
        j = i + 1
        while j < len(lines) and QUANTITY.search(lines[j][0]):
            j += 1
        name = lines[i][0]
        if j - i > 3 and not QUANTITY.search(name) and len(name) <= 60 and not name.startswith("Postup"):
            title = re.sub(r"\s*\(.*?\)", "", name).strip()
            out.append(Product(title.capitalize() if title.isupper() else title, source, lines[i][1],
                               ingredients=", ".join(t for t, _ in lines[i + 1:j])))
            i = j
        else:
            i += 1
    return out


# katalóg výrobcu
WEIGHT = re.compile(r"^(\d[\d ]*g)(?:/ks)?\s*·\s*(.+)$")


def from_price_catalog(doc: pymupdf.Document, source: str) -> list[Product]:
    """Bloky 'názov / hmotnosť · počet / popis' (aj keď sú v samostatných blokoch pod sebou)."""
    out = []
    for number, page in enumerate(doc, start=1):
        blocks = [(b[0], b[1], [l.strip() for l in b[4].splitlines() if l.strip()])
                  for b in page.get_text("blocks")]
        blocks = [b for b in blocks if b[2]]
        columns: dict[int, list[str]] = {}
        for x, _, lines in sorted(blocks, key=lambda b: (round(b[0] / 20), b[1])):
            columns.setdefault(round(x / 20), []).extend(lines)
        # spoločný základ uvedený nad skupinou výrobkov ("Nepečené ...", "Pečené ...")
        bases = {m.group(1).lower(): clean(m.group(2)) for _, _, lines in blocks
                 if (m := re.match(r"^(Nepečené|Pečené)\s+(.{30,})", " ".join(lines)))}
        for lines in columns.values():
            marks = [i for i, l in enumerate(lines) if WEIGHT.match(l)]
            for k, i in enumerate(marks):
                if i == 0:
                    continue
                next_name = marks[k + 1] - 1 if k + 1 < len(marks) else len(lines)
                weight = WEIGHT.match(lines[i]).group(1)
                if re.match(r"^1 \d{3} g · Ø", lines[i]):           # Mix torta: popis je nad hmotnosťou
                    name_at = next(n for n in range(i - 1, -1, -1) if "torta" in lines[n].lower())
                    out.append(Product(lines[name_at], source, number, weight=weight,
                                       description=clean("\n".join(lines[name_at + 1:i]))))
                    continue
                if "ks v balení" in lines[i]:                       # zákusky: popis je nad hmotnosťou
                    start = i - 1
                    while start > 0 and not (lines[start - 1].endswith(".") or WEIGHT.match(lines[start - 1])
                                             or re.match(r"^(Trvanlivosť|\d+$|(\S ){3})", lines[start - 1])):
                        start -= 1
                    description = [l for l in lines[start + 1:i]]
                    name = lines[start]
                else:                                               # torty: popis je pod hmotnosťou
                    description = []
                    for l in lines[i + 1:next_name]:
                        description.append(l)
                        if l.endswith("."):
                            break
                    name = lines[i - 1]
                if len(name) <= 40 and description:
                    text = clean("\n".join(description))
                    if bases and "ks v balení" not in lines[i]:
                        baked = "pečený" in lines[i] or text.startswith("pečený")
                        text = re.sub(r"^pečený ", "", text)
                        kind = "pečené" if baked else "nepečené"
                        text = f"{text} Základ ({kind}): {bases.get(kind, '')}".strip()
                    out.append(Product(name, source, number, weight=weight, description=text))
    return out



def extract_products(path: Path) -> list[Product]:
    out: list[Product] = []
    columns: dict[str, int] = {}
    with pymupdf.open(path) as doc:
        text = "\n".join(page.get_text() for page in doc)
        codes = {m.group(1): m.group(2).strip().lower()
                 for m in re.finditer(r"(\d+) – ([^/\n]+?) /", text)}
        for number, page in enumerate(doc, start=1):
            if is_scanned(page):
                out += from_scanned(path, number, columns)
            elif re.search(r"alerg|zlo[zž]en", page.get_text(), re.I):
                out += from_tables(page, path.name, number, codes)
        if "Suroviny:" in text and "Postup:" in text:
            out += from_recipe_book(doc, path.name)
        elif "Postup" in text:
            out += from_ingredient_lists(doc, path.name)
        if len(re.findall(r"\d g(?:/ks)? · ", text)) >= 3:
            out += from_price_catalog(doc, path.name)
    unique = {(fold(p.name), p.page, p.ingredients, p.description): p for p in out}
    return list(unique.values())
