"""Base de conocimiento de trámites y búsqueda por similitud (TF-IDF en Python puro).

Se usa como capa de recuperación (RAG ligero): encuentra el trámite más parecido
a la pregunta del alumno. Si hay API de IA configurada, ese contexto se pasa al LLM;
si no, se responde directamente con la respuesta de la base.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "faq.json"

STOPWORDS = {
    "a", "al", "como", "con", "cual", "cuando", "de", "del", "el", "en", "es",
    "hay", "la", "las", "lo", "los", "me", "mi", "mis", "necesito", "para",
    "por", "puedo", "que", "quiero", "se", "si", "tengo", "un", "una", "y", "yo",
    "hacer", "pedir", "solicitar", "donde", "ayuda", "hola",
}


def normalizar(texto: str) -> list[str]:
    """Minúsculas, sin acentos, sin signos y sin stopwords."""
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    tokens = re.findall(r"[a-z0-9]+", texto)
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


@dataclass
class Resultado:
    tramite_id: str
    tramite: str
    respuesta: str
    requiere_solicitud: bool
    score: float


class BaseConocimiento:
    def __init__(self, ruta: Path = DATA_PATH, umbral: float = 0.12):
        self.umbral = umbral
        self.docs = json.loads(Path(ruta).read_text(encoding="utf-8"))
        self._tokens = [
            normalizar(" ".join(d["palabras_clave"]) + " " + d["tramite"] + " " + d["respuesta"])
            + normalizar(" ".join(d["palabras_clave"])) * 2  # peso extra a palabras clave
            for d in self.docs
        ]
        n = len(self.docs)
        df = Counter(t for toks in self._tokens for t in set(toks))
        self._idf = {t: math.log((1 + n) / (1 + c)) + 1 for t, c in df.items()}
        self._vecs = [self._vector(toks) for toks in self._tokens]

    def _vector(self, tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        vec = {t: c * self._idf.get(t, 0.0) for t, c in tf.items()}
        norma = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norma for t, v in vec.items()}

    def buscar(self, pregunta: str) -> Resultado | None:
        q = self._vector(normalizar(pregunta))
        if not q:
            return None
        mejor_i, mejor_s = -1, 0.0
        for i, d in enumerate(self._vecs):
            s = sum(v * d.get(t, 0.0) for t, v in q.items())
            if s > mejor_s:
                mejor_i, mejor_s = i, s
        if mejor_i < 0 or mejor_s < self.umbral:
            return None
        d = self.docs[mejor_i]
        return Resultado(d["id"], d["tramite"], d["respuesta"], d["requiere_solicitud"], round(mejor_s, 3))

    def tramites(self) -> list[dict]:
        return [{"id": d["id"], "tramite": d["tramite"]} for d in self.docs]
