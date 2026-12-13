"""Desafio 4 - Dois robôs: onde está a bola e quem vai nela.

Ponto de partida ingênuo: vai na bola quem a vê mais perto, e não estima a posição da bola.
Melhore. Não mude o nome da classe nem o formato da saída.
"""


class DecisorPapeis:
    def passo(self, t, r1, r2):
        """Chamado 10 vezes por segundo.

        Entrada: r1 e r2 são dicts com x, y (m), theta (rad), bola_dist (m) e bola_ang (rad).
                 bola_dist e bola_ang são None quando o robô não vê a bola.
        Saída: tupla (papel_r1, papel_r2, bola_x, bola_y)
               - papel: 'atacante' ou 'defensor'
               - bola_x, bola_y: onde o time acha que a bola está no campo (m), ou None se não sabe.
        """
        d1 = r1['bola_dist'] if r1['bola_dist'] is not None else float('inf')
        d2 = r2['bola_dist'] if r2['bola_dist'] is not None else float('inf')
        if d1 <= d2:
            return 'atacante', 'defensor', None, None
        return 'defensor', 'atacante', None, None
