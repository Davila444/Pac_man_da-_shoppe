import pygame

from jogo import config


class Personagem:
    """Movimento pela grade, comum ao Pac-Man e aos fantasmas.

    A posição é guardada como: a última célula cujo centro foi alcançado,
    a direção atual e quantos pixels já andou rumo à próxima célula.
    """

    def __init__(self, labirinto, celula, velocidade):
        self.labirinto = labirinto
        self.velocidade = velocidade
        self.rect = pygame.Rect(0, 0, config.TAMANHO_PERSONAGEM, config.TAMANHO_PERSONAGEM)
        self.posicionar(celula)

    def posicionar(self, celula):
        self.celula = celula
        self.direcao = None
        self.progresso = 0
        self.rect.center = self.labirinto.centro(celula)

    def escolher_direcao(self):
        """Chamado no centro de cada célula. Cada personagem decide do seu jeito."""
        raise NotImplementedError

    def inverter(self):
        """Dá meia-volta, inclusive no meio de um corredor."""
        if self.direcao is None:
            return
        if self.progresso > 0:
            self.celula = self.labirinto.vizinha(self.celula, self.direcao)
            self.progresso = self.labirinto.tamanho_celula - self.progresso
        self.direcao = (-self.direcao[0], -self.direcao[1])

    def mover(self):
        tamanho = self.labirinto.tamanho_celula
        restante = self.velocidade
        while restante > 0:
            if self.progresso == 0:
                self.escolher_direcao()
                if self.direcao is None or not self.labirinto.aberta(self.celula, self.direcao):
                    break  # parede à frente: fica parado no centro

            passo = min(restante, tamanho - self.progresso)
            self.progresso += passo
            restante -= passo

            if self.progresso == tamanho:
                self.celula = self.labirinto.vizinha(self.celula, self.direcao)
                self.progresso = 0

        x, y = self.labirinto.centro(self.celula)
        if self.direcao is not None:
            x += self.direcao[0] * self.progresso
            y += self.direcao[1] * self.progresso
        self.rect.center = (x, y)
