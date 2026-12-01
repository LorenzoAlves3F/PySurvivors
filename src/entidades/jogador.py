from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
import pygame
from pygame.math import Vector2
from src import config
from src.entidades.atributos import Atributos
from src.entidades.entidade import Entidade, superficie_circulo
if TYPE_CHECKING:
    from src.equipamentos.arma import Arma
    from src.equipamentos.itens_passivos import ItemPassivo
DIRECOES_ANIMACAO = {(0, 1): 'baixo', (0, -1): 'cima', (-1, 0): 'esquerda', (1, 0): 'direita', (-1, 1): 'baixo_esquerda', (1, 1): 'baixo_direita', (-1, -1): 'cima_esquerda', (1, -1): 'cima_direita'}

class Jogador(Entidade, ABC):
    NOME = 'Jogador'
    DESCRICAO = ''
    COR: config.Cor = (255, 255, 255)
    ATRIBUTOS_BASE = Atributos()
    POSSUI_DIRECOES_VERTICAIS = True

    def __init__(self, pos: tuple[float, float], bonus_loja: dict[str, float], *grupos: pygame.sprite.AbstractGroup) -> None:
        self._animacoes = self.animacoes_caminhada()
        self._animacoes_piscando = {direcao: self._quadros_piscando(quadros) for direcao, quadros in self._animacoes.items()}
        self._tempo_animacao = 0.0
        self._direcao_animacao = 'direita'
        imagem = self._animacoes[self._direcao_animacao][0]
        super().__init__(pos, imagem, config.RAIO_JOGADOR, config.CAMADA_PERSONAGENS, *grupos)
        self._bonus_loja = dict(bonus_loja)
        self._nivel = 1
        self._xp = 0.0
        self._direcao_olhar = Vector2(1, 0)
        self._atributos = self.ATRIBUTOS_BASE
        self._vida = self.ATRIBUTOS_BASE.vida_maxima
        self._tempo_invencivel = 0.0
        self._invencivel_teste = False
        self._revives_usados = 0
        self._armas: list[Arma] = []
        self._itens: list[ItemPassivo] = []
        self.recalcular_atributos()

    @classmethod
    def quadros_animacao(cls) -> tuple[pygame.Surface, ...]:
        return cls.animacoes_caminhada()['baixo']

    @classmethod
    def animacoes_caminhada(cls) -> dict[str, tuple[pygame.Surface, ...]]:
        quadros = (superficie_circulo(config.RAIO_JOGADOR, cls.COR),)
        return dict.fromkeys(DIRECOES_ANIMACAO.values(), quadros)

    @staticmethod
    def _quadros_piscando(quadros: tuple[pygame.Surface, ...]) -> tuple[pygame.Surface, ...]:
        resultado = tuple((quadro.copy() for quadro in quadros))
        for quadro in resultado:
            quadro.set_alpha(config.ALFA_PISCANDO)
        return resultado

    @property
    def atributos(self) -> Atributos:
        return self._atributos

    @property
    def nivel(self) -> int:
        return self._nivel

    @property
    def xp(self) -> float:
        return self._xp

    @property
    def xp_para_proximo_nivel(self) -> float:
        return config.XP_PRIMEIRO_NIVEL + config.XP_POR_NIVEL * (self._nivel - 1)

    def ganhar_xp(self, quantidade: float, com_crescimento: bool=True) -> int:
        self._xp += quantidade * (self._atributos.crescimento if com_crescimento else 1)
        niveis = 0
        while self._xp >= self.xp_para_proximo_nivel:
            self._xp -= self.xp_para_proximo_nivel
            self._nivel += 1
            niveis += 1
        if niveis:
            self.recalcular_atributos()
        return niveis

    @property
    def direcao_olhar(self) -> Vector2:
        return Vector2(self._direcao_olhar)

    @property
    def vida(self) -> float:
        return self._vida

    @property
    def vivo(self) -> bool:
        return self._vida > 0

    @property
    def invencivel(self) -> bool:
        return self._tempo_invencivel > 0 or self._invencivel_teste

    @property
    def invencivel_teste(self) -> bool:
        return self._invencivel_teste

    @property
    def armas(self) -> tuple[Arma, ...]:
        return tuple(self._armas)

    def adicionar_arma(self, arma: Arma) -> bool:
        if len(self._armas) >= config.MAXIMO_ARMAS:
            return False
        self._armas.append(arma)
        return True

    @property
    def itens(self) -> tuple[ItemPassivo, ...]:
        return tuple(self._itens)

    def adicionar_item(self, item: ItemPassivo) -> bool:
        if len(self._itens) >= config.MAXIMO_ITENS:
            return False
        self._itens.append(item)
        self.recalcular_atributos()
        return True

    def update(self, dt: float) -> None:
        movendo = self._mover(dt)
        self._regenerar(dt)
        self._contar_invencibilidade(dt)
        self._animar(dt, movendo)

    def receber_dano(self, dano: float) -> bool:
        if self.invencivel or not self.vivo:
            return False
        self._vida = max(self._vida - max(dano - self._atributos.armadura, 1), 0)
        self._tempo_invencivel = config.INVENCIBILIDADE_DANO
        if self._vida <= 0:
            self._tentar_reviver()
        return True

    def curar(self, quantidade: float) -> None:
        if self.vivo:
            self._vida = min(self._vida + quantidade, self._atributos.vida_maxima)

    def alternar_invencivel_teste(self) -> bool:
        self._invencivel_teste = not self._invencivel_teste
        return self._invencivel_teste

    def _mover(self, dt: float) -> bool:
        teclas = pygame.key.get_pressed()
        direcao = Vector2(teclas[pygame.K_d] - teclas[pygame.K_a], teclas[pygame.K_s] - teclas[pygame.K_w])
        if direcao.length_squared() == 0:
            return False
        if self.POSSUI_DIRECOES_VERTICAIS or direcao.x != 0:
            self._direcao_animacao = DIRECOES_ANIMACAO[int(direcao.x), int(direcao.y)]
        direcao = direcao.normalize()
        self._direcao_olhar = direcao
        self._pos += direcao * self._atributos.velocidade * dt
        self.sincronizar_rect()
        return True

    def _regenerar(self, dt: float) -> None:
        if self._atributos.regeneracao > 0:
            self.curar(self._atributos.regeneracao * dt)

    def _contar_invencibilidade(self, dt: float) -> None:
        self._tempo_invencivel = max(self._tempo_invencivel - dt, 0)

    def _animar(self, dt: float, movendo: bool) -> None:
        quadros = self._animacoes[self._direcao_animacao]
        duracao_ciclo = len(quadros) / config.FPS_ANIMACAO_JOGADOR
        self._tempo_animacao = (self._tempo_animacao + dt) % duracao_ciclo if movendo else 0.0
        indice = int(self._tempo_animacao * config.FPS_ANIMACAO_JOGADOR)
        piscando = self._tempo_invencivel > 0 and int(self._tempo_invencivel / config.INTERVALO_PISCA) % 2 == 0
        if piscando:
            quadros = self._animacoes_piscando[self._direcao_animacao]
        self.image = quadros[indice]

    def _tentar_reviver(self) -> None:
        if self._revives_usados < self._atributos.reviver:
            self._revives_usados += 1
            self._vida = self._atributos.vida_maxima * config.FRACAO_VIDA_REVIVER
            self._tempo_invencivel = config.INVENCIBILIDADE_REVIVER

    def recalcular_atributos(self) -> None:
        vida_maxima_anterior = self._atributos.vida_maxima
        atributos = self.ATRIBUTOS_BASE
        for nome, valor in self._bonus_loja.items():
            atributos = atributos.com_bonus(nome, valor)
        for item in self._itens:
            atributos = item.aplicar(atributos)
        self._atributos = self._aplicar_bonus_proprio(atributos)
        aumento = max(self._atributos.vida_maxima - vida_maxima_anterior, 0)
        self._vida = min(self._vida + aumento, self._atributos.vida_maxima)

    @abstractmethod
    def _aplicar_bonus_proprio(self, atributos: Atributos) -> Atributos:
        pass
