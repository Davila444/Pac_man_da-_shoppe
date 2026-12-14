import pygame

from jogo import config, telas
from jogo.fantasma import Fantasma
from jogo.labirinto import Labirinto
from jogo.niveis import NIVEIS
from jogo.pacman import PacMan
from jogo.recursos import Recursos


class Partida:
    """Guarda o estado do jogo e executa o laço principal."""

    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.display.set_caption("Pac-Man")
        self.tela = pygame.display.set_mode((config.LARGURA_MAXIMA, config.ALTURA_MAXIMA))
        self.recursos = Recursos()
        self.reiniciar()

    def reiniciar(self):
        self.pontos = 0
        self.indice_nivel = 0
        self.carregar_nivel()

    def carregar_nivel(self):
        nivel = NIVEIS[self.indice_nivel]
        self.labirinto = Labirinto(nivel["mapa"])
        self.tela = pygame.display.set_mode((self.labirinto.largura, self.labirinto.altura))

        celula = self.labirinto.tamanho_celula
        self.pacman = PacMan(celula, celula)

        posicoes = self.labirinto.sortear_posicoes(
            len(config.CORES_FANTASMAS), self.pacman.rect.center
        )
        self.fantasmas = [
            Fantasma(posicao, cor, nivel["velocidade_fantasma"])
            for posicao, cor in zip(posicoes, config.CORES_FANTASMAS)
        ]
        self.fim_da_fuga = 0

    def executar(self):
        telas.tela_inicio(self.tela, self.recursos)
        relogio = pygame.time.Clock()
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    telas.sair()
            self.atualizar()
            relogio.tick(config.FPS)

    def atualizar(self):
        """Processa um quadro do jogo."""
        self.pacman.mover(pygame.key.get_pressed(), self.labirinto)
        self.comer()

        if not self.labirinto.comidas:
            self.concluir_nivel()
            return

        if self.atualizar_fantasmas():
            self.recursos.som_morte.play()
            self.encerrar("Game Over!")
            return

        self.desenhar()

    def comer(self):
        for comida in self.labirinto.comidas[:]:
            if self.pacman.rect.colliderect(comida):
                self.labirinto.comidas.remove(comida)
                self.pontos += config.PONTOS_COMIDA
                self.recursos.som_comida.play()

        for fruta in self.labirinto.frutas[:]:
            if self.pacman.rect.colliderect(fruta):
                self.labirinto.frutas.remove(fruta)
                self.pontos += config.PONTOS_FRUTA
                self.recursos.som_fruta.play()
                self.fim_da_fuga = pygame.time.get_ticks() + config.DURACAO_FUGA
                for fantasma in self.fantasmas:
                    fantasma.fugindo = True

        if pygame.time.get_ticks() > self.fim_da_fuga:
            for fantasma in self.fantasmas:
                fantasma.fugindo = False

    def atualizar_fantasmas(self):
        """Move os fantasmas. Retorna True se o Pac-Man foi pego."""
        for fantasma in self.fantasmas:
            if fantasma.invisivel:
                if pygame.time.get_ticks() > fantasma.hora_de_renascer:
                    centro = self.labirinto.sortear_posicoes(1, self.pacman.rect.center)[0]
                    fantasma.renascer(centro)
                continue  # fantasma comido não se move nem colide

            fantasma.decidir_direcao(self.pacman.rect, self.labirinto)
            fantasma.mover(self.labirinto, self.fantasmas)

            if fantasma.rect.colliderect(self.pacman.rect):
                if not fantasma.fugindo:
                    return True
                fantasma.ser_comido()
                self.pontos += config.PONTOS_FANTASMA
                self.recursos.som_fantasma.play()
        return False

    def concluir_nivel(self):
        self.recursos.som_vitoria.play()
        if self.indice_nivel + 1 < len(NIVEIS):
            self.indice_nivel += 1
            self.carregar_nivel()
        else:
            self.encerrar("Você Venceu!")

    def encerrar(self, mensagem):
        telas.tela_mensagem(self.tela, self.recursos, mensagem)
        self.reiniciar()

    def desenhar(self):
        self.tela.fill(config.PRETO)
        self.labirinto.desenhar(self.tela)
        self.pacman.desenhar(self.tela)
        for fantasma in self.fantasmas:
            fantasma.desenhar(self.tela)
        texto = self.recursos.fonte.render(f"Score: {self.pontos}", True, config.BRANCO)
        self.tela.blit(texto, (10, 10))
        pygame.display.update()
