"""Naive Bayes contra Random Forest para clasificar requisitos."""
import warnings

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             f1_score)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from texto import preparar

warnings.filterwarnings("ignore")
SEMILLA = 42
CLASES = {"F": "Funcional", "SE": "Seguridad", "PE": "Rendimiento", "US": "Usabilidad"}
POR_CLASE = 40

filas = []
# los datos vienen en dos archivos, cada línea es etiqueta:requisito
for archivo in ("datos/nfr.txt", "datos/test.txt"):
    with open(archivo, encoding="utf-8", errors="replace") as f:
        for linea in f:
            etiqueta, _, texto = linea.replace("\ufffd", "'").strip().partition(":")
            if texto.strip():
                filas.append((etiqueta.strip(), texto.strip()))
datos = pd.DataFrame(filas, columns=["etiqueta", "texto"])
print("Registros:", len(datos))
print("Faltantes:", int(datos.isna().sum().sum()))
print("Textos duplicados:", int(datos.texto.str.lower().duplicated().sum()))
print(datos.etiqueta.value_counts())

limpio = datos.drop_duplicates(subset="texto")
limpio = limpio[limpio.etiqueta.isin(CLASES)]
print(limpio.etiqueta.value_counts())
# se toman 40 de cada clase para que quede parejo
muestra = limpio.groupby("etiqueta").sample(POR_CLASE, random_state=SEMILLA).reset_index(drop=True)
muestra["clase"] = muestra.etiqueta.map(CLASES)
muestra["palabras"] = muestra.texto.str.split().str.len()
print(muestra.groupby("clase").palabras.describe().round(1))
muestra[["texto", "clase"]].to_csv("datos/muestra_160.csv", index=False)

datos.etiqueta.value_counts().plot.bar(figsize=(8, 4), title="Distribución del conjunto original")
plt.tight_layout()
plt.savefig("resultados/distribucion.png", dpi=200)
plt.show()

# la prueba se aparta desde aquí y no se toca hasta el final
X_ent, X_pru, y_ent, y_pru = train_test_split(
    muestra.texto, muestra.clase, test_size=0.2, stratify=muestra.clase, random_state=SEMILLA)
print(len(X_ent), "entrenamiento,", len(X_pru), "prueba")

NIVELES = {"P1": "minúsculas y sin puntuación", "P2": "P1 sin palabras vacías", "P3": "P2 con lematización"}
MODELOS = {
    "Naive Bayes": [(f"alpha={a}", MultinomialNB(alpha=a)) for a in (0.1, 0.5, 1.0, 2.0)],
    "Random Forest": [(f"árboles={n}, profundidad={p}", RandomForestClassifier(n_estimators=n, max_depth=p, random_state=SEMILLA))
                      for n, p in ((50, 10), (100, 10), (200, 10), (200, 20), (200, None))],
}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)


# el vectorizador va en el pipeline para que no vea los datos de validación
def crear(nivel, ngramas, modelo):
    vec = CountVectorizer(preprocessor=preparar[nivel], ngram_range=(1, ngramas))
    return Pipeline([("bow", vec), ("clf", modelo)])


resultados, pipelines = [], {}
for nombre, configuraciones in MODELOS.items():
    for nivel in NIVELES:
        for ngramas in (1, 2):
            for parametros, modelo in configuraciones:
                p = crear(nivel, ngramas, modelo)
                r = cross_validate(p, X_ent, y_ent, cv=cv, scoring=["accuracy", "f1_macro"], return_train_score=True)
                clave = len(resultados)
                pipelines[clave] = p
                resultados.append({"id": clave, "modelo": nombre, "preprocesamiento": nivel,
                                   "ngramas": f"1-{ngramas}", "parametros": parametros,
                                   "accuracy_cv": r["test_accuracy"].mean(), "f1_cv": r["test_f1_macro"].mean(),
                                   "desv_f1": r["test_f1_macro"].std(), "f1_entrenamiento": r["train_f1_macro"].mean()})
tabla = pd.DataFrame(resultados)
tabla.to_csv("resultados/experimentos.csv", index=False)
print(len(tabla), "configuraciones")
for nombre in MODELOS:
    print(nombre)
    print(tabla[tabla.modelo == nombre].sort_values("f1_cv", ascending=False).head(5).to_string(index=False))

for columna in ("preprocesamiento", "ngramas", "parametros"):
    print(tabla.groupby(["modelo", columna]).f1_cv.mean().round(4), "\n")

# ya con la mejor configuración de cada uno se mide en prueba
finales, etiquetas = {}, list(CLASES.values())
for nombre in MODELOS:
    fila = tabla[tabla.modelo == nombre].sort_values(["f1_cv", "desv_f1"], ascending=[False, True]).iloc[0]
    modelo = pipelines[fila.id].fit(X_ent, y_ent)
    pred = modelo.predict(X_pru)
    finales[nombre] = {"modelo": modelo, "config": fila.to_dict(), "pred": pred}
    print(nombre, fila.preprocesamiento, fila.ngramas, fila.parametros)
    print(classification_report(y_pru, pred, labels=etiquetas, digits=4))
    print("F1 macro en entrenamiento:", round(f1_score(y_ent, modelo.predict(X_ent), average="macro"), 4))
    ConfusionMatrixDisplay.from_predictions(y_pru, pred, labels=etiquetas, cmap="Blues", colorbar=False)
    plt.title(nombre)
    plt.xlabel("Clase predicha")
    plt.ylabel("Clase real")
    plt.tight_layout()
    plt.savefig(f"resultados/matriz_{nombre.split()[0].lower()}.png", dpi=200)
    plt.show()

resumen = tabla.loc[tabla.groupby(["modelo", "preprocesamiento"]).f1_cv.idxmax()]
resumen.pivot(index="preprocesamiento", columns="modelo", values="f1_cv").plot.bar(figsize=(8, 4), ylim=(0, 1))
plt.ylabel("F1 macro (validación cruzada)")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig("resultados/comparacion_f1.png", dpi=200)
plt.show()

detalle = pd.DataFrame({"texto": X_pru, "real": y_pru, **{n: f["pred"] for n, f in finales.items()}})
detalle.to_csv("resultados/predicciones_prueba.csv", index=False)
print(detalle.to_string(index=False, max_colwidth=110))
joblib.dump({n: f["modelo"] for n, f in finales.items()}, "modelos.joblib")
