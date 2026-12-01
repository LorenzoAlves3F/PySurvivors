import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import logging
logging.disable(logging.CRITICAL)
import math
import random
import tempfile
from pathlib import Path
import pygame
from src import config
from src.entidades.personagens import PERSONAGENS
from src.equipamentos.chicote import Chicote
from src.partida import Partida
from src.sistemas.dificuldade import Dificuldade

def main():
    pygame.init()
    tela = pygame.display.set_mode((config.LARGURA, config.ALTURA))
    quadros = 0
    for personagem in PERSONAGENS.values():
        for dificuldade in Dificuldade:
            random.seed(42)
            partida = Partida(personagem, {}, dificuldade)
            partida.jogador.alternar_invencivel_teste()
            partida.jogador.adicionar_arma(Chicote())
            chefes = set()
            for quadro in range(9000):
                partida.jogador.posicionar((math.sin(quadro / 90) * 400, math.cos(quadro / 130) * 300))
                partida.atualizar(1 / 30)
                if partida.chefe:
                    chefes.add(partida.chefe)
                while partida.level_ups_pendentes:
                    opcoes = partida.sortear_upgrades()
                    partida.aplicar_upgrade(opcoes[0])
                assert 0 <= partida.jogador.vida <= partida.jogador.atributos.vida_maxima
                assert len(partida.inimigos) <= config.MAXIMO_INIMIGOS
                assert len(partida.jogador.armas) <= 6
                assert len(partida.jogador.itens) <= 6
                assert all((p.velocidade <= config.VELOCIDADE_MAXIMA_PROJETIL + 1e-06 for p in partida.projeteis))
                assert all((e.rect.center == (round(e.pos.x), round(e.pos.y)) for e in partida.inimigos))
                if quadro % 300 == 0:
                    partida.desenhar(tela, False)
                quadros += 1
            assert partida.fases.atual.NOME == 'Fase 2: Ruínas'
            assert chefes
            print(f'{personagem.NOME}/{dificuldade.nome}: 5 min, {partida.abates} abates, {len(chefes)} chefes, invariantes OK', flush=True)
    print(f'{quadros} quadros aprovados.', flush=True)
    pygame.quit()
if __name__ == '__main__':
    main()
