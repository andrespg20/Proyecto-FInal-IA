import random

from red import N_PARAMETROS, aptitud, recortar

PARTICULAS = 30
ITERACIONES = 30
W, C1, C2 = 0.7, 1.5, 1.5


def optimizar(semilla):
    azar = random.Random(semilla)
    pos = [[azar.uniform(-1, 1) for _ in range(N_PARAMETROS)] for _ in range(PARTICULAS)]
    vel = [[azar.uniform(-0.1, 0.1) for _ in range(N_PARAMETROS)] for _ in range(PARTICULAS)]
    inicial = pos[0][:]
    p_best = [p[:] for p in pos]
    p_nota = [float("-inf")] * PARTICULAS
    g_best, g_nota = None, float("-inf")
    historial = []

    for it in range(1, ITERACIONES + 1):
        notas = [aptitud(p) for p in pos]
        for i in range(PARTICULAS):
            if notas[i] > p_nota[i]:
                p_best[i], p_nota[i] = pos[i][:], notas[i]
            if notas[i] > g_nota:
                g_best, g_nota = pos[i][:], notas[i]
        i_max = max(range(PARTICULAS), key=lambda k: notas[k])
        historial.append({"generacion": it, "mejor": notas[i_max], "promedio": sum(notas) / PARTICULAS,"historica": g_nota, "theta": pos[i_max][:]})
        if it == ITERACIONES:
            break
        for i in range(PARTICULAS):
            for d in range(N_PARAMETROS):
                r1, r2 = azar.random(), azar.random()
                # se mueve un poco por inercia y otro poco hacia los mejores
                vel[i][d] = (W * vel[i][d] + C1 * r1 * (p_best[i][d] - pos[i][d])
                             + C2 * r2 * (g_best[d] - pos[i][d]))
            pos[i] = recortar([x + v for x, v in zip(pos[i], vel[i])])

    return {"theta": g_best, "aptitud": g_nota, "historial": historial, "inicial": inicial}
