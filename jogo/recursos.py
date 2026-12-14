import pygame

from jogo import config


class Recursos:
    """Carrega sons, imagens e fontes uma única vez."""

    def __init__(self):
        self.som_comida = self._som("eat_dot_0.wav")
        self.som_fruta = self._som("eat_fruit.wav")
        self.som_morte = self._som("death_0.wav")
        self.som_vitoria = self._som("fright.wav")
        self.som_fantasma = self._som("eat_ghost.wav")
        self.musica_inicio = str(config.PASTA_AUDIOS / "intermission.wav")
        self.logo = pygame.image.load(str(config.PASTA_IMAGENS / "pacman-logo-1.png"))
        self.fonte = pygame.font.Font(None, 36)
        self.fonte_grande = pygame.font.Font(None, 72)

    @staticmethod
    def _som(nome):
        return pygame.mixer.Sound(str(config.PASTA_AUDIOS / nome))
