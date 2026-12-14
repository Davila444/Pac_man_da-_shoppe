import random

import pygame

from jogo import config

DIRECOES = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
OPOSTAS = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}


class Fantasma:
    def __init__(self, centro, cor, velocidade):
        self.rect = pygame.Rect(0, 0, config.TAMANHO_PERSONAGEM, config.TAMANHO_PERSONAGEM)
        self.rect.center = centro
        self.cor = cor
        self.velocidade = velocidade
        self.direcao = random.choice(list(DIRECOES))
        self.ultima_direcao = None
        self.fugindo = False
        self.invisivel = False
        self.hora_de_renascer = 0

    def _proxima_posicao(self, direcao):
        dx, dy = DIRECOES[direcao]
        return self.rect.move(dx * self.velocidade, dy * self.velocidade)

    def _bate_em_fantasma(self, retangulo, fantasmas):
        return any(f is not self and retangulo.colliderect(f.rect) for f in fantasmas)

    def decidir_direcao(self, alvo, labirinto):
        """Persegue o alvo (menor distância) ou foge dele (maior distância)."""
        possiveis = [d for d in DIRECOES if labirinto.livre(self._proxima_posicao(d))]
        if not possiveis:
            return

        def distancia(direcao):
            posicao = self._proxima_posicao(direcao)
            return pygame.math.Vector2(posicao.topleft).distance_to(alvo.topleft)

        escolher = max if self.fugindo else min
        self.direcao = escolher(possiveis, key=distancia)

    def mover(self, labirinto, fantasmas):
        destino = self._proxima_posicao(self.direcao)
        if not labirinto.livre(destino):
            self._trocar_direcao(labirinto, fantasmas, evitar_fantasmas=False)
        elif self._bate_em_fantasma(destino, fantasmas):
            self._trocar_direcao(labirinto, fantasmas, evitar_fantasmas=True)
        else:
            self.rect = destino

    def _trocar_direcao(self, labirinto, fantasmas, evitar_fantasmas):
        validas = []
        for direcao in DIRECOES:
            if direcao == OPOSTAS.get(self.ultima_direcao):
                continue
            destino = self._proxima_posicao(direcao)
            if not labirinto.livre(destino):
                continue
            if evitar_fantasmas and self._bate_em_fantasma(destino, fantasmas):
                continue
            validas.append(direcao)

        self.direcao = random.choice(validas or list(DIRECOES))
        self.ultima_direcao = self.direcao

    def ser_comido(self):
        self.invisivel = True
        self.hora_de_renascer = pygame.time.get_ticks() + config.TEMPO_RENASCIMENTO

    def renascer(self, centro):
        self.rect.center = centro
        self.invisivel = False
        self.fugindo = False

    def desenhar(self, tela):
        if not self.invisivel:
            pygame.draw.rect(tela, config.BRANCO if self.fugindo else self.cor, self.rect)
