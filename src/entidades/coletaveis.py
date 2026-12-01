from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
import pygame
from pygame.math import Vector2
from src import config
from src.ui.assets import carregar
from src.entidades.entidade import Entidade, superficie_circulo
if TYPE_CHECKING:
    from src.partida import Partida

class Coletavel(Entidade, ABC):
    RAIO = 6
    ATRAI_NO_RAIO_DE_COLETA = True

    def __init__(self, pos: Vector2 | tuple[float, float], alvo: Entidade) -> None:
        imagem = self._criar_imagem()
        super().__init__(pos, imagem, imagem.get_width() // 2, config.CAMADA_COLETAVEIS)
        if isinstance(self, Gema):
            nome = {config.XP_GEMA_AZUL: 'gema_azul', config.XP_GEMA_VERDE: 'gema_verde', config.XP_GEMA_VERMELHA: 'gema_vermelha'}[self._valor]
            tamanho = 16
        else:
            nome = type(self).__name__.lower()
            tamanho = 14 if nome == 'moeda' else 20
        self._quadros = carregar(nome, tamanho, tamanho) or (imagem,)
        self._animacao = 0.0
        self.image = self._quadros[0]
        self.rect = self.image.get_rect(center=self.rect.center)
        self.radius = self.image.get_width() // 2
        self._alvo = alvo
        self._atraido = False
        self._velocidade = 0.0

    @property
    def atraido(self) -> bool:
        return self._atraido

    def atrair(self) -> None:
        if not self._atraido:
            self._atraido = True
            self._velocidade = config.VELOCIDADE_INICIAL_COLETA

    def update(self, dt: float) -> None:
        self._animacao += dt
        self.image = self._quadros[int(self._animacao * 8) % len(self._quadros)]
        if not self._atraido:
            return
        self._velocidade = min(self._velocidade + config.ACELERACAO_COLETA * dt, config.VELOCIDADE_MAXIMA_COLETA)
        direcao = self._alvo.pos - self._pos
        passo = self._velocidade * dt
        if passo >= direcao.length():
            self._pos.update(self._alvo.pos)
        else:
            self._pos += direcao.normalize() * passo
        self.sincronizar_rect()

    @abstractmethod
    def _criar_imagem(self) -> pygame.Surface:
        pass

    @abstractmethod
    def coletar(self, partida: Partida) -> None:
        pass

class Gema(Coletavel):
    TIPOS = {config.XP_GEMA_AZUL: (6, config.COR_GEMA_AZUL), config.XP_GEMA_VERDE: (7, config.COR_GEMA_VERDE), config.XP_GEMA_VERMELHA: (9, config.COR_GEMA_VERMELHA)}

    def __init__(self, pos: Vector2 | tuple[float, float], alvo: Entidade, valor: int) -> None:
        if valor not in self.TIPOS:
            raise ValueError(f'Gema de valor {valor} não existe')
        self._valor = valor
        super().__init__(pos, alvo)

    @property
    def valor(self) -> int:
        return self._valor

    def _criar_imagem(self) -> pygame.Surface:
        raio, cor = self.TIPOS[self._valor]
        superficie = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
        losango = [(raio, 0), (raio * 2 - 1, raio), (raio, raio * 2 - 1), (0, raio)]
        pygame.draw.polygon(superficie, cor, losango)
        return superficie

    def coletar(self, partida: Partida) -> None:
        partida.ganhar_xp(self._valor)

class Moeda(Coletavel):

    def _criar_imagem(self) -> pygame.Surface:
        superficie = superficie_circulo(self.RAIO, config.COR_MOEDA)
        pygame.draw.circle(superficie, (170, 130, 30), (self.RAIO, self.RAIO), self.RAIO, 2)
        return superficie

    def coletar(self, partida: Partida) -> None:
        partida.ganhar_moedas(1)

class Frango(Coletavel):
    RAIO = 9
    ATRAI_NO_RAIO_DE_COLETA = False

    def _criar_imagem(self) -> pygame.Surface:
        superficie = superficie_circulo(self.RAIO, config.COR_FRANGO)
        pygame.draw.circle(superficie, (245, 240, 230), (self.RAIO + 4, self.RAIO - 4), 3)
        return superficie

    def coletar(self, partida: Partida) -> None:
        partida.jogador.curar(config.CURA_FRANGO)

class Ima(Coletavel):
    RAIO = 9
    ATRAI_NO_RAIO_DE_COLETA = False

    def _criar_imagem(self) -> pygame.Surface:
        lado = self.RAIO * 2
        superficie = pygame.Surface((lado, lado), pygame.SRCALPHA)
        pygame.draw.rect(superficie, config.COR_IMA, (0, 0, lado, lado), border_radius=4)
        pygame.draw.rect(superficie, (0, 0, 0, 0), (5, 0, lado - 10, lado - 6))
        pygame.draw.rect(superficie, (200, 200, 210), (0, 0, 5, 5))
        pygame.draw.rect(superficie, (200, 200, 210), (lado - 5, 0, 5, 5))
        return superficie

    def coletar(self, partida: Partida) -> None:
        for gema in partida.gemas:
            gema.atrair()
