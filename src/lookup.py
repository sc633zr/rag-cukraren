import re
from collections import defaultdict
from dataclasses import dataclass

from catalog import Product
from text import fold, similar, stem, words

COMPOSITION_RE = re.compile(r"zlozen|\bz coho\b|\bz akych\b|ingredien|surovin|obsahuj|alerg|co je v\b")
ALLERGEN_RE = re.compile(r"alerg")
# otázky na postup alebo na výber výrobkov podľa vlastnosti rieši jazykový model
OPEN_RE = re.compile(r"\bako sa\b|postup|neobsahuj|\bbez\b|\bktore\b|\bake (vyrobky|produkty|torty|dezerty|zakusky)\b")

# slová otázky, ktoré nepomenúvajú výrobok
STOPWORDS = {stem(w) for w in """z zo coho akych aky aka ake aku akej akom su je sa si ma maju mate mat obsahuje obsahuju
    obsahovat zlozenie zlozeny zlozena sklada skladaju zlozka zlozky alergen alergeny alergenov alergia suroviny surovin
    surovina ingrediencie ingredienciu prisady co v vo na do od pri po o u s so a aj ale ci to ten ta tu toho tej tom
    vyrobok vyrobku produkt produktu vas vasa vasej vasich vase nas nasej nasom cukraren cukrarni ponuke prosim
    mi me nam chcem vediet povedz napis uved vypis potrebujem treba potrebne ide vyraba pripravuje robi pecie
    dezert dezertu zakusok recept receptu podla nejake nejaky vsetky ktory ktora ktore este tiez
    firmy znacky ponukaju ponuka""".split()}
PRICE_RE = re.compile(r"\bkolko\b.*\bsto(ji|ja)|\bcen[aeuy]\b|\bstoji\b|\bstoja\b")
RECIPE_RE = re.compile(r"\bako\b|postup|recept")
LIST_RE = re.compile(r"\b(ake|aky|ktore)\b.*\b(ponuk|ma|maju|vyraba|predava)|\bponuk")
# slová otázky na cenu alebo postup, ktoré nepomenúvajú výrobok
EXTRA_STOPWORDS = {stem(w) for w in """kolko stoji stoja cena cenu ceny eur kto pripravil pripravila pripravuju
    pecie pecu ako akym sposobom robia urobit upiect pouziva pouzivaju nej nu ona glazura poleva postupuje""".split()}
# zámená odkazujúce na výrobok z predchádzajúcej otázky
FOLLOW_UP_RE = re.compile(r"^(a|aj)\b|\b(v nej|v nom|v nich|na nu|jej|jeho|ich)\b")
# slová z názvov súborov, ktoré obmedzia hľadanie na ten dokument: základ slova -> slovo (plní load_sources)
SOURCES: dict[str, str] = {}
# názvy alergénov v otázke typu "Obsahuje Banánová kocka sóju?"
ASKED_ALLERGENS = {stem(w) for w in "soju soja lepok orechy mlieko vajcia laktozu arasidy sezam".split()}
MAX_SHOWN, MAX_SIMILAR = 8, 8


@dataclass
class Match:
    exact: list[Product]      # názov sa zhoduje celý
    partial: list[Product]    # názov obsahuje všetky slová otázky a ešte niečo navyše

    @property
    def products(self) -> list[Product]:
        return (self.exact or self.partial)[:MAX_SHOWN]


def load_sources(chunks: list[dict]) -> None:
    """Slovo z názvu súboru obmedzí hľadanie na ten súbor, ak sa nevyskytuje v texte iných dokumentov."""
    docs = sorted({c["source"] for c in chunks})
    name_words = {d: {stem(w): w for w in words(d.rsplit(".", 1)[0]) if len(w) >= 4} for d in docs}
    in_text = defaultdict(set)
    for c in chunks:
        for w in set(words(c["text"])):
            in_text[stem(w)].add(c["source"])
    SOURCES.clear()
    for d in docs:
        for base, word in name_words[d].items():
            owners = {x for x in docs if base in name_words[x]}
            if not in_text[base] - owners:
                SOURCES[base] = word


