import random

from red import N_PARAMETROS, aptitud, recortar

POBLACION = 30
GENERACIONES = 30
PROB_CRUCE = 0.8
PROB_MUTACION = 0.1     
SIGMA = 2.0             
TORNEO = 3


def torneo(poblacion, notas, azar):
    candidatos = azar.sample(range(len(poblacion)), TORNEO)
    return poblacion[max(candidatos, key=lambda i: notas[i])]


def cruzar(p1, p2, azar):
    if azar.random() >= PROB_CRUCE:
        return p1[:]
    return [x if azar.random() < 0.5 else y for x, y in zip(p1, p2)]


def mutar(hijo, azar):
    return recortar([w + azar.gauss(0, SIGMA) if azar.random() < PROB_MUTACION else w for w in hijo])


def optimizar(semilla):
    azar = random.Random(semilla)
    poblacion = [[azar.uniform(-1, 1) for _ in range(N_PARAMETROS)] for _ in range(POBLACION)]
    inicial = poblacion[0][:]          # una red sin entrenar para comparar después
    historial = []
    mejor, mejor_nota = None, float("-inf")

    for gen in range(1, GENERACIONES + 1):
        notas = [aptitud(ind) for ind in poblacion]
        i = max(range(POBLACION), key=lambda k: notas[k])
        if notas[i] > mejor_nota:
            mejor, mejor_nota = poblacion[i][:], notas[i]
        historial.append({"generacion": gen, "mejor": notas[i], "promedio": sum(notas) / POBLACION,"historica": mejor_nota, "theta": poblacion[i][:]})
        if gen == GENERACIONES:
            break
        nueva = [mejor[:]]             # el mejor pasa tal cual, así no se pierde
        while len(nueva) < POBLACION:
            hijo = cruzar(torneo(poblacion, notas, azar), torneo(poblacion, notas, azar), azar)
            nueva.append(mutar(hijo, azar))
        poblacion = nueva

    return {"theta": mejor, "aptitud": mejor_nota, "historial": historial, "inicial": inicial}
