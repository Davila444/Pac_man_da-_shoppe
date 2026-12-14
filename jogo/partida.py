import pygame

from jogo import config, recorde, telas
from jogo.fantasma import criar_fantasmas
from jogo.labirinto import BAIXO, CIMA, DIREITA, ESQUERDA, Labirinto
from jogo.niveis import NIVEIS
from jogo.pacman import PacMan
from jogo.recursos import Recursos

TECLAS = {
    pygame.K_UP: CIMA,
    pygame.K_DOWN: BAIXO,
    pygame.K_LEFT: ESQUERDA,
    pygame.K_RIGHT: DIREITA,
}


class Partida:
    """Guarda o estado do jogo e executa o laço principal."""

    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.display.set_caption("Pac-Man")
        self.tela = pygame.display.set_mode((config.LARGURA_MAXIMA, config.ALTURA_MAXIMA))
        self.recursos = Recursos()
        self.recorde = recorde.carregar()
        self.reiniciar()

    def reiniciar(self):
        self.pontos = 0
        self.vidas = config.VIDAS
        self.indice_nivel = 0
        self.carregar_nivel()

    def carregar_nivel(self):
        nivel = NIVEIS[self.indice_nivel]
        self.labirinto = Labirinto(nivel["mapa"])
        largura, altura = self.labirinto.largura, self.labirinto.altura
        self.tela = pygame.display.set_mode((largura, altura + config.ALTURA_PLACAR))
        # O campo é a parte da janela abaixo do placar; o labirinto é desenhado nele
        self.campo = self.tela.subsurface((0, config.ALTURA_PLACAR, largura, altura))
        self.posicionar_personagens()

    def posicionar_personagens(self):
        """Usado no começo do nível e depois de perder uma vida."""
        self.pacman = PacMan(self.labirinto, self.labirinto.inicio)
        celulas = self.labirinto.sortear_celulas(
            len(config.CORES_FANTASMAS), self.pacman.rect.center
        )
        velocidade = NIVEIS[self.indice_nivel]["velocidade_fantasma"]
        self.fantasmas = criar_fantasmas(self.labirinto, celulas, velocidade, self.pacman)
        self.fim_da_fuga = 0

    def executar(self):
        telas.tela_inicio(self.tela, self.recursos)
        relogio = pygame.time.Clock()
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.salvar_recorde()
                    telas.sair()
                if evento.type != pygame.KEYDOWN:
                    continue
                if evento.key in TECLAS:
                    self.pacman.pedir_direcao(TECLAS[evento.key])
                elif evento.key == pygame.K_p:
                    self.pausar()
            self.atualizar()
            relogio.tick(config.FPS)

    def pausar(self):
        self.salvar_recorde()  # caso a janela seja fechada durante a pausa
        inicio = pygame.time.get_ticks()
        telas.pausar(self.tela, self.recursos)
        # Empurra os cronômetros, para o tempo parado não contar
        duracao = pygame.time.get_ticks() - inicio
        self.fim_da_fuga += duracao
        for fantasma in self.fantasmas:
            fantasma.hora_de_renascer += duracao

    def atualizar(self):
        """Processa um quadro do jogo."""
        self.pacman.mover()
        self.comer()

        if not self.labirinto.comidas and not self.labirinto.pilulas:
            self.concluir_nivel()
            return

        if self.atualizar_fantasmas():
            self.perder_vida()
            return

        self.desenhar()

    def comer(self):
        for comida in self.labirinto.comidas[:]:
            if self.pacman.rect.colliderect(comida):
                self.labirinto.comidas.remove(comida)
                self.pontos += config.PONTOS_COMIDA
                self.recursos.som_comida.play()

        for pilula in self.labirinto.pilulas[:]:
            if self.pacman.rect.colliderect(pilula):
                self.labirinto.pilulas.remove(pilula)
                self.pontos += config.PONTOS_PILULA
                self.recursos.som_fruta.play()
                self.fim_da_fuga = pygame.time.get_ticks() + config.DURACAO_FUGA
                for fantasma in self.fantasmas:
                    fantasma.assustar()

        if pygame.time.get_ticks() > self.fim_da_fuga:
            for fantasma in self.fantasmas:
                fantasma.fugindo = False

    def atualizar_fantasmas(self):
        """Move os fantasmas. Retorna True se o Pac-Man foi pego."""
        for fantasma in self.fantasmas:
            if fantasma.invisivel:
                if pygame.time.get_ticks() > fantasma.hora_de_renascer:
                    celula = self.labirinto.sortear_celulas(1, self.pacman.rect.center)[0]
                    fantasma.renascer(celula)
                continue  # fantasma comido não se move nem colide

            fantasma.mover()

            if fantasma.rect.colliderect(self.pacman.rect):
                if not fantasma.fugindo:
                    return True
                fantasma.ser_comido()
                self.pontos += config.PONTOS_FANTASMA
                self.recursos.som_fantasma.play()
        return False

    def perder_vida(self):
        self.vidas -= 1
        self.recursos.som_morte.play()
        if self.vidas == 0:
            self.encerrar("Game Over!")
            return

        # A comida já comida continua comida: só os personagens voltam ao início
        self.desenhar()
        telas.aviso(self.tela, self.recursos, "Prepare-se!")
        pygame.time.wait(config.ESPERA_APOS_MORTE)
        pygame.event.clear()
        self.posicionar_personagens()

    def concluir_nivel(self):
        self.recursos.som_vitoria.play()
        if self.indice_nivel + 1 < len(NIVEIS):
            self.indice_nivel += 1
            self.carregar_nivel()
        else:
            self.encerrar("Você Venceu!")

    def salvar_recorde(self):
        if self.pontos > self.recorde:
            self.recorde = self.pontos
            recorde.salvar(self.recorde)

    def encerrar(self, mensagem):
        self.salvar_recorde()
        telas.tela_mensagem(self.tela, self.recursos, mensagem)
        self.reiniciar()

    def desenhar(self):
        self.tela.fill(config.PRETO)
        self.labirinto.desenhar(self.campo)
        self.pacman.desenhar(self.campo)
        tempo_de_fuga = self.fim_da_fuga - pygame.time.get_ticks()
        for fantasma in self.fantasmas:
            fantasma.desenhar(self.campo, tempo_de_fuga)
        self.desenhar_placar()
        pygame.display.update()

    def desenhar_placar(self):
        largura = self.tela.get_width()
        meio = config.ALTURA_PLACAR // 2
        fonte = self.recursos.fonte

        pontos = fonte.render(f"Pontos: {self.pontos}", True, config.BRANCO)
        self.tela.blit(pontos, pontos.get_rect(midleft=(12, meio)))

        melhor = max(self.pontos, self.recorde)
        texto = fonte.render(f"Recorde: {melhor}", True, config.AMARELO)
        self.tela.blit(texto, texto.get_rect(center=(largura // 2, meio)))

        for i in range(self.vidas):  # uma bolinha amarela por vida
            pygame.draw.circle(self.tela, config.AMARELO, (largura - 20 - i * 28, meio), 10)
