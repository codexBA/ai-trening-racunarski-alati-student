"""
Najosnovnija vektorska baza: lista u memoriji ovog procesa.

Zapis ima dva dijela:
    tekst   — odlomak koji covjek cita
    vector  — lista brojeva, jedan broj za svaku rijec iz vokabulara

Broj na poziciji i kaze koliko puta se rijec sa tim indeksom pojavljuje.
To je vektor. Pretraga trazi vektor zapisa koji je najslicniji vektoru pitanja.

Ista operacija radi u ChromaDB, pgvectoru i Pineconeu:
    sacuvaj vektore, na upit vrati najblize.
Razlika je od kuda brojevi dolaze i gdje se cuvaju.
Ovdje brojevi dolaze iz brojanja rijeci, a cuvaju se u Python listi.
Na Poglavlju 7 brojevi dolaze iz embedding modela, a cuvaju se u Chromi.

Kosinus, rucno, na tri ose (mostar, most, sarajevo):
    A = [1, 1, 0]   "stari most mostar"
    B = [1, 1, 0]   "mostar most"
    C = [0, 0, 1]   "sarajevo"
    cos(A, B) = 1   isti smjer
    cos(A, C) = 0   nijedna zajednicka rijec
"""

from __future__ import annotations

import math
import re
from pathlib import Path

# Ove rijeci stoje u skoro svakoj recenici. Ne nose temu, pa ne ulaze u vektor.
STOP_WORDS = {
    "a",
    "ali",
    "da",
    "i",
    "ili",
    "je",
    "kao",
    "koja",
    "koje",
    "koji",
    "kroz",
    "na",
    "od",
    "po",
    "pored",
    "sa",
    "se",
    "su",
    "te",
    "u",
    "za",
}

# "tece" i "teče" postaju isti token. Inace bi kosinus bio 0 za istu rijec.
_DIACRITICS = str.maketrans("čćžšđČĆŽŠĐ", "cczsdCCZSD")


def normalize(text: str) -> str:
    return text.lower().translate(_DIACRITICS)


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", normalize(text))
    return [word for word in words if word not in STOP_WORDS and len(word) > 1]


def load_chunks(path: Path) -> list[str]:
    """Jedan blok izmedju praznih redova je jedan zapis. Linije sa # se preskacu."""
    raw = path.read_text(encoding="utf-8")
    chunks: list[str] = []
    for block in re.split(r"\n\s*\n", raw):
        lines = [
            line.strip()
            for line in block.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        text = " ".join(lines).strip()
        if text:
            chunks.append(text)
    return chunks


def build_vocabulary(chunks: list[str]) -> dict[str, int]:
    """Svaka razlicita rijec dobije svoj indeks. Indeks je osa vektora."""
    words = sorted({word for chunk in chunks for word in tokenize(chunk)})
    return {word: index for index, word in enumerate(words)}


def embed(text: str, vocabulary: dict[str, int]) -> list[float]:
    """
    Tekst -> vektor.

    Duzina vektora je broj rijeci u vokabularu.
    Rijec koje nema u dokumentima ne dobija osu: ne mozemo je prebrojati
    u prostoru koji su dokumenti vec fiksirali.
    """
    vector = [0.0] * len(vocabulary)
    for word in tokenize(text):
        index = vocabulary.get(word)
        if index is not None:
            vector[index] += 1.0
    return vector


def cosine(left: list[float], right: list[float]) -> float:
    """
    1 = isti smjer (iste rijeci, isti omjeri).
    0 = nijedna zajednicka rijec, ili prazan vektor.
    Negativan skor ovdje ne nastaje: brojevi rijeci su >= 0.
    """
    dot = sum(a * b for a, b in zip(left, right))
    norm_left = math.sqrt(sum(a * a for a in left))
    norm_right = math.sqrt(sum(b * b for b in right))
    if norm_left == 0.0 or norm_right == 0.0:
        return 0.0
    return dot / (norm_left * norm_right)


def nonzero_words(vector: list[float], vocabulary: dict[str, int]) -> list[dict]:
    """Cita vektor kao spisak rijeci. Nule se ne ispisuju: one su 'rijec se ne pojavljuje'."""
    by_index = {index: word for word, index in vocabulary.items()}
    return [
        {"rijec": by_index[index], "broj": int(value)}
        for index, value in enumerate(vector)
        if value > 0
    ]


class VectorStore:
    """Baza = lista zapisa. Nema diska, nema SQL-a, nema servera baze."""

    def __init__(self, path: Path):
        chunks = load_chunks(path)
        if not chunks:
            raise ValueError(f"Nema odlomaka u {path}")
        self.path = path
        self.vocabulary = build_vocabulary(chunks)
        self.records = [
            {"text": chunk, "vector": embed(chunk, self.vocabulary)} for chunk in chunks
        ]

    @property
    def dimension(self) -> int:
        return len(self.vocabulary)

    def search(self, question: str, top_k: int = 2) -> list[dict]:
        """Upit postane vektor. Svaki zapis dobije kosinus. Vrati top_k, najveci prvi."""
        query_vector = embed(question, self.vocabulary)
        ranked = []
        for record in self.records:
            score = cosine(query_vector, record["vector"])
            ranked.append(
                {
                    "tekst": record["text"],
                    "slicnost": round(score, 4),
                    "rijeci": nonzero_words(record["vector"], self.vocabulary),
                }
            )
        ranked.sort(key=lambda item: item["slicnost"], reverse=True)
        return ranked[:top_k]

    def query_words(self, question: str) -> list[dict]:
        """Koje rijeci iz pitanja baza uopste poznaje. Ostale ne uticu na skor."""
        return nonzero_words(embed(question, self.vocabulary), self.vocabulary)

    def snapshot(self) -> dict:
        words_in_order = [""] * self.dimension
        for word, index in self.vocabulary.items():
            words_in_order[index] = word
        return {
            "opis": (
                "Vektorska baza je ova lista. Svaki zapis cuva tekst i vektor. "
                "Pretraga poredi vektor pitanja sa svakim vektorom i sortira po kosinusu."
            ),
            "broj_zapisa": len(self.records),
            "dimenzija": self.dimension,
            "vokabular": words_in_order,
            "zapisi": [
                {
                    "tekst": record["text"],
                    "vektor": record["vector"],
                    "rijeci": nonzero_words(record["vector"], self.vocabulary),
                }
                for record in self.records
            ],
        }
