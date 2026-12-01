import pygame
from pygame.math import Vector2
from src import config
from src.entidades.entidade import Entidade

def _superficie_aura(raio: int, cor: config.Cor) -> pygame.Surface:
    superficie = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
    pygame.draw.circle(superficie, (*cor, config.ALFA_AURA), (raio, raio), raio)
    pygame.draw.circle(superficie, (*cor, config.ALFA_AURA * 2), (raio, raio), raio, 2)
    return superficie

class Aura(Entidade):

    def __init__(self, pos: Vector2 | tuple[float, float], raio: float, cor: config.Cor) -> None:
        self._cor = cor
        raio_inteiro = max(round(raio), 1)
        super().__init__(pos, _superficie_aura(raio_inteiro, cor), raio_inteiro, config.CAMADA_AURA)

    def acompanhar(self, pos: Vector2, raio: float) -> None:
        raio_inteiro = max(round(raio), 1)
        if raio_inteiro != self.radius:
            self.image = _superficie_aura(raio_inteiro, self._cor)
            self.rect = self.image.get_rect()
            self.radius = raio_inteiro
        self.posicionar(pos)
