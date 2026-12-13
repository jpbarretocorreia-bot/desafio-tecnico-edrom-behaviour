"""Desafio 5 - Quatro robôs: onde está a bola e quem vai nela.

Ponto de partida ingênuo: vai na bola quem a vê mais perto, e não estima a posição da bola.
Melhore. Não mude o nome da classe nem o formato da saída.
"""


class DecisorQuatro:
    def passo(self, t, robos):
        """Chamado 10 vezes por segundo.

        Entrada: robos é uma lista de 4 dicts (r1..r4) com x, y (m), theta (rad), bola_dist (m) e bola_ang (rad).
                 Os campos são None quando o robô não vê a bola (ou não manda dados).
        Saída: tupla (papeis, bola_x, bola_y)
               - papeis: lista de 4 papéis, 'atacante' ou 'defensor', na ordem de robos
               - bola_x, bola_y: onde o time acha que a bola está no campo (m), ou None se não sabe.
        """
        dist = [r['bola_dist'] if r['bola_dist'] is not None else float('inf') for r in robos]
        atacante = dist.index(min(dist))
        return ['atacante' if i == atacante else 'defensor' for i in range(len(robos))], None, None
