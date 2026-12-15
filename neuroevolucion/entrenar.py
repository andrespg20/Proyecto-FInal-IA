import csv
import json
import statistics
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import ga
import pso

SEMILLAS = (11, 12, 13, 14, 15)
ALGORITMOS = {"GA": ga.optimizar, "PSO": pso.optimizar}
SALIDA = "resultados/"


def convergencia(historial):
    meta = 0.9 * historial[-1]["historica"]
    return next(h["generacion"] for h in historial if h["historica"] >= meta)


def main():
    corridas, resumen = {}, []
    for nombre, optimizar in ALGORITMOS.items():
        corridas[nombre] = []
        for semilla in SEMILLAS:
            inicio = time.time()
            r = optimizar(semilla)
            r["tiempo"] = time.time() - inicio
            r["semilla"] = semilla
            r["convergencia"] = convergencia(r["historial"])
            corridas[nombre].append(r)
            print(nombre, semilla, round(r["aptitud"]), r["convergencia"], round(r["tiempo"], 1))

    with open(SALIDA + "historial.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["algoritmo", "semilla", "generacion", "mejor", "promedio", "mejor_historica"])
        for nombre, lista in corridas.items():
            for r in lista:
                for h in r["historial"]:
                    w.writerow([nombre, r["semilla"], h["generacion"], round(h["mejor"], 1),
                                round(h["promedio"], 1), round(h["historica"], 1)])

    for nombre, lista in corridas.items():
        finales = [r["aptitud"] for r in lista]
        resumen.append({
            "algoritmo": nombre,
            "mejor": max(finales),
            "promedio_final": statistics.mean(finales),
            "desviacion": statistics.stdev(finales),
            "convergencia": statistics.mean(r["convergencia"] for r in lista),
            "tiempo": statistics.mean(r["tiempo"] for r in lista),
        })
        elegida = max(lista, key=lambda r: (r["aptitud"], -r["convergencia"]))
        with open(f"{SALIDA}mejor_{nombre.lower()}.json", "w") as f:
            json.dump(elegida, f, indent=1)
        graficar_corrida(nombre, elegida)

    with open(SALIDA + "resumen.json", "w") as f:
        json.dump(resumen, f, indent=1)
    graficar_comparacion(corridas)


def graficar_corrida(nombre, r):
    gen = [h["generacion"] for h in r["historial"]]
    plt.figure(figsize=(8, 4.5))
    for clave, etiqueta in (("mejor", "Mejor de la generación"), ("promedio", "Promedio"),
                            ("historica", "Mejor histórica")):
        plt.plot(gen, [h[clave] for h in r["historial"]], label=etiqueta)
    plt.xlabel("Generación" if nombre == "GA" else "Iteración")
    plt.ylabel("Aptitud")
    plt.title(f"{nombre}, ejecución con semilla {r['semilla']}")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{SALIDA}aptitud_{nombre.lower()}.png", dpi=200)
    plt.close()


def graficar_comparacion(corridas):
    plt.figure(figsize=(8, 4.5))
    for nombre, color in (("GA", "tab:blue"), ("PSO", "tab:orange")):
        for clave, estilo, etiqueta in (("historica", "-", "mejor histórica"), ("promedio", "--", "promedio")):
            columnas = zip(*[[h[clave] for h in r["historial"]] for r in corridas[nombre]])
            plt.plot(range(1, 31), [statistics.mean(c) for c in columnas], estilo, color=color, label=f"{nombre}, {etiqueta}")
    plt.xlabel("Generación o iteración")
    plt.ylabel("Aptitud (media de 5 ejecuciones)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(SALIDA + "comparacion_ga_pso.png", dpi=200)
    plt.close()


if __name__ == "__main__":
    main()
