# RAG Cukráreň

Lokálny RAG (Retrieval-Augmented Generation) systém pre doménu **cukráreň**. Odpovedá na otázky v slovenčine
na základe vlastnej OWL ontológie (WebProtégé) a 10 slovenských PDF dokumentov. Všetky modely bežia lokálne
cez [Ollama](https://ollama.com): `gemma-4-12B` píše odpovede, `bge-m3` počíta embeddingy.

Podrobná dokumentácia: [`dokumentacia/dokumentacia.pdf`](dokumentacia/dokumentacia.pdf).

## Architektúra

```
INDEXOVANIE (raz)
  10 PDF -> text po stranách (naskenované strany cez OCR) -> chunky (~800 znakov, prekryv 150)
         -> embeddingy bge-m3
         -> katalóg výrobkov (názov, zloženie, alergény, stopy, postup, zdroj, strana)

OTÁZKA (zakaždým)
  cena
         -> priama odpoveď z ontológie (bez jazykového modelu)
  zloženie / alergény / zoznam výrobkov výrobcu
         -> výrobky z katalógu -> jazykový model -> odpoveď + presné údaje z dokumentov
  ostatné otázky
         -> pojmy ontológie v otázke (+ susedia v grafe)
         -> vyhľadávanie: vektor (bge-m3) + BM25 -> Reciprocal Rank Fusion -> 5 chunkov
         -> prompt: pravidlá + fakty z ontológie (+ cenník / katalóg / recept) + úryvky + otázka
         -> jazykový model -> odpoveď so zdrojmi [súbor, s. X] -> webová stránka
```

- **Ontológia = údaje našej cukrárne** (ponuka, ceny, zamestnanci, objednávky, zloženie výrobkov).
- **Dokumenty = všeobecné znalosti** (recepty, technológia, zloženie a alergény výrobkov).
- **Ceny** sa berú iba z ontológie; výrobok bez ceny = „Tento produkt v ponuke našej cukrárne nie je.“
- **Zloženie a alergény** sú dostupné pre všetky výrobky z dokumentov, nezávisle od ontológie.
  Odpovedá model a pod odpoveďou sú údaje presne tak, ako sú v dokumente. Ak dokument alergény neuvádza, nedomýšľajú sa.

## Štruktúra

| Súbor | Popis |
|---|---|
| `src/config.py` | nastavenia (cesty, modely, port, parametre vyhľadávania) |
| `src/text.py` | normalizácia slovenského textu a porovnávanie slov |
| `src/pdf.py` | text z PDF, OCR naskenovaných strán a tabuliek |
| `src/catalog.py` | katalóg výrobkov z tabuliek, receptov a katalógu výrobcu |
| `src/lookup.py` | rozpoznanie typu otázky, vyhľadanie výrobku v katalógu, presné údaje o zložení a alergénoch |
| `src/ingest.py` | indexovanie: chunky, embeddingy, katalóg → `data/index/` |
| `src/ontology.py` | OWL → graf, fakty a vzory na hľadanie pojmov |
| `src/bm25.py` | vyhľadávanie podľa kľúčových slov |
| `src/rag.py` | rozhodnutie o spôsobe odpovede (cena, katalóg, vyhľadávanie), hybridné vyhľadávanie, zostavenie promptu |
| `src/llm.py` | komunikácia s Ollamou |
| `src/ollama_server.py` | spustenie a zastavenie Ollamy |
| `server.py` | webový server (FastAPI) |
| `web/index.html` | webové rozhranie (knižnice `marked` a `vis-network` vo `web/vendor/`) |
| `ontology/` | `cukraren.owl`, `synonyms.json`, `labels_sk.json` |
| `data/pdfs/` | 10 dokumentov (nie sú v repozitári, pozri nižšie) |
| `eval/` | hodnotenie vyhľadávania a testovacie otázky, výsledky |
| `dokumentacia/` | dokumentácia (PDF) |
| `env.sh`, `start.sh`, `stop.sh` | prostredie, spustenie a zastavenie (macOS) |

## Inštalácia (macOS, Apple Silicon, aspoň 16 GB RAM)

Všetko sa ukladá do priečinka projektu (`tools/`, `models/`, `.venv/`); nič sa neinštaluje do systému.
Príkazy sa spúšťajú v priečinku projektu.

1. Ollama, uv a slovenské dáta pre OCR:
   ```
   mkdir -p tools/bin tools/ollama tools/tessdata
   curl -L https://github.com/ollama/ollama/releases/download/v0.40.19/ollama-darwin.tgz | tar -xz -C tools/ollama
   curl -L https://github.com/astral-sh/uv/releases/latest/download/uv-aarch64-apple-darwin.tar.gz | tar -xz -C tools/bin --strip-components 1
   curl -L -o tools/tessdata/slk.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/main/slk.traineddata
   ```
2. Python prostredie:
   ```
   source env.sh
   uv python install 3.12
   uv venv --python 3.12 .venv
   uv pip install --python .venv/bin/python -r requirements.txt
   ```
3. Modely (~8,4 GB). V jednom okne terminálu nechať bežať server:
   ```
   source env.sh
   HOME="$PWD/tools/home" ollama serve
   ```
   a v druhom stiahnuť modely:
   ```
   source env.sh
   ollama pull bge-m3
   ollama pull hf.co/google/gemma-4-12B-it-qat-q4_0-gguf
   ```
4. Dokumenty nie sú súčasťou repozitára (autorské práva). Stiahnuť ich z odkazov v tabuľke nižšie
   do `data/pdfs/` pod uvedenými názvami a vytvoriť index (asi 1–2 minúty; Ollama musí bežať ako v kroku 3):
   ```
   .venv/bin/python src/ingest.py
   ```

## Spustenie

Príkazom `./start.sh`, tlačidlom Run vo VS Code nad súborom `server.py`, alebo v termináli:
```
.venv/bin/python server.py      # spustí Ollamu aj aplikáciu a otvorí http://localhost:8010
```
Ukončenie: `Ctrl+C` v tom istom okne, prípadne `./stop.sh` z iného okna.
Port a modely sa nastavujú v `src/config.py`.

## Použité dokumenty

| # | Dokument | Súbor v `data/pdfs/` | Zdroj |
|---|---|---|---|
| 1 | Sladké recepty zo Slovenska | `sk_Sladke_recepty_zo_Slovenska.pdf` | https://ivanstefanec.sk/wp-content/uploads/2024/04/Sladke-recepty-web-1.pdf |
| 2 | Francúzske dezerty (SPPK) | `sk_SPPK_francuzske_dezerty.pdf` | https://sppk.sk/download/3557 (Word → PDF) |
| 3 | Ganache (SPPK) | `sk_SPPK_ganache.pdf` | https://www.sppk.sk/download/3555 (Word → PDF) |
| 4 | Čokoláda, temperovanie, pralinky (SPPK) | `sk_SPPK_cokolada_temperovanie_pralinky.pdf` | https://sppk.sk/download/3556 (Word → PDF) |
| 5 | Záverečná skúška 2025/2026, odbor cukrár (SPPK) | `sk_SPPK_zaverecna_skuska_cukrar_2025.pdf` | https://sppk.sk/download/3520 |
| 6 | Katalóg Luigi Dolci 2026 | `sk_Luigi_Dolci_katalog_2026.pdf` | https://www.desert.sk/assets/katalog/Luigi-Dolci-katalog-2026-A4.pdf |
| 7 | Zloženie a alergény (iCukráreň) | `sk_iCukraren_zlozenie_a_alergeny.pdf` | https://www.icukraren.sk |
| 8 | Čokoláda (Wikipédia) | `sk_Cokolada.pdf` | https://sk.wikipedia.org/wiki/Čokoláda (uložiť ako PDF) |
| 9 | Zmrzlina (Wikipédia) | `sk_Zmrzlina.pdf` | https://sk.wikipedia.org/wiki/Zmrzlina (uložiť ako PDF) |
| 10 | Zoznam alergénov 2025 (Starbucks Slovensko) | `sk_zoznam_alergenov.pdf` | https://starbucksslovakia.sk/sites/starbucks-sk-pwa/files/2025-09/SBX_VE126_SK_Alergeny_online.pdf |

## Hodnotenie

Vyhľadávanie (bez generovania odpovede; 14 otázok so známym dokumentom, top-5):
**hit@5 100 %, MRR 0,90** (vektor + BM25), podrobnosti v [`eval/retrieval_vysledky.md`](eval/retrieval_vysledky.md).
Odpovede na 22 testovacích otázok: [`eval/vysledky.md`](eval/vysledky.md); pri ručnom vyhodnotení bolo
17 odpovedí správnych a 5 čiastočne správnych.

```
.venv/bin/python eval/retrieval_eval.py
.venv/bin/python eval/run_questions.py
```
