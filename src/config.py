from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          
ONTOLOGY_FILE = ROOT / "ontology" / "cukraren.owl"
SYNONYMS_FILE = ROOT / "ontology" / "synonyms.json"
LABELS_SK_FILE = ROOT / "ontology" / "labels_sk.json"
DOCS_DIR = ROOT / "data" / "pdfs"
INDEX_DIR = ROOT / "data" / "index"
TESSDATA_DIR = ROOT / "tools" / "tessdata"             # text z image


OLLAMA_URL = "http://127.0.0.1:11434"
LLM_MODEL = "hf.co/google/gemma-4-12B-it-qat-q4_0-gguf:latest"    
LLM_NAME = "Gemma 4 12B"                                         
EMBED_MODEL = "bge-m3"                                            # vyhľadávanie podľa významu

# generovanie odpovede
NUM_CTX = 8192            # veľkosť kontextového okna
NUM_PREDICT = 600         # maximálna dĺžka odpovede v tokenoch
TEMPERATURE = 0.1         # náhodnosť odpovede
KEEP_ALIVE = "10m"        # ako dlho ostane model v pamäti po poslednej otázke

# webová aplikácia
PORT = 8010

# delenie dokumentov
CHUNK_SIZE = 800          # znakov na jeden chunk
CHUNK_OVERLAP = 150       # prekryv medzi chunkmi

# hybridné vyhľadávanie (vektor + BM25)
TOP_K = 5                 # koľko chunkov ide do promptu
CANDIDATES = 30           # koľko najlepších kandidátov z každého zoznamu vstupuje do RRF
RRF_K = 60                # konštanta RRF
BM25_WEIGHT = 0.3         # váha poradia podľa kľúčových slov (vektorové poradie má váhu 1)
MIN_SIM = 0.35            # chunk s nižšou podobnosťou a bez zhody kľúčových slov sa zahodí
