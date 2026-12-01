import pygame
from src import config
from src.sistemas.dificuldade import Dificuldade
from src.ui.fontes import Texto, fonte
TAMANHO_OPCAO = (400, 54)
TOPO_OPCOES = 245
ESPACO_OPCOES = 12

class TelaMenu:
    OPCOES = ('iniciar', 'dificuldade', 'ranking', 'loja', 'sair')

    def __init__(self) -> None:
        self._selecionada = 0
        self._titulo = fonte(100).render(config.TITULO, True, config.COR_XP)
        self._instrucao = fonte(26).render('W/S ou setas: escolher  |  Enter/Espaço ou clique: confirmar', True, config.COR_TEXTO)
        self._dica = fonte(24).render('Dificuldade: setas esquerda/direita também alternam', True, config.COR_TEXTO)
        self._retangulos = [pygame.Rect((config.LARGURA - TAMANHO_OPCAO[0]) // 2, TOPO_OPCOES + indice * (TAMANHO_OPCAO[1] + ESPACO_OPCOES), *TAMANHO_OPCAO) for indice in range(len(self.OPCOES))]
        self._textos = [Texto(36, config.COR_TEXTO) for _ in self.OPCOES]

    @property
    def acao(self) -> str:
        return self.OPCOES[self._selecionada]

    def mover(self, passo: int) -> None:
        self._selecionada = (self._selecionada + passo) % len(self.OPCOES)

    def selecionar_em(self, posicao: tuple[int, int]) -> bool:
        for indice, retangulo in enumerate(self._retangulos):
            if retangulo.collidepoint(posicao):
                self._selecionada = indice
                return True
        return False

    def desenhar(self, tela: pygame.Surface, dificuldade: Dificuldade) -> None:
        tela.blit(self._titulo, self._titulo.get_rect(center=(config.LARGURA // 2, 170)))
        nomes = ('Iniciar', f'Dificuldade: {dificuldade.nome}', 'Ranking', 'Loja', 'Sair')
        for indice, (retangulo, cache, nome) in enumerate(zip(self._retangulos, self._textos, nomes)):
            texto = cache.superficie(nome)
            selecionada = indice == self._selecionada
            cor = config.COR_CARTA_DESTAQUE if selecionada else config.COR_CARTA
            pygame.draw.rect(tela, cor, retangulo, border_radius=12)
            if selecionada:
                pygame.draw.rect(tela, config.COR_XP, retangulo, 3, border_radius=12)
            tela.blit(texto, texto.get_rect(center=retangulo.center))
        tela.blit(self._instrucao, self._instrucao.get_rect(center=(config.LARGURA // 2, 630)))
        tela.blit(self._dica, self._dica.get_rect(center=(config.LARGURA // 2, 665)))
