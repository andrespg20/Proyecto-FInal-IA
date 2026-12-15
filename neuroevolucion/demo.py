import json
import sys

import pygame

from juego import DINO_ALTO, DINO_ANCHO, DINO_X, OBS_ANCHO, Juego
from red import propagar

ANCHO, ALTO, SUELO, FPS = 900, 360, 290, 60
FONDO, GRIS, VERDE = (247, 247, 247), (70, 70, 70), (40, 120, 70)


def dibujar(pantalla, fuente, juego, titulo, salida):
    pantalla.fill(FONDO)
    pygame.draw.line(pantalla, GRIS, (0, SUELO), (ANCHO, SUELO), 2)
    # dinosaurio
    x, y = DINO_X, SUELO - DINO_ALTO - juego.y
    color = VERDE if juego.vivo else (180, 60, 50)
    pygame.draw.rect(pantalla, color, (x, y + 14, DINO_ANCHO - 12, DINO_ALTO - 26))
    pygame.draw.rect(pantalla, color, (x + 18, y, DINO_ANCHO - 18, 20))
    pygame.draw.rect(pantalla, FONDO, (x + 25, y + 4, 4, 4))
    pata = 6 if (juego.pasos // 6) % 2 else 0
    pygame.draw.rect(pantalla, color, (x + 4, y + DINO_ALTO - 12, 6, 12 - pata))
    pygame.draw.rect(pantalla, color, (x + 18, y + DINO_ALTO - 12, 6, 6 + pata))
    # obstaculos
    for obs_x, alto, _ in juego.obstaculos:
        pygame.draw.rect(pantalla, GRIS, (obs_x, SUELO - alto, OBS_ANCHO, alto))
    lineas = [titulo, f"Distancia {juego.distancia:6.0f}   Obstáculos {juego.superados:3d}   Aptitud {juego.aptitud():6.0f}", f"Velocidad {juego.velocidad:4.1f}   Salida de la red {salida:4.2f}"]
    for k, texto in enumerate(lineas):
        pantalla.blit(fuente.render(texto, True, GRIS), (20, 15 + 26 * k))


def partidas(modo, algoritmo="ga"):
    """Lista de (titulo, pesos, semilla, segundos maximos)."""
    with open(f"resultados/mejor_{algoritmo}.json") as f:
        r = json.load(f)
    nombre = algoritmo.upper()
    if modo == "antes":
        return [("Antes del entrenamiento: pesos aleatorios", r["inicial"], 101, 50)]
    if modo == "despues":
        return [(f"Después del entrenamiento con {nombre}", r["theta"], 101, 50)]
    lista = []
    for h in r["historial"]:
        if h["generacion"] in (1, 5, 10, 15, 20, 25, 30):
            titulo = f"{nombre}, {'generación' if algoritmo == 'ga' else 'iteración'} {h['generacion']}: aptitud del mejor {h['mejor']:.0f}"
            lista.append((titulo, h["theta"], 1, 6))
    return lista


def cuadros(pantalla, fuente, lista):
    for titulo, theta, semilla, segundos in lista:
        juego = Juego(semilla)
        salida = 0.0
        while not juego.terminado() and juego.pasos < segundos * FPS:
            salida = propagar(theta, juego.estado())
            juego.paso(salida >= 0.5)
            dibujar(pantalla, fuente, juego, titulo, salida)
            yield
        for _ in range(FPS):
            yield


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "despues"
    algoritmo = sys.argv[2] if len(sys.argv) > 2 else "ga"
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Neuroevolución: Dino")
    fuente = pygame.font.Font(None, 26)

    reloj = pygame.time.Clock()
    for _ in cuadros(pantalla, fuente, partidas(modo, algoritmo)):
        if any(e.type == pygame.QUIT for e in pygame.event.get()):
            break
        pygame.display.flip()
        reloj.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
