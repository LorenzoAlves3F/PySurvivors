from functools import lru_cache
from pathlib import Path
import logging
import pygame
PASTA = Path(__file__).resolve().parents[2] / 'assets' / 'imagens'

@lru_cache(maxsize=64)
def carregar(nome, largura, altura):
    try:
        imagem = pygame.image.load(str(PASTA / (nome + '.png'))).convert_alpha()
        if imagem.get_height() != altura or imagem.get_width() % largura:
            raise ValueError(f'Esperado tira de quadros {largura}x{altura}')
        return tuple((imagem.subsurface((x, 0, largura, altura)).copy() for x in range(0, imagem.get_width(), largura)))
    except (OSError, ValueError, pygame.error) as erro:
        logging.warning('Asset %s indisponível: %s', nome, erro)
        return ()
