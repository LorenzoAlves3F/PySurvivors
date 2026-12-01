from pygame.math import Vector2
from src import config
from src.entidades.inimigo import Inimigo

class Chefe(Inimigo):
    RAIO = config.RAIO_CHEFE
    VIDA = config.VIDA_CHEFE
    VELOCIDADE = config.VELOCIDADE_CHEFE
    DANO = config.DANO_CHEFE
    COR = (145, 65, 180)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.vida_maxima = self.vida
        self.estado = 'perseguindo'
        self._relogio = config.INTERVALO_INVESTIDA
        self._direcao_investida = Vector2(1, 0)

    def empurrar(self, direcao, forca):
        super().empurrar(direcao, forca * 0.2)

    def update(self, dt):
        self._relogio -= dt
        if self._relogio <= 1e-09:
            if self.estado == 'perseguindo':
                self.estado, self._relogio = ('preparando', config.PREPARACAO_INVESTIDA)
                direcao = self._alvo.pos - self.pos
                self._direcao_investida = direcao.normalize() if direcao.length_squared() else Vector2(1, 0)
            elif self.estado == 'preparando':
                self.estado, self._relogio = ('investindo', config.DURACAO_INVESTIDA)
            else:
                self.estado, self._relogio = ('perseguindo', config.INTERVALO_INVESTIDA)
        if self.estado == 'perseguindo':
            super().update(dt)
        else:
            self._atualizar_visual(dt)
            if self.estado == 'investindo':
                self._pos += self._direcao_investida * config.VELOCIDADE_INVESTIDA * dt
                self.sincronizar_rect()
            elif int(self._relogio * 10) % 2:
                self.image = self._imagem_branca
