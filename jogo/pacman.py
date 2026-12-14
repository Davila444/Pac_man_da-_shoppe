import math

import pygame

from jogo import config
from jogo.labirinto import DIREITA
from jogo.personagem import Personagem


class PacMan(Personagem):
    def __init__(self, labirinto, celula):
        super().__init__(labirinto, celula, config.VELOCIDADE_PACMAN)
        self.proxima_direcao = None
        self.quadro = 2  # começa com a boca entreaberta

    def pedir_direcao(self, direcao):
        """Guarda a tecla apertada até ser possível virar."""
        self.proxima_direcao = direcao
        if self.direcao == (-direcao[0], -direcao[1]):
            self.inverter()  # voltar é permitido a qualquer momento

    def escolher_direcao(self):
        if self.proxima_direcao and self.labirinto.aberta(self.celula, self.proxima_direcao):
            self.direcao = self.proxima_direcao

    def mover(self):
        antes = self.rect.center
        super().mover()
        if self.rect.center != antes:  # a boca só mexe quando ele anda
            self.quadro += 1

    def desenhar(self, tela):
        abertura = abs(self.quadro % 8 - 4) / 4 * 0.8  # em radianos
        dx, dy = self.direcao or DIREITA
        rumo = math.atan2(dy, dx)

        x, y = self.rect.center
        raio = self.rect.width / 2
        pontos = [(x, y)] if abertura else []
        passos = 24
        for i in range(passos + 1):
            angulo = rumo + abertura + i * (2 * math.pi - 2 * abertura) / passos
            pontos.append((x + raio * math.cos(angulo), y + raio * math.sin(angulo)))
        pygame.draw.polygon(tela, config.AMARELO, pontos)
