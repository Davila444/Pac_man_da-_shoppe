from collections import deque

import pygame

from jogo import config

# Cada direção é um deslocamento (coluna, linha)
CIMA, BAIXO, ESQUERDA, DIREITA = (0, -1), (0, 1), (-1, 0), (1, 0)
DIRECOES = [CIMA, BAIXO, ESQUERDA, DIREITA]


class Labirinto:
    """Paredes, comidas e pílulas de um nível. Uma célula é um par (coluna, linha)."""

    def __init__(self, mapa):
        self.mapa = mapa
        self.tamanho_celula = min(
            config.LARGURA_MAXIMA // len(mapa[0]),
            config.ALTURA_MAXIMA // len(mapa),
        )
        self.largura = len(mapa[0]) * self.tamanho_celula
        self.altura = len(mapa) * self.tamanho_celula

        self.paredes = []
        self.comidas = []
        self.pilulas = []
        self.celulas_livres = []

        ultima_coluna, ultima_linha = len(mapa[0]) - 2, len(mapa) - 2
        cantos = [
            (1, 1),
            (ultima_coluna, 1),
            (1, ultima_linha),
            (ultima_coluna, ultima_linha),
        ]
        meio = (len(mapa[0]) // 2, ultima_linha)

        for linha, conteudo in enumerate(mapa):
            for coluna, valor in enumerate(conteudo):
                area = pygame.Rect(0, 0, self.tamanho_celula, self.tamanho_celula)
                area.center = self.centro((coluna, linha))
                if valor == "1":
                    self.paredes.append(area)
                    continue

                self.celulas_livres.append((coluna, linha))

        self.contornos = self._criar_contornos()

        # O Pac-Man começa na célula livre mais próxima do meio da parte de baixo
        self.inicio = self._livre_mais_proxima(meio)
        cantos = {self._livre_mais_proxima(canto) for canto in cantos}

        for celula in self.celulas_livres:
            if celula == self.inicio:
                continue
            area = pygame.Rect(0, 0, self.tamanho_celula, self.tamanho_celula)
            area.center = self.centro(celula)
            if celula in cantos:
                self.pilulas.append(self._centralizado(area, config.TAMANHO_PILULA))
            else:
                self.comidas.append(self._centralizado(area, config.TAMANHO_COMIDA))

    def _criar_contornos(self):
        """Uma linha em cada lado de parede que encosta em um corredor."""
        contornos = []
        for parede in self.paredes:
            celula = (parede.x // self.tamanho_celula, parede.y // self.tamanho_celula)
            lados = {
                CIMA: (parede.topleft, parede.topright),
                BAIXO: (parede.bottomleft, parede.bottomright),
                ESQUERDA: (parede.topleft, parede.bottomleft),
                DIREITA: (parede.topright, parede.bottomright),
            }
            contornos += [pontas for d, pontas in lados.items() if self.aberta(celula, d)]
        return contornos

    def _livre_mais_proxima(self, alvo):
        return min(
            self.celulas_livres,
            key=lambda c: abs(c[0] - alvo[0]) + abs(c[1] - alvo[1]),
        )

    @staticmethod
    def _centralizado(area, tamanho):
        retangulo = pygame.Rect(0, 0, tamanho, tamanho)
        retangulo.center = area.center
        return retangulo

    def centro(self, celula):
        """Posição em pixels do centro de uma célula."""
        metade = self.tamanho_celula // 2
        return (
            celula[0] * self.tamanho_celula + metade,
            celula[1] * self.tamanho_celula + metade,
        )

    @staticmethod
    def vizinha(celula, direcao):
        return (celula[0] + direcao[0], celula[1] + direcao[1])

    def aberta(self, celula, direcao):
        """Diz se dá para sair da célula naquela direção."""
        coluna, linha = self.vizinha(celula, direcao)
        dentro = 0 <= linha < len(self.mapa) and 0 <= coluna < len(self.mapa[0])
        return dentro and self.mapa[linha][coluna] != "1"

    def primeiro_passo(self, origem, destino):
        """Direção inicial do caminho mais curto entre duas células (busca em largura)."""
        fila = deque([(origem, None)])
        visitadas = {origem}
        while fila:
            celula, primeira = fila.popleft()
            if celula == destino:
                return primeira
            for direcao in DIRECOES:
                seguinte = self.vizinha(celula, direcao)
                if self.aberta(celula, direcao) and seguinte not in visitadas:
                    visitadas.add(seguinte)
                    fila.append((seguinte, primeira or direcao))
        return None

    def celulas_do_centro(self, quantidade):
        """Células livres mais próximas do meio do mapa, onde os fantasmas começam."""
        coluna, linha = len(self.mapa[0]) // 2, len(self.mapa) // 2 - 1
        ordenadas = sorted(
            self.celulas_livres,
            key=lambda c: abs(c[0] - coluna) + abs(c[1] - linha),
        )
        return ordenadas[:quantidade]

    def desenhar(self, tela):
        espessura = config.ESPESSURA_PAREDE
        for (x1, y1), (x2, y2) in self.contornos:
            # Um retângulo centrado na borda: as quinas se encaixam sem sobras
            faixa = (
                x1 - espessura // 2,
                y1 - espessura // 2,
                x2 - x1 + espessura,
                y2 - y1 + espessura,
            )
            pygame.draw.rect(tela, config.AZUL, faixa)
        for comida in self.comidas:
            pygame.draw.ellipse(tela, config.AMARELO, comida)
        # As pílulas piscam para se destacar
        if pygame.time.get_ticks() // config.INTERVALO_PISCA % 2 == 0:
            for pilula in self.pilulas:
                pygame.draw.circle(tela, config.AMARELO, pilula.center, config.TAMANHO_PILULA // 2)
