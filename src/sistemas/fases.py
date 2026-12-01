from abc import ABC, abstractmethod
import logging
import random
import pygame
from pygame.math import Vector2
from src import config
from src.entidades.entidade import Entidade

class Runa(Entidade):
    RAIO = 72
    AVISO = 1.5
    DURACAO = 2.1

    def __init__(self, pos, jogador, *grupos):
        super().__init__(pos, pygame.Surface((148, 148), pygame.SRCALPHA), self.RAIO, config.CAMADA_PERSONAGENS - 1, *grupos)
        self.jogador = jogador
        self.tempo = 0.0
        self.disparou = False
        self._desenhar()

    def update(self, dt):
        self.tempo += dt
        if self.tempo >= self.AVISO and (not self.disparou):
            self.disparou = True
            if self.pos.distance_to(self.jogador.pos) <= self.RAIO + self.jogador.radius:
                self.jogador.receber_dano(18)
        if self.tempo >= self.DURACAO:
            self.kill()
        else:
            self._desenhar()

    def _desenhar(self):
        self.image.fill((0, 0, 0, 0))
        centro = (74, 74)
        if self.disparou:
            pygame.draw.circle(self.image, (240, 100, 55, 155), centro, self.RAIO)
        else:
            pygame.draw.circle(self.image, (230, 165, 65, 45), centro, self.RAIO)
            pygame.draw.circle(self.image, (255, 195, 85), centro, self.RAIO, 3)
            raio = max(3, round(self.RAIO * min(self.tempo / self.AVISO, 1)))
            pygame.draw.circle(self.image, (255, 195, 85), centro, raio, 2)
        pygame.draw.line(self.image, (255, 225, 150), (64, 64), (84, 84), 3)
        pygame.draw.line(self.image, (255, 225, 150), (84, 64), (64, 84), 3)

class Fase(ABC):

    @abstractmethod
    def atualizar(self, dt, partida):
        pass

class Bosque(Fase):
    NOME = 'Fase 1: Bosque'
    OBJETIVO = 'Sobreviva até 02:00 para chegar às Ruínas.'

    def atualizar(self, dt, partida):
        pass

class Ruinas(Fase):
    NOME = 'Fase 2: Ruínas'
    OBJETIVO = 'Saia dos círculos antes da explosão das runas!'

    def __init__(self):
        self.restante = 4.0

    def atualizar(self, dt, partida):
        self.restante -= dt
        if self.restante <= 0:
            self.restante += 8.0 / partida.dificuldade.multiplicador_spawn
            origem = partida.jogador.pos
            angulo = random.uniform(0, 360)
            for deslocamento in (Vector2(), Vector2(190, 0).rotate(angulo), Vector2(190, 0).rotate(angulo + 160)):
                Runa(origem + deslocamento, partida.jogador, partida._camera, partida.runas)

class GerenciadorFases:
    TRANSICAO = 120.0

    def __init__(self):
        self.atual = Bosque()
        self.aviso = 5.0

    def atualizar(self, dt, partida):
        self.aviso = max(0.0, self.aviso - dt)
        if isinstance(self.atual, Bosque) and partida.tempo + 1e-09 >= self.TRANSICAO:
            self.atual = Ruinas()
            self.aviso = 5.0
            partida._camera.usar_ruinas()
            logging.info('Mudança de fase: Ruínas; tempo=%.2f', partida.tempo)
            return
        self.atual.atualizar(dt, partida)
