import pygame
from pygame.math import Vector2
from src.config import Cor

def superficie_circulo(raio: int, cor: Cor, alfa: int=255) -> pygame.Surface:
    superficie = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
    pygame.draw.circle(superficie, (*cor, alfa), (raio, raio), raio)
    return superficie

class Entidade(pygame.sprite.Sprite):

    def __init__(self, pos: Vector2 | tuple[float, float], imagem: pygame.Surface, raio: float, camada: int, *grupos: pygame.sprite.AbstractGroup) -> None:
        super().__init__(*grupos)
        self._pos = Vector2(pos)
        self.image = imagem
        self.rect = imagem.get_rect()
        self.radius = raio
        self.camada = camada
        self.sincronizar_rect()

    @property
    def pos(self) -> Vector2:
        return Vector2(self._pos)

    def posicionar(self, pos: Vector2 | tuple[float, float]) -> None:
        self._pos.update(pos)
        self.sincronizar_rect()

    def sincronizar_rect(self) -> None:
        self.rect.center = (round(self._pos.x), round(self._pos.y))

    def update(self, dt: float) -> None:
        pass
