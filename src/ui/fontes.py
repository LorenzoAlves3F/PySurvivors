import pygame
from src.config import Cor
_fontes: dict[int, pygame.font.Font] = {}

def fonte(tamanho: int) -> pygame.font.Font:
    if tamanho not in _fontes:
        _fontes[tamanho] = pygame.font.Font(None, tamanho)
    return _fontes[tamanho]

def quebrar_linhas(texto: str, tamanho: int, largura: int) -> list[str]:
    linhas: list[str] = []
    atual = ''
    for palavra in texto.split():
        tentativa = f'{atual} {palavra}' if atual else palavra
        if atual and fonte(tamanho).size(tentativa)[0] > largura:
            linhas.append(atual)
            atual = palavra
        else:
            atual = tentativa
    if atual:
        linhas.append(atual)
    return linhas

class Texto:

    def __init__(self, tamanho: int, cor: Cor) -> None:
        self._tamanho = tamanho
        self._cor = cor
        self._conteudo: str | None = None
        self._superficie: pygame.Surface | None = None

    def superficie(self, conteudo: str) -> pygame.Surface:
        if self._superficie is None or conteudo != self._conteudo:
            self._conteudo = conteudo
            self._superficie = fonte(self._tamanho).render(conteudo, True, self._cor)
        return self._superficie
