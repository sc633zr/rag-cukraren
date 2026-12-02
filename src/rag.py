import hashlib
import json
import re
from dataclasses import dataclass, field

import numpy as np

import lookup
from bm25 import BM25
from catalog import Product
from config import BM25_WEIGHT, CANDIDATES, INDEX_DIR, MIN_SIM, RRF_K, TOP_K
from llm import chat, embed
from ontology import Ontology, load_ontology
from text import fold, similar, stem, words

MAX_FACTS = 25          # max. počet faktov z ontológie v prompte
# otázka na cenu alebo na ponuku ("Čo máte v ponuke?") -> do promptu cenník z ontológie
PRICE_RE = re.compile(r"\b(cen[aeuy]|stoj|stál|stoja|price|€|ponuk|ponúka|predávate|menu|sortiment)", re.I)
SEM_FACTS = 8          # koľko faktov z ontológie pridať podľa významovej podobnosti (bge-m3)
SEM_FACT_MIN = 0.45     # min. kosínusová podobnosť faktu s otázkou

SYSTEM_PROMPT = """Si asistent pre doménu cukráreň (cukrárske výrobky, suroviny, personál, objednávky).
Odpovedaj iba na základe poskytnutého kontextu: faktov z ontológie a úryvkov z dokumentov.
Fakty z ontológie opisujú NAŠU cukráreň (jej produkty, ceny, zamestnancov, objednávky).
Pravidlá:
- Ceny uvádzaj IBA z ontológie (zoznam "CENY NAŠEJ CUKRÁRNE"). Ceny z dokumentov nepoužívaj. Ak produkt v tomto zozname nie je, napíš: "Tento produkt v ponuke našej cukrárne nie je."
- Alergény uvádzaj IBA z riadku "Alergény" v časti "KATALÓG VÝROBKOV" alebo z textu, ktorý ich výslovne menuje. Suroviny zo zloženia nie sú automaticky alergény.
- Nevymýšľaj. Ak odpoveď v kontexte nie je, napíš: "V dostupných dokumentoch to nie je uvedené."
- Ak dokument tému iba spomína (napr. ako otázku alebo názov), ale nepopisuje ju, nepovažuj to za odpoveď.
- Pri zložení výrobku vymenuj iba suroviny, ktoré sú pri ňom výslovne uvedené (hasIngredient, katalóg alebo úryvok), nie všeobecné zoznamy surovín.
- Pri tabuľkách (cenníky) čítaj stĺpce pozorne: hmotnosť je v gramoch (g), cena v eurách (€).
- Pri tvrdeniach z dokumentov uveď zdroj v tvare [súbor, s. X]; pri faktoch z ontológie napíš (ontológia).
- Odpovedaj stručne a celý v jazyku, v ktorom je položená otázka. Názvy z ontológie píš po slovensky (napr. "mliečny výrobok", nie "DairyProduct").
- Keď sa otázka pýta na druhy alebo zoznam, vymenuj všetky položky, ktoré kontext uvádza, a žiadne iné.
- Ak je v kontexte "RECEPT" k pýtanému výrobku, odpovedaj podľa neho.
- Formát: začni rovno odpoveďou (1–4 vety alebo krátky zoznam) so zdrojmi, bez nadpisu. Potom samostatný riadok "---" a pod ním "Zdôvodnenie:" – 1–3 krátke body, z ktorých faktov a úryvkov si vychádzal."""


PRODUCT_PROMPT = """Si asistent cukrárne. Odpovedz na otázku IBA podľa údajov o výrobkoch v správe.
- Ak správa obsahuje časť "V našej cukrárni", začni zložením z našej cukrárne (ontológia) a až potom uveď dokumenty.
- Alergény prepíš presne z riadku "Alergény" daného výrobku. Žiadne nepridávaj ani nevynechaj. Ak nie sú uvedené, povedz to.
- Suroviny zo zloženia nie sú automaticky alergény.
- Ak je výrobkov viac, uveď každý zvlášť a pri každom zdroj [súbor, s. X].
- Pri otázke na zoznam vymenuj všetky výrobky zo správy a žiadne iné.
- Odpovedaj stručne (celé zloženie je zobrazené pod odpoveďou, neopisuj ho celé), v jazyku otázky.
- Nepíš nadpisy ani zdôvodnenie."""


