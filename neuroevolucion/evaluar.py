"""Compara antes y después en pistas que no se usaron para entrenar."""
import json
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from red import jugar

PRUEBA = (101, 102, 103, 104, 105)


def medir(theta):
    partidas = []
    for semilla in PRUEBA:
        j = jugar(theta, semilla)
        partidas.append({"semilla": semilla, "distancia": j.distancia, "obstaculos": j.superados, "tiempo": j.pasos / 60, "aptitud": j.aptitud()})
    return partidas


def media(partidas, clave):
    return statistics.mean(p[clave] for p in partidas)


def main():
    salida = {}
    for nombre in ("ga", "pso"):
        with open(f"resultados/mejor_{nombre}.json") as f:
            r = json.load(f)
        salida[nombre] = {"antes": medir(r["inicial"]), "despues": medir(r["theta"])}
        print(nombre.upper())
        for clave in ("distancia", "obstaculos", "tiempo", "aptitud"):
            a, d = media(salida[nombre]["antes"], clave), media(salida[nombre]["despues"], clave)
            print(f"  {clave:11s} antes {a:8.1f}   despues {d:8.1f}")
    with open("resultados/antes_despues.json", "w") as f:
        json.dump(salida, f, indent=1)

    plt.figure(figsize=(8, 4.5))
    x = range(len(PRUEBA))
    for k, (nombre, momento, etiqueta) in enumerate((("ga", "antes", "Antes"), ("ga", "despues", "Después, GA"), ("pso", "despues", "Después, PSO"))):
        plt.bar([i + (k - 1) * 0.27 for i in x], [p["aptitud"] for p in salida[nombre][momento]], 0.27,
                label=etiqueta)
    plt.xticks(list(x), [f"Escenario {s}" for s in PRUEBA])
    plt.ylabel("Aptitud")
    plt.legend()
    plt.tight_layout()
    plt.savefig("resultados/antes_despues.png", dpi=200)


if __name__ == "__main__":
    main()
