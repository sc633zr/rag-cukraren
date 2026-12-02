import re
import unicodedata
from difflib import SequenceMatcher

# bežné pádové a rodové koncovky (po odstránení diakritiky), od najdlhších
ENDINGS = ("ovymi", "ovej", "ovym", "ovou", "ovych", "eho", "emu", "ymi", "ami", "ych", "och", "ach",
           "ova", "ovu", "ove", "ovy", "ou", "ej", "om", "ym", "am", "ov", "ia", "ie", "iu",
           "a", "e", "i", "o", "u", "y")


def fold(text: str) -> str:
    """Malé písmená bez diakritiky: 'Čokoláda' -> 'cokolada'."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", fold(text))


def stem(word: str) -> str:
    for ending in ENDINGS:
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[: -len(ending)]
    return word


def similar(a: str, b: str) -> bool:
    """Zhodujú sa dva základy slov? Toleruje inú príponu a drobný preklep."""
    if a == b:
        return True
    short, long = sorted((a, b), key=len)
    if len(short) >= 5 and long.startswith(short) and len(long) - len(short) <= 3:
        return True
    return len(short) >= 5 and SequenceMatcher(None, a, b).ratio() >= 0.84
