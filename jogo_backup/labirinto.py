import random

import pygame

from jogo import config


class Labirinto:
    """Paredes, comidas e frutas de um nível."""

    def __init__(self, mapa):
        self.tamanho_celula = min(
            config.LARGURA_MAXIMA // len(mapa[0]),
            config.ALTURA_MAXIMA // len(mapa),
        )
        self.largura = len(mapa[0]) * self.tamanho_celula
        self.altura = len(mapa) * self.tamanho_celula

        self.paredes = []
        self.comidas = []
        self.frutas = []
        self.celulas_livres = []

        for linha, conteudo in enumerate(mapa):
            for coluna, celula in enumerate(conteudo):
                area = pygame.Rect(
                    coluna * self.tamanho_celula,
                    linha * self.tamanho_celula,
                    self.tamanho_celula,
                    self.tamanho_celula,
                )
                if celula == "1":
                    self.paredes.append(area)
                    continue

                self.celulas_livres.append(area)
                self.comidas.append(self._centralizado(area, config.TAMANHO_COMIDA))
                if random.random() < config.CHANCE_FRUTA:
                    self.frutas.append(self._centralizado(area, config.TAMANHO_FRUTA))

    @staticmethod
    def _centralizado(area, tamanho):
        retangulo = pygame.Rect(0, 0, tamanho, tamanho)
        retangulo.center = area.center
        return retangulo

    def livre(self, retangulo):
        return retangulo.collidelist(self.paredes) == -1

    def sortear_posicoes(self, quantidade, longe_de):
        """Sorteia centros de células livres, diferentes entre si e longe de um ponto."""
        candidatas = [
            celula.center
            for celula in self.celulas_livres
            if pygame.math.Vector2(celula.center).distance_to(longe_de)
            >= config.DISTANCIA_MINIMA_SPAWN
        ]
        return random.sample(candidatas, quantidade)

    def desenhar(self, tela):
        for parede in self.paredes:
            pygame.draw.rect(tela, config.AZUL, parede)
        for comida in self.comidas:
            pygame.draw.ellipse(tela, config.AMARELO, comida)
        for fruta in self.frutas:
            pygame.draw.circle(tela, config.VERMELHO, fruta.center, config.TAMANHO_FRUTA // 2)
