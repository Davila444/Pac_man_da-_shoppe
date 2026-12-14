import pygame

from jogo import config
from jogo.personagem import Personagem


class PacMan(Personagem):
    def __init__(self, labirinto, celula):
        super().__init__(labirinto, celula, config.VELOCIDADE_PACMAN)
        self.proxima_direcao = None

    def pedir_direcao(self, direcao):
        """Guarda a tecla apertada até ser possível virar."""
        self.proxima_direcao = direcao
        if self.direcao == (-direcao[0], -direcao[1]):
            self.inverter()  # voltar é permitido a qualquer momento

    def escolher_direcao(self):
        if self.proxima_direcao and self.labirinto.aberta(self.celula, self.proxima_direcao):
            self.direcao = self.proxima_direcao

    def desenhar(self, tela):
        pygame.draw.circle(tela, config.AMARELO, self.rect.center, self.rect.width // 2)
