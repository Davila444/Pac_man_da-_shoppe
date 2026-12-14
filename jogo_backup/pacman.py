import pygame

from jogo import config


class PacMan:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, config.TAMANHO_PERSONAGEM, config.TAMANHO_PERSONAGEM)

    def mover(self, teclas, labirinto):
        dx = (teclas[pygame.K_RIGHT] - teclas[pygame.K_LEFT]) * config.VELOCIDADE_PACMAN
        dy = (teclas[pygame.K_DOWN] - teclas[pygame.K_UP]) * config.VELOCIDADE_PACMAN
        destino = self.rect.move(dx, dy)
        if labirinto.livre(destino):
            self.rect = destino

    def desenhar(self, tela):
        pygame.draw.circle(tela, config.AMARELO, self.rect.center, self.rect.width // 2)
