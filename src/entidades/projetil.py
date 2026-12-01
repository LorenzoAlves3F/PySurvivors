import pygame
from pygame.math import Vector2
from src import config
from src.ui.assets import carregar
from src.entidades.entidade import Entidade, superficie_circulo

class Projetil(Entidade):

    def __init__(self, pos: Vector2 | tuple[float, float], direcao: Vector2, *, velocidade: float, dano: float, perfuracao: int, duracao: float, raio: float, cor: config.Cor, empurrao: float=0.0, asset: str='projetil_varinha') -> None:
        raio_inteiro = max(round(raio), 1)
        super().__init__(pos, superficie_circulo(raio_inteiro, cor), raio_inteiro, config.CAMADA_PROJETEIS)
        self._velocidade = Vector2(direcao).normalize() * min(velocidade, config.VELOCIDADE_MAXIMA_PROJETIL)
        tamanho = (20, 10) if asset == 'faca' else (16, 16)
        quadros = carregar(asset, *tamanho)
        self._quadros = tuple((pygame.transform.rotate(q, -direcao.as_polar()[1]) for q in quadros))
        self._animacao = 0.0
        if self._quadros:
            self.image = self._quadros[0]
            self.rect = self.image.get_rect(center=self.rect.center)
        self._dano = dano
        self._empurrao = empurrao
        self._perfuracao_restante = perfuracao
        self._tempo_restante = duracao
        self._atingidos: set[pygame.sprite.Sprite] = set()

    @property
    def dano(self) -> float:
        return self._dano

    @property
    def empurrao(self) -> float:
        return self._empurrao

    @property
    def direcao(self) -> Vector2:
        return self._velocidade.normalize()

    @property
    def velocidade(self) -> float:
        return self._velocidade.length()

    def pode_atingir(self, alvo: pygame.sprite.Sprite) -> bool:
        return self.alive() and alvo not in self._atingidos

    def registrar_acerto(self, alvo: pygame.sprite.Sprite) -> None:
        self._atingidos.add(alvo)
        self._perfuracao_restante -= 1
        if self._perfuracao_restante <= 0:
            self.kill()

    def update(self, dt: float) -> None:
        self._animacao += dt
        if self._quadros:
            self.image = self._quadros[int(self._animacao * 8) % len(self._quadros)]
        self._pos += self._velocidade * dt
        self.sincronizar_rect()
        self._tempo_restante -= dt
        if self._tempo_restante <= 0:
            self.kill()
