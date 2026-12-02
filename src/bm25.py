import math
from collections import Counter

from text import words

STEM_LEN = 5      # slová sa skracujú na spoločný začiatok (torta, torty, tortu)


def tokenize(text: str) -> list[str]:
    return [w[:STEM_LEN] for w in words(text) if len(w) >= 3]


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in docs]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg = sum(self.lens) / max(len(self.lens), 1)
        df = Counter(t for tf in self.tfs for t in tf)
        n = len(docs)
        # váha slova: čím v menej úryvkoch je, tým väčšia (vzácne slovo je dôležitejšie)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> list[float]:
        q = set(tokenize(query))
        out = []
        for tf, ln in zip(self.tfs, self.lens):
            s = 0.0
            for t in q:
                if t in tf:
                    f = tf[t]
                    # body za slovo = váha slova × početnosť v úryvku (čoraz menší prínos pri opakovaní,
                    # dlhší úryvok ako priemer sa penalizuje)
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / self.avg))
            out.append(s)
        return out
