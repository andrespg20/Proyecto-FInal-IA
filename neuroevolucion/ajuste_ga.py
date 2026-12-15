import statistics

import ga


def aritmetico(p1, p2, azar):
    """H = a*P1 + (1-a)*P2."""
    if azar.random() >= ga.PROB_CRUCE:
        return p1[:]
    a = azar.random()
    return [a * x + (1 - a) * y for x, y in zip(p1, p2)]


if __name__ == "__main__":
    uniforme = ga.cruzar
    for nombre, cruce in (("Aritmético", aritmetico), ("Uniforme", uniforme)):
        for sigma in (0.5, 1.0, 2.0):
            ga.cruzar, ga.SIGMA = cruce, sigma
            notas = [ga.optimizar(s)["aptitud"] for s in range(1, 6)]
            llegan = sum(n > 9000 for n in notas)
            print(f"{nombre:10s} sigma={sigma}: promedio {statistics.mean(notas):.0f}, máximo en {llegan} de 5")
