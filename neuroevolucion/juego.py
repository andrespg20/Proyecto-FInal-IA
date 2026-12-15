import random

ANCHO = 900
DINO_X, DINO_ANCHO, DINO_ALTO = 60, 40, 44
OBS_ANCHO = 25
VEL_INICIAL, VEL_MAXIMA, ACELERACION = 6.0, 14.0, 0.004
IMPULSO, GRAVEDAD = 12.0, 0.7
LIMITE_PASOS = 3000  


class Juego:
    def __init__(self, semilla):
        self.azar = random.Random(semilla) 
        self.y = 0.0         
        self.vy = 0.0
        self.velocidad = VEL_INICIAL
        self.distancia = 0.0
        self.superados = 0
        self.pasos = 0
        self.vivo = True
        self.obstaculos = [[ANCHO, self.azar.randint(30, 60), False]]

    def terminado(self):
        return not self.vivo or self.pasos >= LIMITE_PASOS

    def siguiente(self):
        for obs in self.obstaculos:
            if obs[0] + OBS_ANCHO > DINO_X:
                return obs

    def estado(self):
        obs = self.siguiente()
        x1 = (obs[0] - DINO_X) / ANCHO
        x2 = obs[1] / 60
        x3 = self.velocidad / VEL_MAXIMA
        return x1, x2, x3

    def paso(self, saltar):
        # solo puede saltar si está en el piso
        if saltar and self.y == 0:
            self.vy = IMPULSO
        self.y += self.vy
        if self.y > 0:
            self.vy -= GRAVEDAD
        else:
            self.y, self.vy = 0.0, 0.0

        for obs in self.obstaculos:
            obs[0] -= self.velocidad
            choca_x = obs[0] < DINO_X + DINO_ANCHO and obs[0] + OBS_ANCHO > DINO_X
            if choca_x and self.y < obs[1]:
                self.vivo = False
            if not obs[2] and obs[0] + OBS_ANCHO < DINO_X:
                obs[2] = True
                self.superados += 1

        # cuando entra el último se pone otro, con espacio para alcanzar a caer
        if self.obstaculos[-1][0] < ANCHO:
            hueco = self.velocidad * 36 + self.azar.randint(0, 300)
            self.obstaculos.append([self.obstaculos[-1][0] + hueco, self.azar.randint(30, 60), False])
        if self.obstaculos[0][0] + OBS_ANCHO < 0:
            self.obstaculos.pop(0)

        self.distancia += self.velocidad / 10
        self.velocidad = min(VEL_MAXIMA, self.velocidad + ACELERACION)
        self.pasos += 1

    def aptitud(self):
        return self.distancia + 100 * self.superados
