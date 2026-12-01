from functools import lru_cache
import logging
from pathlib import Path
import pygame
from src import config
ARQUIVO_CHAO = Path(__file__).resolve().parents[2] / 'assets' / 'imagens' / 'chao.png'
ARQUIVO_MAGO = Path(__file__).resolve().parents[2] / 'sprites' / 'MS-DOS - Hexen_ Beyond Heretic - Playable Characters - Mage.png'
COR_FUNDO_MAGO = (0, 255, 255)
DIRECOES_MAGO = {'baixo': (0, 0), 'cima': (0, 4), 'baixo_esquerda': (1, 0), 'cima_direita': (1, 4), 'esquerda': (2, 0), 'direita': (2, 4), 'cima_esquerda': (3, 0), 'baixo_direita': (3, 4)}
RECORTE_MAGO = (8, 7, 60, 65)
TAMANHO_QUADRO_MAGO = (44, 48)
ARQUIVO_CACADOR = Path(__file__).resolve().parents[2] / 'sprites' / 'Custom _ Edited - Metroid Customs - Other Hunters - GF Trooper (Super Metroid-Style).png'
TAMANHO_QUADRO_CACADOR = (40, 48)
ARQUIVO_GUARDIAO = Path(__file__).resolve().parents[2] / 'sprites' / 'PC _ Computer - Undertale - Non-Playable Characters - Royal Guards 01 & 02.png'
COR_FUNDO_GUARDIAO = (195, 134, 255)
GUARDAS = {'RG01': (23, 76, 129, 48), 'RG02': (200, 253, 308, 50)}
GUARDA_DO_GUARDIAO = 'RG01'
COLUNAS_GUARDIAO = (5, 44, 83, 122)
LARGURA_CELULA_GUARDIAO = 34
TAMANHO_QUADRO_GUARDIAO = (34, 48)

@lru_cache(maxsize=1)
def carregar_chao() -> pygame.Surface | None:
    try:
        imagem = pygame.image.load(str(ARQUIVO_CHAO)).convert_alpha()
        tamanho = (config.TAMANHO_TILE, config.TAMANHO_TILE)
        if imagem.get_size() != tamanho:
            imagem = pygame.transform.scale(imagem, tamanho)
        return imagem
    except (OSError, pygame.error, ValueError) as erro:
        logging.warning('Não foi possível carregar o chão (%s): %s', ARQUIVO_CHAO, erro)
        return None

@lru_cache(maxsize=1)
def carregar_animacoes_mago() -> dict[str, tuple[pygame.Surface, ...]]:
    try:
        folha = pygame.image.load(str(ARQUIVO_MAGO)).convert_alpha()
        animacoes = {}
        for direcao, (linha, coluna_inicial) in DIRECOES_MAGO.items():
            quadros = []
            for passo in range(4):
                celula = (1 + (coluna_inicial + passo) * 78, 33 + linha * 73, 77, 72)
                quadro = folha.subsurface(celula).copy()
                quadro.set_colorkey(COR_FUNDO_MAGO)
                quadro = quadro.convert_alpha().subsurface(RECORTE_MAGO)
                quadros.append(pygame.transform.scale(quadro, TAMANHO_QUADRO_MAGO))
            animacoes[direcao] = tuple(quadros)
        return animacoes
    except (OSError, pygame.error, ValueError) as erro:
        logging.warning('Não foi possível carregar os sprites do mago (%s): %s', ARQUIVO_MAGO, erro)
        return {}

@lru_cache(maxsize=1)
def carregar_animacoes_cacador() -> dict[str, tuple[pygame.Surface, ...]]:
    try:
        folha = pygame.image.load(str(ARQUIVO_CACADOR)).convert_alpha()
        sequencias = {}
        for lado, y in (('direita', 189), ('esquerda', 312)):
            quadros = []
            for passo in range(10):
                quadro = folha.subsurface((8 + passo * 39, y, 37, 45)).copy()
                quadro.set_colorkey((0, 0, 0))
                quadro = quadro.convert_alpha()
                if lado == 'esquerda':
                    quadro = pygame.transform.flip(quadro, True, False)
                quadros.append(pygame.transform.scale(quadro, TAMANHO_QUADRO_CACADOR))
            sequencias[lado] = tuple(quadros)
        direita, esquerda = (sequencias['direita'], sequencias['esquerda'])
        return {'direita': direita, 'baixo_direita': direita, 'cima_direita': direita, 'esquerda': esquerda, 'baixo_esquerda': esquerda, 'cima_esquerda': esquerda, 'baixo': direita, 'cima': direita}
    except (OSError, pygame.error, ValueError) as erro:
        logging.warning('Não foi possível carregar os sprites do caçador (%s): %s', ARQUIVO_CACADOR, erro)
        return {}

@lru_cache(maxsize=1)
def carregar_animacoes_guardiao() -> dict[str, tuple[pygame.Surface, ...]]:
    try:
        folha = pygame.image.load(str(ARQUIVO_GUARDIAO)).convert_alpha()
        y_frente, y_esquerda, y_direita, altura = GUARDAS[GUARDA_DO_GUARDIAO]

        def recortar(x: int, y: int) -> pygame.Surface:
            quadro = folha.subsurface((x, y, LARGURA_CELULA_GUARDIAO, altura)).copy()
            quadro.set_colorkey(COR_FUNDO_GUARDIAO)
            return pygame.transform.scale(quadro.convert_alpha(), TAMANHO_QUADRO_GUARDIAO)
        esquerda = tuple((recortar(x, y_esquerda) for x in COLUNAS_GUARDIAO))
        direita = tuple((recortar(x, y_direita) for x in COLUNAS_GUARDIAO))
        frente = (recortar(COLUNAS_GUARDIAO[0], y_frente),)
        return {'direita': direita, 'baixo_direita': direita, 'cima_direita': direita, 'esquerda': esquerda, 'baixo_esquerda': esquerda, 'cima_esquerda': esquerda, 'baixo': frente, 'cima': direita}
    except (OSError, pygame.error, ValueError) as erro:
        logging.warning('Não foi possível carregar os sprites do guardião (%s): %s', ARQUIVO_GUARDIAO, erro)
        return {}
