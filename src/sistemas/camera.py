import pygame
from src import config
from src.entidades.entidade import Entidade
from src.ui.imagens import carregar_chao

class GrupoCamera(pygame.sprite.Group):

    def __init__(self, *sprites: pygame.sprite.Sprite) -> None:
        super().__init__(*sprites)
        self._tile_chao = carregar_chao()

    def usar_ruinas(self) -> None:
        tile = pygame.Surface((config.TAMANHO_TILE, config.TAMANHO_TILE))
        tile.fill((44, 42, 52))
        pygame.draw.rect(tile, (67, 63, 75), (2, 2, 60, 28), 2)
        pygame.draw.rect(tile, (67, 63, 75), (-30, 34, 60, 28), 2)
        pygame.draw.rect(tile, (67, 63, 75), (34, 34, 60, 28), 2)
        self._tile_chao = tile

    def desenhar(self, tela: pygame.Surface, alvo: Entidade, mostrar_hitboxes: bool=False) -> None:
        dx = config.CENTRO[0] - alvo.rect.centerx
        dy = config.CENTRO[1] - alvo.rect.centery
        self._desenhar_chao(tela, dx, dy)
        for sprite in sorted(self.sprites(), key=lambda s: (s.camada, s.rect.centery)):
            tela.blit(sprite.image, (sprite.rect.x + dx, sprite.rect.y + dy))
        if mostrar_hitboxes:
            self._desenhar_hitboxes(tela, dx, dy)

    def _desenhar_chao(self, tela: pygame.Surface, dx: int, dy: int) -> None:
        tamanho = config.TAMANHO_TILE
        largura, altura = tela.get_size()
        if self._tile_chao is not None:
            for y in range(dy % tamanho - tamanho, altura, tamanho):
                for x in range(dx % tamanho - tamanho, largura, tamanho):
                    tela.blit(self._tile_chao, (x, y))
            return
        for x in range(dx % tamanho, largura, tamanho):
            pygame.draw.line(tela, config.COR_GRADE, (x, 0), (x, altura))
        for y in range(dy % tamanho, altura, tamanho):
            pygame.draw.line(tela, config.COR_GRADE, (0, y), (largura, y))

    def _desenhar_hitboxes(self, tela: pygame.Surface, dx: int, dy: int) -> None:
        for sprite in self.sprites():
            centro = (sprite.rect.centerx + dx, sprite.rect.centery + dy)
            pygame.draw.circle(tela, config.COR_HITBOX, centro, sprite.radius, 1)
