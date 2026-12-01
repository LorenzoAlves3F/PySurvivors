from __future__ import annotations
import math
from typing import TYPE_CHECKING
import pygame
from src import config
from src.ui.fontes import Texto
if TYPE_CHECKING:
    from src.partida import Partida
ALTURA_LINHA_EQUIPAMENTO = 22

def formatar_tempo(segundos: float) -> str:
    minutos, resto = divmod(int(segundos), 60)
    return f'{minutos:02d}:{resto:02d}'

def desenhar_barra(tela: pygame.Surface, retangulo: pygame.Rect, fracao: float, cor: config.Cor) -> None:
    fracao = min(max(fracao, 0), 1)
    pygame.draw.rect(tela, config.COR_BARRA_FUNDO, retangulo)
    preenchido = pygame.Rect(retangulo.topleft, (round(retangulo.width * fracao), retangulo.height))
    pygame.draw.rect(tela, cor, preenchido)
    pygame.draw.rect(tela, config.COR_BARRA_BORDA, retangulo, 2)

class GerenciadorUI:

    def __init__(self) -> None:
        topo = config.ALTURA_BARRA_XP + 10
        self._barra_xp = pygame.Rect(0, 0, config.LARGURA, config.ALTURA_BARRA_XP)
        self._barra_vida = pygame.Rect((config.MARGEM_HUD, topo), config.TAMANHO_BARRA_VIDA)
        self._topo = topo
        self._texto_nivel = Texto(20, config.COR_TEXTO)
        self._texto_vida = Texto(22, config.COR_TEXTO)
        self._texto_tempo = Texto(40, config.COR_TEXTO)
        self._texto_fase = Texto(23, config.COR_MOEDA)
        self._texto_dificuldade = Texto(24, config.COR_TEXTO)
        self._texto_abates = Texto(26, config.COR_TEXTO)
        self._texto_moedas = Texto(26, config.COR_MOEDA)
        self._textos_armas: list[Texto] = []
        self._textos_itens: list[Texto] = []

    def desenhar(self, tela: pygame.Surface, partida: Partida) -> None:
        self._desenhar_xp(tela, partida)
        self._desenhar_vida(tela, partida)
        self._desenhar_equipamentos(tela, partida)
        self._desenhar_contadores(tela, partida)

    def _desenhar_xp(self, tela: pygame.Surface, partida: Partida) -> None:
        jogador = partida.jogador
        desenhar_barra(tela, self._barra_xp, jogador.xp / jogador.xp_para_proximo_nivel, config.COR_XP)
        texto = self._texto_nivel.superficie(f'Nível {jogador.nivel}')
        tela.blit(texto, texto.get_rect(center=self._barra_xp.center))

    def _desenhar_vida(self, tela: pygame.Surface, partida: Partida) -> None:
        jogador = partida.jogador
        vida_maxima = jogador.atributos.vida_maxima
        desenhar_barra(tela, self._barra_vida, jogador.vida / vida_maxima, config.COR_VIDA)
        texto = self._texto_vida.superficie(f'{math.ceil(jogador.vida)} / {round(vida_maxima)}')
        tela.blit(texto, texto.get_rect(center=self._barra_vida.center))

    def _desenhar_equipamentos(self, tela: pygame.Surface, partida: Partida) -> None:
        y = self._barra_vida.bottom + 8
        y = self._desenhar_lista(tela, partida.jogador.armas, self._textos_armas, config.COR_TEXTO, y)
        self._desenhar_lista(tela, partida.jogador.itens, self._textos_itens, config.COR_TEXTO_ITEM, y + 8)

    @staticmethod
    def _desenhar_lista(tela: pygame.Surface, equipamentos: tuple, textos: list[Texto], cor: config.Cor, y: int) -> int:
        for indice, equipamento in enumerate(equipamentos):
            if indice == len(textos):
                textos.append(Texto(22, cor))
            texto = textos[indice].superficie(f'{equipamento.NOME}  Nv {equipamento.nivel}')
            tela.blit(texto, (config.MARGEM_HUD, y))
            y += ALTURA_LINHA_EQUIPAMENTO
        return y

    def _desenhar_contadores(self, tela: pygame.Surface, partida: Partida) -> None:
        tempo = self._texto_tempo.superficie(formatar_tempo(partida.tempo))
        tela.blit(tempo, tempo.get_rect(midtop=(config.LARGURA // 2, self._topo)))
        dificuldade = self._texto_dificuldade.superficie(f'Dificuldade: {partida.dificuldade.nome}')
        tela.blit(dificuldade, dificuldade.get_rect(midtop=(config.LARGURA // 2, self._topo + 38)))
        fase = self._texto_fase.superficie(partida.fases.atual.NOME)
        tela.blit(fase, fase.get_rect(midtop=(config.LARGURA // 2, self._topo + 64)))
        direita = config.LARGURA - config.MARGEM_HUD
        abates = self._texto_abates.superficie(f'Abates: {partida.abates}')
        posicao_abates = tela.blit(abates, abates.get_rect(topright=(direita, self._topo)))
        moedas = self._texto_moedas.superficie(f'Moedas: {partida.moedas}')
        tela.blit(moedas, moedas.get_rect(topright=(direita, posicao_abates.bottom + 4)))