def query_terms(question: str) -> tuple[list[str], str | None]:
    """(základy slov pomenúvajúcich výrobok, prípadné obmedzenie na zdroj)"""
    terms, source = [], None
    for w in words(question):
        if base := next((k for k in SOURCES if similar(stem(w), k)), None):
            source = SOURCES[base]
        elif stem(w) not in STOPWORDS | EXTRA_STOPWORDS and len(w) > 1:
            terms.append(stem(w))
    return terms, source


def _name_terms(name: str) -> list[str]:
    core = re.sub(r"[\[(].*?[\])]", " ", name)
    return [stem(w) for w in words(core) if len(w) > 2]


class Catalog:
    def __init__(self, products: list[Product]):
        self.products = products
        self._terms = [(_name_terms(p.name), [stem(w) for w in words(p.name) if len(w) > 2]) for p in products]

    def __len__(self) -> int:
        return len(self.products)

    def find(self, question: str) -> Match:
        """Výrobky, ktorých názov obsahuje všetky slová otázky pomenúvajúce výrobok."""
        terms, source = query_terms(question)
        match = self._match(terms, source)
        if not match.products and "obsahuj" in fold(question):
            match = self._match([t for t in terms if t not in ASKED_ALLERGENS], source)
        return match

    def _match(self, terms: list[str], source: str | None) -> Match:
        exact, partial = [], []
        if not terms:
            return Match(exact, partial)
        for product, (core, full) in zip(self.products, self._terms):
            if source and source not in fold(product.source):
                continue
            if not all(any(similar(t, n) for n in full) for t in terms):
                continue
            covered = all(any(similar(t, n) for t in terms) for n in core)
            (exact if covered else partial).append(product)
        partial.sort(key=lambda p: len(_name_terms(p.name)))
        return Match(exact, partial)


def is_composition_question(question: str) -> bool:
    q = fold(question)
    return bool(COMPOSITION_RE.search(q)) and not OPEN_RE.search(q)


def is_follow_up(question: str) -> bool:
    """Nadväzuje otázka na predchádzajúcu? ("A z čoho je?", "Koľko stojí?", "Aké sú v nej alergény?")"""
    return not query_terms(question)[0] or bool(FOLLOW_UP_RE.search(fold(question)))


def describe(p: Product, allergens_first: bool = False) -> str:
    ingredients = []
    if p.ingredients:
        ingredients.append(f"- Zloženie: {p.ingredients}")
    if p.description:
        ingredients.append(f"- Popis: {p.description}")
    allergens = [f"- Alergény: **{p.allergens}**" if p.allergens is not None
                 else "- Alergény: v tomto dokumente nie sú pri výrobku uvedené"]
    if p.traces:
        allergens.append(f"- Môže obsahovať stopy: {p.traces}")
    body = allergens + ingredients if allergens_first else ingredients + allergens
    weight = f", {p.weight}" if p.weight else ""
    return "\n".join([f"**{p.name}**{weight} [{p.source}, s. {p.page}]", *body])


def answer(match: Match, question: str, shop_note: str = "") -> str:
    allergens_first = bool(ALLERGEN_RE.search(fold(question)))
    products = match.products
    if allergens_first:
        products = sorted(products, key=lambda p: p.allergens is None)
    parts = [shop_note] if shop_note else []
    if len(products) > 1:
        parts.append(f"V dokumentoch je viac výrobkov s týmto názvom ({len(products)}):")
    parts += [describe(p, allergens_first) for p in products]
    others = [p.name for p in (match.partial if match.exact else match.partial[MAX_SHOWN:])]
    others = [n for n in dict.fromkeys(others) if n not in {p.name for p in products}]
    if others:
        parts.append("Podobné výrobky v dokumentoch: " + ", ".join(others[:MAX_SIMILAR]) + ".")
    return "\n\n".join(parts)
