from pygame.math import Vector2
from src import config
from src.entidades.entidade import Entidade
from src.ui.fontes import fonte

class NumeroDano(Entidade):

    def __init__(self, pos: Vector2 | tuple[float, float], dano: float, critico: bool) -> None:
        tamanho = config.TAMANHO_NUMERO_CRITICO if critico else config.TAMANHO_NUMERO_DANO
        cor = config.COR_NUMERO_CRITICO if critico else config.COR_NUMERO_DANO
        imagem = fonte(tamanho).render(str(max(round(dano), 1)), True, cor)
        super().__init__(pos, imagem, 0, config.CAMADA_NUMEROS)
        self._critico = critico
        self._tempo_restante = config.DURACAO_NUMERO_DANO

    @property
    def critico(self) -> bool:
        return self._critico

    def update(self, dt: float) -> None:
        self._tempo_restante -= dt
        if self._tempo_restante <= 0:
            self.kill()
            return
        self._pos.y -= config.VELOCIDADE_NUMERO_DANO * dt
        self.sincronizar_rect()
        self.image.set_alpha(round(255 * self._tempo_restante / config.DURACAO_NUMERO_DANO))
