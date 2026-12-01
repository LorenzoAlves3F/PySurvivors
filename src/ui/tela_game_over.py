from __future__ import annotations
from typing import TYPE_CHECKING
import pygame
from src import config
from src.ui.fontes import Texto, fonte
from src.ui.hud import formatar_tempo
if TYPE_CHECKING:
    from src.partida import Partida

class TelaGameOver:

    def __init__(self) -> None:
        self._veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        self._veu.fill(config.COR_ESCURECER)
        self._titulo = fonte(110).render('GAME OVER', True, config.COR_GAME_OVER)
        self._instrucao = fonte(34).render('R: jogar de novo  |  M: menu', True, config.COR_TEXTO)
        self._resumo = Texto(40, config.COR_TEXTO)
        self._numeros = Texto(34, config.COR_TEXTO)
        self._dificuldade = Texto(30, config.COR_TEXTO)

    def desenhar(self, tela: pygame.Surface, partida: Partida) -> None:
        centro_x, centro_y = config.CENTRO
        tela.blit(self._veu, (0, 0))
        tela.blit(self._titulo, self._titulo.get_rect(center=(centro_x, centro_y - 100)))
        jogador = partida.jogador
        resumo = self._resumo.superficie(f'{jogador.NOME}  |  sobreviveu {formatar_tempo(partida.tempo)}')
        tela.blit(resumo, resumo.get_rect(center=(centro_x, centro_y - 10)))
        numeros = self._numeros.superficie(f'nível {jogador.nivel}  |  {partida.abates} abates  |  {partida.moedas} moedas')
        tela.blit(numeros, numeros.get_rect(center=(centro_x, centro_y + 30)))
        dificuldade = self._dificuldade.superficie(f'Dificuldade: {partida.dificuldade.nome}')
        tela.blit(dificuldade, dificuldade.get_rect(center=(centro_x, centro_y + 75)))
        tela.blit(self._instrucao, self._instrucao.get_rect(center=(centro_x, centro_y + 130)))
