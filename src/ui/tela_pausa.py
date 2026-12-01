import pygame
from src import config
from src.ui.fontes import fonte

class TelaPausa:

    def __init__(self) -> None:
        self._veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        self._veu.fill(config.COR_ESCURECER)
        self._titulo = fonte(100).render('Pausado', True, config.COR_TEXTO)
        self._instrucao = fonte(34).render('ESC: continuar  |  M: abandonar sem salvar  |  F2: áudio', True, config.COR_TEXTO)

    def desenhar(self, tela: pygame.Surface) -> None:
        tela.blit(self._veu, (0, 0))
        x, y = config.CENTRO
        tela.blit(self._titulo, self._titulo.get_rect(center=(x, y - 40)))
        tela.blit(self._instrucao, self._instrucao.get_rect(center=(x, y + 50)))
