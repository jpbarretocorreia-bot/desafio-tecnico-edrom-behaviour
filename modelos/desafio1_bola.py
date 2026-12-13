"""Desafio 1 - Interpretador da bola.

Ponto de partida: a regra que o robô usa hoje (ball_interpreter.py da EDROM).
Melhore como achar melhor. Não mude o nome da classe nem o formato da saída.
"""
import math

LARGURA, ALTURA = 640, 480


class InterpretadorBola:
    def __init__(self):
        self.bola_vista = False
        self.lado = 'centro'          # último lado em que a bola foi vista
        self.perto = False
        self.quadros_sem_bola = 0

    def processar(self, t, deteccao, x_min, y_min, x_max, y_max):

        if not hasattr(self, 'distancia_m'):
            self.distancia_m = None

        """Recebe um quadro do detector e devolve a interpretação.

        Entrada: t (s), deteccao (1 se o detector achou a bola), caixa em pixels (NaN se não achou).
        Saída: dict com bola_vista (bool), lado ('esquerda'/'centro'/'direita'),
               perto (bool) e distancia_m (float, ou None se a bola não estiver vista).
        """
        if deteccao:
            self.bola_vista = True
            self.quadros_sem_bola = 0
            area = (x_max - x_min) * (y_max - y_min)
            x = (x_min + x_max) / 2
            largura_px = x_max - x_min
            altura_px = y_max - y_min
            p = (largura_px + altura_px) / 2
            f = (LARGURA / 2) / math.tan(math.radians(35))
            self.distancia_m = (0.14 * f) / p if p > 0 else None

            if x < 0.4 * LARGURA:
                self.lado = 'esquerda'
            elif x > 0.6 * LARGURA:
                self.lado = 'direita'
            else:
                self.lado = 'centro'
            self.perto = area > 128 * 128
        else:
            self.quadros_sem_bola += 1
            if self.quadros_sem_bola > 20:
                self.bola_vista = False
                self.perto = False

        return {'bola_vista': self.bola_vista, 'lado': self.lado,
                'perto': self.perto, 'distancia_m': self.distancia_m}