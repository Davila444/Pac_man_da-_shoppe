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
        self.ganhou_vida_extra = False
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
        celulas = self.labirinto.celulas_do_centro(len(config.CORES_FANTASMAS))
        velocidade = NIVEIS[self.indice_nivel]["velocidade_fantasma"]
        self.fantasmas = criar_fantasmas(self.labirinto, celulas, velocidade, self.pacman)
        self.tempo = 0  # relógio do jogo em ms: só anda enquanto se joga
        self.fim_da_fuga = 0
        self.dispersando = True
        self.aguardando_inicio = True
        self.fantasmas_seguidos = 0
        self.avisos_de_pontos = []  # (texto, posição, até quando aparece)

    def preparar(self):
        """Mostra todos nas posições iniciais antes de começar a valer."""
        self.desenhar()
        # Mensagem abaixo do meio, para não cobrir os fantasmas nem o Pac-Man
        telas.aviso(self.tela, self.recursos, "Prepare-se!", altura=0.68)
        pygame.time.wait(config.ESPERA_PREPARE)
        pygame.event.clear(pygame.KEYDOWN)
        self.aguardando_inicio = False

    def executar(self):
        telas.tela_inicio(self.tela, self.recursos)
        relogio = pygame.time.Clock()
        while True:
            if self.aguardando_inicio:
                self.preparar()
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
        telas.pausar(self.tela, self.recursos)

    def atualizar(self):
        """Processa um quadro do jogo."""
        self.tempo += 1000 // config.FPS
        self.atualizar_modo()
        self.pacman.mover()
        self.comer()

        if not self.labirinto.comidas and not self.labirinto.pilulas:
            self.concluir_nivel()
            return

        if self.atualizar_fantasmas():
            self.perder_vida()
            return

        self.desenhar()

    def atualizar_modo(self):
        ciclo = config.DURACAO_DISPERSAO + config.DURACAO_CACA
        dispersando = self.tempo % ciclo < config.DURACAO_DISPERSAO
        if dispersando != self.dispersando:
            self.dispersando = dispersando
            for fantasma in self.fantasmas:
                fantasma.trocar_modo(dispersando)

    def comer(self):
        for comida in self.labirinto.comidas[:]:
            if self.pacman.rect.colliderect(comida):
                self.labirinto.comidas.remove(comida)
                self.somar_pontos(config.PONTOS_COMIDA)
                self.recursos.som_comida.play()

        for pilula in self.labirinto.pilulas[:]:
            if self.pacman.rect.colliderect(pilula):
                self.labirinto.pilulas.remove(pilula)
                self.somar_pontos(config.PONTOS_PILULA)
                self.recursos.som_fruta.play()
                duracao = NIVEIS[self.indice_nivel]["duracao_fuga"]
                self.fim_da_fuga = self.tempo + duracao
                self.fantasmas_seguidos = 0
                for fantasma in self.fantasmas:
                    fantasma.assustar()

        if self.tempo > self.fim_da_fuga:
            for fantasma in self.fantasmas:
                fantasma.fugindo = False

    def atualizar_fantasmas(self):
        """Move os fantasmas. Retorna True se o Pac-Man foi pego."""
        for fantasma in self.fantasmas:
            if self.tempo >= fantasma.hora_de_sair:
                fantasma.mover()

            encostou = fantasma.rect.colliderect(self.pacman.rect)

            if fantasma.voltando:  # olhos não machucam
                if fantasma.chegou_em_casa() and not encostou:
                    fantasma.renascer(self.tempo)
                continue

            if encostou:
                if not fantasma.fugindo:
                    return True
                fantasma.ser_comido()
                self.marcar_fantasma(fantasma.rect.center)
                self.recursos.som_fantasma.play()
        return False

    def somar_pontos(self, pontos):
        self.pontos += pontos
        if not self.ganhou_vida_extra and self.pontos >= config.PONTOS_VIDA_EXTRA:
            self.ganhou_vida_extra = True
            self.vidas += 1
            ate = self.tempo + config.DURACAO_AVISO_PONTOS
            self.avisos_de_pontos.append(("+1 vida", self.pacman.rect.center, ate))

    def marcar_fantasma(self, posicao):
        pontos = config.PONTOS_FANTASMA * 2 ** min(self.fantasmas_seguidos, 3)
        self.fantasmas_seguidos += 1
        self.somar_pontos(pontos)
        ate = self.tempo + config.DURACAO_AVISO_PONTOS
        self.avisos_de_pontos.append((str(pontos), posicao, ate))

    def perder_vida(self):
        self.vidas -= 1
        self.recursos.som_morte.play()
        if self.vidas == 0:
            self.encerrar("Game Over!")
            return

        # A comida já comida continua comida: só os personagens voltam ao início
        self.desenhar()  # mostra por um instante onde o Pac-Man foi pego
        pygame.time.wait(config.ESPERA_APOS_MORTE)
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
        tempo_de_fuga = self.fim_da_fuga - self.tempo
        for fantasma in self.fantasmas:
            fantasma.desenhar(self.campo, tempo_de_fuga)
        for texto, posicao, ate in self.avisos_de_pontos:
            if self.tempo < ate:
                imagem = self.recursos.fonte.render(texto, True, config.CIANO)
                self.campo.blit(imagem, imagem.get_rect(center=posicao))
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