@dataclass
class Retrieved:
    text: str
    source: str
    page: int
    score: float                 # RRF skóre
    concepts: list[str]
    cosine: float = 0.0
    bm25: float = 0.0
    ranks: dict = field(default_factory=dict)  # poradie v zoznamoch (vektor, bm25, katalóg)


@dataclass
class Plan:
    """Čo sa má s otázkou urobiť: hotová odpoveď (text), alebo správy pre model (messages) a dodatok pod odpoveď."""
    concepts: list[str]
    sources: list[Retrieved]
    facts: str = ""
    text: str = ""
    messages: list[dict] | None = None
    appendix: str = ""


class RAG:
    def __init__(self):
        self.onto: Ontology = load_ontology()
        self.load_index()

    def load_index(self):
        read = lambda name, default: json.loads((INDEX_DIR / name).read_text(encoding="utf-8")) \
            if (INDEX_DIR / name).exists() else default
        self.chunks = read("chunks.json", [])
        for c in self.chunks:          # pojmy podľa aktuálnej ontológie – bez preindexovania
            c["concepts"] = self.onto.find_concepts(c["text"])
        lookup.load_sources(self.chunks)
        self.emb = np.load(INDEX_DIR / "embeddings.npy") if self.chunks else np.zeros((0, 1), dtype=np.float32)
        self.catalog = lookup.Catalog([Product(**p) for p in read("catalog.json", [])])
        self.bm25 = BM25([c["text"] for c in self.chunks]) if self.chunks else None
        self._fact_emb = None          # embeddingy faktov sa načítajú pri prvej otázke
        self._sem_facts: list[str] = []

    def _ontology_fact_vectors(self):
        """Embeddingy všetkých faktov ontológie (uložené do cache)."""
        facts = sorted({f for fs in self.onto.facts.values() for f in fs})
        key = hashlib.md5("\n".join(facts).encode("utf-8")).hexdigest()[:12]
        cache = INDEX_DIR / f"onto_facts_{key}.npy"
        if cache.exists():
            emb = np.load(cache)
        else:
            emb = np.array(embed(facts), dtype=np.float32)
            emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9
            cache.parent.mkdir(parents=True, exist_ok=True)
            np.save(cache, emb)
        self._facts_list, self._fact_emb = facts, emb

    # ------------------------------------------------------------------ katalóg výrobkov
    def _offer(self) -> list[dict]:
        """Naša ponuka = indivíduá s cenou v ontológii."""
        g, sk = self.onto.graph, self.onto.labels_sk
        out = []
        for n, d in g.nodes(data=True):
            data = d.get("data", {})
            if "hasPrice" not in data:
                continue
            cls = next((o for _, o, e in g.out_edges(n, data=True) if e.get("kind") == "instance"), None)
            ingredients = [o for _, o, e in g.out_edges(cls, data=True) if e["label"] == "hasIngredient"] if cls else []
            parents = {p for i in ingredients for _, p, e in g.out_edges(i, data=True) if e.get("kind") == "subclass"}
            out.append({"id": n, "class": cls, "name": sk.get(cls, data.get("hasName", n)),
                        "price": float(data["hasPrice"]), "weight": data.get("hasWeight"),
                        "ingredients": [sk.get(i, i) for i in dict.fromkeys(ingredients) if i not in parents]})
        return out

    def _shop_note(self, question: str) -> str:
        """Zloženie výrobku z našej ponuky podľa ontológie (ak sa naň otázka pýta)."""
        terms, source = lookup.query_terms(question)
        if source or not terms:
            return ""
        for item in self._offer():
            names = [stem(w) for w in words(f"{item['name']} {item['class'] or ''}")]
            if item["ingredients"] and all(any(similar(t, n) for n in names) for t in terms):
                return (f"**V našej cukrárni** – {item['name']} (ontológia): {', '.join(item['ingredients'])}. "
                        "Alergény ontológia neeviduje; nižšie sú údaje z dokumentov (iní výrobcovia a recepty).")
        return ""

    def _price_answer(self, question: str) -> str | None:
        """Cena výrobku podľa ontológie; výrobok mimo našej ponuky nemá cenu."""
        terms = lookup.query_terms(question)[0]
        if not terms:
            return None
        found = []
        for item in self._offer():
            names = [stem(w) for w in words(f"{item['name']} {item['class'] or ''}")]
            if all(any(similar(t, n) for n in names) for t in terms):
                found.append(item)
        if not found:
            return "Tento produkt v ponuke našej cukrárne nie je."
        lines = []
        for i in found:
            chef = next((v for _, v, e in self.onto.graph.out_edges(i["id"], data=True)
                         if e["label"] == "preparedBy"), None)
            price = f"{i['price']:.2f}".replace(".", ",")
            extra = f", hmotnosť {i['weight']} g" if i["weight"] else ""
            who = f", pripravuje: {chef}" if chef and "kto" in words(question) else ""
            lines.append(f"**{i['name'].capitalize()}** stojí **{price} €**{extra}{who} (ontológia).")
        return "\n\n".join(lines)

    def _catalog_sources(self, products: list[Product]) -> list[Retrieved]:
        return [Retrieved(lookup.describe(p), p.source, p.page, 0.0, self.onto.find_concepts(p.name),
                          ranks={"katalóg": i}) for i, p in enumerate(products, 1)]

    def _product_plan(self, question: str, search: str) -> Plan | None:
        """Zloženie, alergény alebo zoznam výrobkov výrobcu: model dostane iba údaje nájdených výrobkov.

        None, ak otázka nie je takého typu alebo výrobok nie je jednoznačne nájdený."""
        q = fold(question)
        composition = lookup.is_composition_question(question)
        terms, source = lookup.query_terms(question)
        listing = bool(source and terms and lookup.LIST_RE.search(q) and not composition)
        if not (composition or listing):
            return None
        match = self.catalog.find(search)
        if listing:
            products = match.exact + match.partial
            if not products:
                return None
            data = "\n".join(f"- {p.name}{f', {p.weight}' if p.weight else ''} [{p.source}, s. {p.page}]"
                             for p in products)
            exact, shown = data, products[:5]
        else:
            products = shown = match.products
            if not products:
                return None
            note = self._shop_note(search)
            data = "\n\n".join(([note] if note else []) + [lookup.describe(p) for p in products])
            exact = lookup.answer(match, question, note)
        messages = [{"role": "system", "content": PRODUCT_PROMPT},
                    {"role": "user", "content": f"ÚDAJE O VÝROBKOCH:\n{data}\n\nOTÁZKA: {search}"}]
        return Plan(self.onto.find_concepts(search), self._catalog_sources(shown), messages=messages,
                    appendix=f"**Presné údaje z dokumentov:**\n\n{exact}")

    def prepare(self, question: str, history=None) -> Plan:
        """Cena priamo z ontológie; všetky ostatné otázky dostane model s nájdenými údajmi."""
        previous = next((m["content"] for m in reversed(history or []) if m.get("role") == "user"), "")
        price = bool(lookup.PRICE_RE.search(fold(question)))
        terms, source = lookup.query_terms(question)
        named = question if terms else f"{previous} {question}".strip()     # "A aké má alergény?"
        if price and not source and (text := self._price_answer(named)):
            return Plan(self.onto.find_concepts(named), [], text=text)
        if plan := self._product_plan(question, named):
            return plan
        search = question
        if previous and not self.onto.find_concepts(question) and lookup.is_follow_up(question):
            search = f"{previous} {question}"
        concepts, hits = self.retrieve(search)
        messages, facts = self.build_messages(question, concepts, hits, history)
        return Plan(concepts, hits, facts, messages=messages)

    def _recipes(self, question: str) -> list[Product]:
        """Recepty výrobku, na ktorého prípravu sa otázka pýta."""
        if not lookup.RECIPE_RE.search(fold(question)):
            return []
        match = self.catalog.find(question)
        return [p for p in match.exact + match.partial if p.procedure][:2]

    def _related_products(self, question: str, limit: int = 8) -> list[Product]:
        """Výrobky, ktorých názov obsahuje aspoň jedno slovo otázky (kontext pre model)."""
        terms = lookup.query_terms(question)[0]
        scored = [(sum(any(similar(t, stem(w)) for w in words(p.name)) for t in terms), p)
                  for p in self.catalog.products]
        return [p for s, p in sorted(scored, key=lambda x: -x[0])[:limit] if s]

    # ------------------------------------------------------------------ vyhľadávanie
    def retrieve(self, question: str, k: int = TOP_K, use_vector=True, use_bm25=True):
        q_concepts = self.onto.find_concepts(question)
        if not self.chunks:
            return q_concepts, []

        q = np.array(embed([question])[0], dtype=np.float32)
        q /= np.linalg.norm(q) + 1e-9
        cos = self.emb @ q

        # fakty ontológie významovo podobné otázke – dopĺňajú fakty nájdené cez kľúčové slová
        if self._fact_emb is None:
            self._ontology_fact_vectors()
        fsim = self._fact_emb @ q
        self._sem_facts = [self._facts_list[i] for i in np.argsort(-fsim)[:SEM_FACTS] if fsim[i] >= SEM_FACT_MIN]
        bm = np.array(self.bm25.scores(question))

        rankings = {}
        if use_vector:
            rankings["vektor"] = np.argsort(-cos)[:CANDIDATES]
        if use_bm25:
            rankings["bm25"] = [i for i in np.argsort(-bm)[:CANDIDATES] if bm[i] > 0]

        rrf = np.zeros(len(self.chunks))
        ranks: dict[int, dict] = {}
        for name, order in rankings.items():
            for r, i in enumerate(order, start=1):
                rrf[i] += (BM25_WEIGHT if name == "bm25" else 1.0) / (RRF_K + r)
                ranks.setdefault(int(i), {})[name] = r

        # prah podobnosti: zahodiť chunky, ktoré sú vektorovo vzdialené a nemajú zhodu kľúčových slov
        rrf[(cos < MIN_SIM) & (bm == 0)] = 0
        top = [i for i in np.argsort(-rrf)[:k] if rrf[i] > 0]
        hits = [Retrieved(self.chunks[i]["text"], self.chunks[i]["source"], self.chunks[i]["page"],
                          float(rrf[i]), self.chunks[i]["concepts"], float(cos[i]), float(bm[i]),
                          ranks.get(int(i), {})) for i in top]
        return q_concepts, hits

    # ------------------------------------------------------------------ prompt
    def _hubs(self, q_concepts: list[str], min_children: int = 6) -> set[str]:
        """Všeobecné pojmy z otázky (veľa podtried), ak otázka obsahuje aj konkrétny pojem."""
        g = self.onto.graph
        hubs = {c for c in q_concepts if c in g and
                sum(d.get("kind") == "subclass" for _, _, d in g.in_edges(c, data=True)) >= min_children}
        return hubs if set(q_concepts) - hubs else set()

    def _hub_noise(self, q_concepts: list[str]) -> set[str]:
        """Fakty "X is a <všeobecný pojem>", ktoré len zaberajú miesto v prompte."""
        g, sk = self.onto.graph, self.onto.labels_sk
        disp = lambda n: f"{n} ({sk[n]})" if n in sk else n
        hubs = self._hubs(q_concepts)
        return {f"{disp(s)} is a {disp(o)}." for o in hubs for s, _, d in g.in_edges(o, data=True)
                if d.get("kind") == "subclass" and s not in q_concepts}

    def _price_list(self) -> str:
        """Všetky produkty s cenou v ontológii – iné produkty naša cukráreň nepredáva."""
        rows = [f"- {i['name']} ({i['id']}): {i['price']:.2f} €".replace(".", ",") for i in self._offer()]
        return "CENY NAŠEJ CUKRÁRNE (ontológia) – iba tieto produkty máme v ponuke:\n" + "\n".join(rows)

    def build_messages(self, question: str, q_concepts: list[str], hits: list[Retrieved], history=None):
        # najprv fakty o pojmoch z otázky, potom o susedoch; max. MAX_FACTS riadkov
        # susedov berieme len od konkrétnych pojmov (Tiramisu), nie od všeobecných (Ingredient má desiatky podtried)
        hubs = self._hubs(q_concepts)
        base = [c for c in q_concepts if c not in hubs] or q_concepts
        neigh = sorted(self.onto.neighbours(base) - set(q_concepts))
        # indivíduá pojmov z otázky (Tiramisu1: cena, hmotnosť, kto pripravil) hneď za pojmami,
        # inak ich z limitu MAX_FACTS vytlačia fakty o surovinách
        g = self.onto.graph
        own = [n for n in neigh if g.nodes[n].get("kind") == "individual" and
               any(d.get("kind") == "instance" and o in q_concepts for _, o, d in g.out_edges(n, data=True))]
        neigh = own + [n for n in neigh if n not in own]
        facts = self.onto.context_for(q_concepts + neigh).splitlines()
        noise = self._hub_noise(q_concepts)
        facts = [f for f in facts if f not in noise]
        # najprv fakty o pojmoch z otázky (kľúčové slová), potom významovo podobné (BGE-M3) – bez duplikátov
        sem = [f for f in self._sem_facts if f not in facts]
        n_kw = min(len(facts), MAX_FACTS - min(len(sem), SEM_FACTS))
        facts = facts[:n_kw] + sem[:MAX_FACTS - n_kw]
        onto_ctx = "\n".join(facts) or "(žiadne)"
        extra = ""
        if PRICE_RE.search(question) and not lookup.query_terms(question)[1]:
            # ceny iba z ontológie: celý (krátky) cenník + bez úryvkov s cenami iných výrobcov
            extra += self._price_list() + "\n\n"
            hits = [h for h in hits if not re.search(r"€|\beur\b|\bcen", h.text, re.I)]
        if lookup.COMPOSITION_RE.search(fold(question)) and (related := self._related_products(question)):
            extra += "KATALÓG VÝROBKOV (z dokumentov):\n" + "\n".join(map(lookup.describe, related)) + "\n\n"
        for p in self._recipes(question):
            extra += (f"RECEPT {p.name} [{p.source}, s. {p.page}]\nSuroviny: {p.ingredients}\n"
                      f"Postup: {p.procedure}\n\n")
        # najrelevantnejšie úryvky prvé
        doc_ctx = "\n\n".join(f"[{h.source}, s. {h.page}]\n{h.text}" for h in hits) or "(žiadne dokumenty)"
        user = (f"FAKTY Z ONTOLÓGIE:\n{onto_ctx}\n\n{extra}"
                f"ÚRYVKY Z DOKUMENTOV:\n{doc_ctx}\n\n"
                f"OTÁZKA: {question}")
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
        msgs += (history or [])[-6:]  # krátka pamäť konverzácie
        msgs.append({"role": "user", "content": user})
        return msgs, onto_ctx

    def ask(self, question: str, history=None) -> tuple[str, Plan]:
        """Celá odpoveď naraz (používa sa pri testovaní)."""
        plan = self.prepare(question, history)
        if not plan.messages:
            return plan.text, plan
        answer = chat(plan.messages)
        return (f"{answer}\n\n{plan.appendix}" if plan.appendix else answer), plan
