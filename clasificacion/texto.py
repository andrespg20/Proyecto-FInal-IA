"""Las tres formas de limpiar el texto."""
import string

import simplemma
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

SIN_PUNTUACION = str.maketrans(string.punctuation, " " * len(string.punctuation))


def normalizar(texto):
    """P1: minusculas y sin signos de puntuacion."""
    return " ".join(texto.lower().translate(SIN_PUNTUACION).split())


def sin_vacias(texto):
    """P2: ademas quita las palabras vacias."""
    return " ".join(p for p in normalizar(texto).split() if p not in ENGLISH_STOP_WORDS)


def lematizar(texto):
    """P3: ademas lleva cada palabra a su forma base."""
    return " ".join(simplemma.lemmatize(p, lang="en") for p in sin_vacias(texto).split())


preparar = {"P1": normalizar, "P2": sin_vacias, "P3": lematizar}
