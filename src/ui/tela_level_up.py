from __future__ import annotations
from typing import TYPE_CHECKING
import pygame
from src import config
from src.ui.fontes import Texto, fonte, quebrar_linhas
if TYPE_CHECKING:
    from src.partida import Partida
    from src.sistemas.upgrades import Upgrade
TOPO_CARTAS = 210
MARGEM_CARTA = 16
TAMANHO_TITULO = 34
TAMANHO_DESCRICAO = 26

class TelaLevelUp:

    def __init__(self) -> None:
        self._veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        self._veu.fill(config.COR_ESCURECER)
        self._titulo = fonte(72).render('Subiu de nível!', True, config.COR_XP)
        self._instrucao = fonte(30).render('Escolha uma melhoria: tecla 1, 2, 3 ou clique na carta', True, config.COR_TEXTO)
        self._rodape = Texto(28, config.COR_TEXTO)
        self._opcoes: list[Upgrade] = []
        self._cartas: list[tuple[pygame.Rect, pygame.Surface, pygame.Surface]] = []

    @property
    def opcoes(self) -> tuple[Upgrade, ...]:
        return tuple(self._opcoes)

    def mostrar(self, opcoes: list[Upgrade]) -> None:
        self._opcoes = list(opcoes)
        largura, altura = config.TAMANHO_CARTA
        quantidade = len(opcoes)
        largura_total = quantidade * largura + (quantidade - 1) * config.ESPACO_ENTRE_CARTAS
        x_inicial = (config.LARGURA - largura_total) // 2
        self._cartas = []
        for indice, opcao in enumerate(opcoes):
            retangulo = pygame.Rect(x_inicial + indice * (largura + config.ESPACO_ENTRE_CARTAS), TOPO_CARTAS, largura, altura)
            self._cartas.append((retangulo, self._desenhar_carta(indice, opcao, config.COR_CARTA), self._desenhar_carta(indice, opcao, config.COR_CARTA_DESTAQUE)))

    def opcao_em(self, posicao: tuple[int, int]) -> int | None:
        for indice, (retangulo, _, _) in enumerate(self._cartas):
            if retangulo.collidepoint(posicao):
                return indice
        return None

    def desenhar(self, tela: pygame.Surface, partida: Partida) -> None:
        tela.blit(self._veu, (0, 0))
        tela.blit(self._titulo, self._titulo.get_rect(midtop=(config.LARGURA // 2, 70)))
        tela.blit(self._instrucao, self._instrucao.get_rect(midtop=(config.LARGURA // 2, 150)))
        embaixo_do_mouse = self.opcao_em(pygame.mouse.get_pos())
        for indice, (retangulo, normal, destaque) in enumerate(self._cartas):
            tela.blit(destaque if indice == embaixo_do_mouse else normal, retangulo)
        tela.blit(*self._texto_rodape(partida))

    def _texto_rodape(self, partida: Partida) -> tuple[pygame.Surface, pygame.Rect]:
        partes = [f'R: sortear de novo ({partida.rerrolagens} restantes)']
        depois = partida.level_ups_pendentes - 1
        if depois > 0:
            partes.append(f"mais {depois} {('escolha' if depois == 1 else 'escolhas')} depois desta")
        texto = self._rodape.superficie('   |   '.join(partes))
        return (texto, texto.get_rect(midtop=(config.LARGURA // 2, TOPO_CARTAS + config.TAMANHO_CARTA[1] + 40)))

    @staticmethod
    def _desenhar_carta(indice: int, opcao: Upgrade, cor_fundo: config.Cor) -> pygame.Surface:
        largura, altura = config.TAMANHO_CARTA
        cor_raridade = opcao.raridade.cor
        carta = pygame.Surface((largura, altura), pygame.SRCALPHA)
        pygame.draw.rect(carta, cor_fundo, carta.get_rect(), border_radius=12)
        faixa = pygame.Rect(0, 0, largura, 38)
        pygame.draw.rect(carta, cor_raridade, faixa, border_top_left_radius=12, border_top_right_radius=12)
        escuro = (25, 25, 35)
        tecla = fonte(28).render(f'[{indice + 1}]', True, escuro)
        carta.blit(tecla, tecla.get_rect(midleft=(MARGEM_CARTA, faixa.centery)))
        raridade = fonte(28).render(opcao.raridade.nome, True, escuro)
        carta.blit(raridade, raridade.get_rect(midright=(largura - MARGEM_CARTA, faixa.centery)))
        pygame.draw.rect(carta, cor_raridade, carta.get_rect(), 3, border_radius=12)
        y = faixa.bottom + 24
        largura_util = largura - 2 * MARGEM_CARTA
        for linha in quebrar_linhas(opcao.titulo, TAMANHO_TITULO, largura_util):
            superficie = fonte(TAMANHO_TITULO).render(linha, True, config.COR_TEXTO)
            carta.blit(superficie, superficie.get_rect(midtop=(largura // 2, y)))
            y += TAMANHO_TITULO
        y += 16
        for linha in quebrar_linhas(opcao.descricao, TAMANHO_DESCRICAO, largura_util):
            superficie = fonte(TAMANHO_DESCRICAO).render(linha, True, (200, 200, 215))
            carta.blit(superficie, superficie.get_rect(midtop=(largura // 2, y)))
            y += TAMANHO_DESCRICAO
        return carta
