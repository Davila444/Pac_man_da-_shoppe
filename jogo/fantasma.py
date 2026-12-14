import math
import random

import pygame

from jogo import config
from jogo.labirinto import DIRECOES
from jogo.personagem import Personagem


class Fantasma(Personagem):
    """Base dos fantasmas. Cada subclasse muda só o ponto que persegue (mirar)."""

    def __init__(self, labirinto, celula, cor, velocidade, pacman):
        super().__init__(labirinto, celula, velocidade)
        self.cor = cor
        self.pacman = pacman
        self.fugindo = False
        self.invisivel = False
        self.hora_de_renascer = 0

    def escolher_direcao(self):
        possiveis = [d for d in DIRECOES if self.labirinto.aberta(self.celula, d)]

        # Não dá meia-volta, a não ser em beco sem saída
        if self.direcao is not None:
            volta = (-self.direcao[0], -self.direcao[1])
            if len(possiveis) > 1 and volta in possiveis:
                possiveis.remove(volta)

        if not possiveis:
            self.direcao = None
        elif random.random() < config.CHANCE_ALEATORIA:
            self.direcao = random.choice(possiveis)
        else:
            # Fugindo: se afasta do Pac-Man. Senão: vai até o seu ponto de mira.
            escolher = max if self.fugindo else min
            ponto = self.pacman.rect.center if self.fugindo else self.mirar()
            self.direcao = escolher(possiveis, key=lambda d: self._distancia(d, ponto))

    def _distancia(self, direcao, ponto):
        centro = self.labirinto.centro(self.labirinto.vizinha(self.celula, direcao))
        return pygame.math.Vector2(centro).distance_to(ponto)

    def mirar(self):
        """Ponto em pixels que o fantasma quer alcançar."""
        return self.pacman.rect.center

    def _a_frente_do_pacman(self, celulas):
        dx, dy = self.pacman.direcao or (0, 0)
        passo = celulas * self.labirinto.tamanho_celula
        x, y = self.pacman.rect.center
        return (x + dx * passo, y + dy * passo)

    def assustar(self):
        if not self.fugindo and not self.invisivel:
            self.inverter()
            self.fugindo = True

    def ser_comido(self):
        self.invisivel = True
        self.hora_de_renascer = pygame.time.get_ticks() + config.TEMPO_RENASCIMENTO

    def renascer(self, celula):
        self.posicionar(celula)
        self.invisivel = False
        self.fugindo = False

    def desenhar(self, tela, tempo_de_fuga):
        if self.invisivel:
            return
        cor = self.cor
        if self.fugindo:
            piscando = (
                tempo_de_fuga < config.AVISO_FIM_DA_FUGA
                and tempo_de_fuga // config.INTERVALO_PISCA % 2 == 0
            )
            cor = config.BRANCO if piscando else config.AZUL_ASSUSTADO
        self._desenhar_corpo(tela, cor)
        self._desenhar_olhos(tela)

    def _desenhar_corpo(self, tela, cor):
        r = self.rect
        raio = r.width / 2
        # Cabeça: meio círculo de 180 a 360 graus
        pontos = [
            (r.centerx + raio * math.cos(math.radians(a)), r.top + raio + raio * math.sin(math.radians(a)))
            for a in range(180, 361, 15)
        ]
        # Barra ondulada, da direita para a esquerda
        pontos.append((r.right, r.bottom))
        for i in range(1, 7):
            pontos.append((r.right - i * r.width / 6, r.bottom - (5 if i % 2 else 0)))
        pygame.draw.polygon(tela, cor, pontos)

    def _desenhar_olhos(self, tela):
        r = self.rect
        largura = r.width
        dx, dy = self.direcao or (0, 0)
        for lado in (-1, 1):
            x = r.centerx + lado * largura * 0.2
            y = r.top + largura * 0.4
            if self.fugindo:  # olhos pequenos de susto
                pygame.draw.circle(tela, config.ROSA, (x, y), largura * 0.08)
                continue
            pygame.draw.circle(tela, config.BRANCO, (x, y), largura * 0.17)
            pupila = (x + dx * largura * 0.08, y + dy * largura * 0.08)
            pygame.draw.circle(tela, config.AZUL_PUPILA, pupila, largura * 0.09)


class Perseguidor(Fantasma):
    """Vai direto atrás do Pac-Man (usa o mirar da classe base)."""


class Emboscador(Fantasma):
    """Mira algumas casas à frente, para cortar o caminho."""

    def mirar(self):
        return self._a_frente_do_pacman(3)


class Cercador(Fantasma):
    """Ataca pelo lado oposto ao do Perseguidor, fazendo uma pinça."""

    def __init__(self, *args, parceiro):
        super().__init__(*args)
        self.parceiro = parceiro

    def mirar(self):
        frente = pygame.math.Vector2(self._a_frente_do_pacman(2))
        return frente * 2 - pygame.math.Vector2(self.parceiro.rect.center)


class Timido(Fantasma):
    """Persegue de longe, mas quando chega perto recua para o seu canto."""

    def mirar(self):
        distancia = pygame.math.Vector2(self.rect.center).distance_to(self.pacman.rect.center)
        if distancia > 4 * self.labirinto.tamanho_celula:
            return self.pacman.rect.center
        return self.labirinto.centro((1, len(self.labirinto.mapa) - 2))


def criar_fantasmas(labirinto, celulas, velocidade, pacman):
    dados = [
        (labirinto, celula, cor, velocidade, pacman)
        for celula, cor in zip(celulas, config.CORES_FANTASMAS)
    ]
    vermelho = Perseguidor(*dados[0])
    return [
        vermelho,
        Emboscador(*dados[1]),
        Cercador(*dados[2], parceiro=vermelho),
        Timido(*dados[3]),
    ]
