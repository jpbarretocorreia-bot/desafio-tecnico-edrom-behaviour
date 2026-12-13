"""Desafio 2 - Interpretador de queda.

Ponto de partida: a regra que o robô usa hoje (fall_interpreter.py da EDROM),
já ajustada aos eixos deste kit. Melhore como achar melhor.
Não mude o nome da classe nem o formato da saída.
"""

LIMIAR = 6.0       # m/s²
AMOSTRAS = 20      # leituras seguidas acima do limiar


class InterpretadorQueda:
    def __init__(self):
        self.estado = 'em_pe'
        self.contador = 0

    def processar(self, t, ax, ay, az, gx, gy, gz):
        """Recebe uma leitura da IMU e devolve 'em_pe', 'caido_frente' ou 'caido_costas'.

        Acelerômetro em m/s², giroscópio em rad/s, 50 leituras por segundo.
        """
        if abs(ax) > LIMIAR or abs(ay) > LIMIAR:
            self.contador += 1
        else:
            self.contador = 0
            self.estado = 'em_pe'

        if self.contador > AMOSTRAS:
            if ax < -LIMIAR:
                self.estado = 'caido_frente'
            elif ax > LIMIAR:
                self.estado = 'caido_costas'

        return self.estado