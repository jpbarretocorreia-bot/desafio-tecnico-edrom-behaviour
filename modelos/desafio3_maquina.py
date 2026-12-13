"""Desafio 3 - Máquina de estados.

FSM reativa com temporizador (1,5 s parado após levantar) e prioridade
para recuperação de queda, seguida de parada ao chegar perto da bola.
"""

TEMPO_POS_LEVANTAR = 1.5  
DT = 0.1                  


class MaquinaEstados:
    def __init__(self):
        self.estado = 'parado'
        self.levantando = None        
        self.tempo_parado_restante = 0.0
        self.ultimo_t = None

    def _delta_t(self, t):
        if self.ultimo_t is None:
            dt = DT
        else:
            dt = t - self.ultimo_t
            if dt <= 0 or dt > 1.0:
                dt = DT
        self.ultimo_t = t
        return dt

    def passo(self, t, bola_vista, lado, perto, queda):
        """Chamado 10 vezes por segundo.

        Entrada: t (s), bola_vista (bool), lado ('esquerda'/'centro'/'direita'),
                 perto (bool), queda ('em_pe'/'caido_frente'/'caido_costas').
        Saída: a ação desta passada, uma de:
               'andar', 'procurar', 'parar', 'levantar_frente', 'levantar_costas'.
        """
        dt = self._delta_t(t)

        # 1. Se caiu, prioriza o levantamento correspondente
        if queda == 'caido_frente':
            self.levantando = 'levantar_frente'
            self.tempo_parado_restante = TEMPO_POS_LEVANTAR
            self.estado = 'levantando'
            return 'levantar_frente'

        if queda == 'caido_costas':
            self.levantando = 'levantar_costas'
            self.tempo_parado_restante = TEMPO_POS_LEVANTAR
            self.estado = 'levantando'
            return 'levantar_costas'

        # 2. Se estava levantando e agora voltou a 'em_pe', inicia/mantém a pausa de 1,5 s
        if self.estado == 'levantando' and queda == 'em_pe':
            self.levantando = None
            self.estado = 'parado_pos_levantar'

        if self.estado == 'parado_pos_levantar':
            if self.tempo_parado_restante > 0.0:
                self.tempo_parado_restante = max(0.0, self.tempo_parado_restante - dt)
                return 'parar'
            self.estado = 'ativo'

        # 3. Comportamento normal em pé: perto -> parar; bola_vista -> andar; senão -> procurar
        if perto:
            self.estado = 'parado'
            return 'parar'

        if bola_vista:
            self.estado = 'andar'
            return 'andar'

        self.estado = 'procurar'
        return 'procurar'