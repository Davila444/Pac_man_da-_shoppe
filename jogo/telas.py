import sys

import pygame

from jogo import config


def sair():
    pygame.quit()
    sys.exit()


def esperar_enter():
    relogio = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN:
                return
        relogio.tick(config.FPS)


def tela_inicio(tela, recursos):
    largura, altura = tela.get_size()
    tela.blit(pygame.transform.scale(recursos.logo, (largura, altura)), (0, 0))
    texto = recursos.fonte.render("Pressione ENTER para começar", True, config.BRANCO)
    tela.blit(texto, texto.get_rect(center=(largura // 2, altura // 2 + 110)))
    pygame.display.update()

    pygame.mixer.music.load(recursos.musica_inicio)
    pygame.mixer.music.play(-1)
    esperar_enter()
    pygame.mixer.music.stop()


def tela_mensagem(tela, recursos, mensagem):
    """Usada tanto para Game Over quanto para vitória."""
    tela.fill(config.PRETO)
    texto = recursos.fonte_grande.render(mensagem, True, config.BRANCO)
    tela.blit(texto, texto.get_rect(center=tela.get_rect().center))
    pygame.display.update()
    esperar_enter()


def aviso(tela, recursos, mensagem, altura=0.5):
    """Mensagem por cima do labirinto, sem apagar o jogo."""
    texto = recursos.fonte_grande.render(mensagem, True, config.BRANCO)
    area = texto.get_rect(center=(tela.get_width() // 2, int(tela.get_height() * altura)))
    pygame.draw.rect(tela, config.PRETO, area.inflate(30, 20))
    tela.blit(texto, area)
    pygame.display.update()


def pausar(tela, recursos):
    """Congela o jogo até o P ser apertado de novo."""
    pygame.mixer.pause()
    aviso(tela, recursos, "Pausa")
    relogio = pygame.time.Clock()
    pausado = True
    while pausado:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_p:
                pausado = False
        relogio.tick(config.FPS)
    pygame.mixer.unpause()
