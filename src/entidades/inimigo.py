import math
import pygame
from pygame.math import Vector2
from src import config
from src.ui.assets import carregar
from src.entidades.entidade import Entidade, superficie_circulo

class Inimigo(Entidade):
    RAIO = config.RAIO_INIMIGO
    COR: config.Cor = config.COR_INIMIGO
    VIDA = config.VIDA_INIMIGO
    VELOCIDADE = config.VELOCIDADE_INIMIGO
    DANO = config.DANO_INIMIGO

    def __init__(self, pos: Vector2 | tuple[float, float], alvo: Entidade, *grupos: pygame.sprite.AbstractGroup, multiplicador_vida: float=1.0, multiplicador_velocidade: float=1.0, multiplicador_dano: float=1.0) -> None:
        imagem = superficie_circulo(self.RAIO, self.COR)
        super().__init__(pos, imagem, self.RAIO, config.CAMADA_PERSONAGENS, *grupos)
        nome = {'Inimigo': 'inimigo', 'Morcego': 'morcego', 'Brutamontes': 'brutamontes', 'Chefe': 'chefe'}[type(self).__name__]
        tamanho = {'inimigo': 40, 'morcego': 32, 'brutamontes': 56, 'chefe': 96}[nome]
        self._quadros = carregar(nome, tamanho, tamanho) or (imagem,)
        self._animacao = 0.0
        self._pisca = 0.0
        self._brancos = []
        for quadro in self._quadros:
            branco = quadro.copy()
            branco.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_MAX)
            self._brancos.append(branco)
        self._imagem_branca = self._brancos[0]
        self._alvo = alvo
        self._vida = self.VIDA * multiplicador_vida
        self._velocidade = self.VELOCIDADE * multiplicador_velocidade
        self._dano = self.DANO * multiplicador_dano
        self._empurrao = Vector2()

    @property
    def dano(self) -> float:
        return self._dano

    @property
    def vida(self) -> float:
        return self._vida

    @property
    def velocidade(self) -> float:
        return self._velocidade

    @property
    def vivo(self) -> bool:
        return self._vida > 0

    def receber_dano(self, dano: float) -> bool:
        if not self.vivo:
            return False
        self._pisca = 0.1
        self._vida = max(self._vida - dano, 0)
        return not self.vivo

    def empurrar(self, direcao: Vector2, forca: float) -> None:
        if forca <= 0 or direcao.length_squared() == 0:
            return
        self._empurrao = direcao.normalize() * forca

    def _atualizar_visual(self, dt):
        self._animacao += dt
        self._pisca = max(0, self._pisca - dt)
        indice = int(self._animacao * 8) % len(self._quadros)
        self.image = self._brancos[indice] if self._pisca else self._quadros[indice]
        self.rect = self.image.get_rect(center=self.rect.center)

    def update(self, dt: float) -> None:
        self._atualizar_visual(dt)
        self._pos += self._passo_perseguicao(dt) + self._empurrao * dt
        self._empurrao *= math.exp(-config.DECAIMENTO_EMPURRAO * dt)
        self.sincronizar_rect()

    def _passo_perseguicao(self, dt: float) -> Vector2:
        direcao = self._alvo.pos - self._pos
        distancia = direcao.length()
        alcance = self.radius + self._alvo.radius - config.FOLGA_CONTATO
        if distancia <= alcance:
            return Vector2()
        return direcao.normalize() * min(self._velocidade * dt, distancia - alcance)

class Morcego(Inimigo):
    RAIO = config.RAIO_MORCEGO
    COR = config.COR_MORCEGO
    VIDA = config.VIDA_MORCEGO
    VELOCIDADE = config.VELOCIDADE_MORCEGO
    DANO = config.DANO_MORCEGO

class Brutamontes(Inimigo):
    RAIO = config.RAIO_BRUTAMONTES
    COR = config.COR_BRUTAMONTES
    VIDA = config.VIDA_BRUTAMONTES
    VELOCIDADE = config.VELOCIDADE_BRUTAMONTES
    DANO = config.DANO_BRUTAMONTES
