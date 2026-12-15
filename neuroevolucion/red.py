import math

from juego import Juego

N_PARAMETROS = 21          
LIMITE = 5.0               
ESCENARIOS = (1, 2, 3)     


def propagar(theta, x):
    suma = theta[20]
    for j in range(4):
        z = theta[16 + j]
        for i in range(3):
            z += theta[j * 3 + i] * x[i]
        suma += theta[12 + j] * math.tanh(z)
    return 1 / (1 + math.exp(-suma))


def jugar(theta, semilla):
    juego = Juego(semilla)
    while not juego.terminado():
        juego.paso(propagar(theta, juego.estado()) >= 0.5)
    return juego


def aptitud(theta):
    """Promedio de D + 100*O en los escenarios de entrenamiento."""
    return sum(jugar(theta, s).aptitud() for s in ESCENARIOS) / len(ESCENARIOS)


def recortar(theta):
    return [max(-LIMITE, min(LIMITE, v)) for v in theta]
