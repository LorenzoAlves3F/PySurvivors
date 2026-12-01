import pygame
from pygame.math import Vector2
from src import config
from src.entidades.entidade import Entidade
from src.equipamentos.arma import Arma, EstatisticasArma
from src.equipamentos.raridade import Raridade

class Golpe(Entidade):

    def __init__(self, partida, lado, estatisticas):
        self._partida, self._lado = (partida, lado)
        self._dano = estatisticas.dano
        self._restante = 0.15
        self._atingidos = set()
        largura = max(1, round(150 * estatisticas.raio))
        altura = max(1, round(40 * estatisticas.raio))
        imagem = pygame.Surface((largura, altura), pygame.SRCALPHA)
        pygame.draw.rect(imagem, (240, 195, 100, 110), imagem.get_rect(), border_radius=8)
        pygame.draw.line(imagem, (255, 225, 160), (0, altura // 2), (largura - 1, altura // 2), 3)
        super().__init__(partida.jogador.pos, imagem, 0, config.CAMADA_PROJETEIS)
        self._acompanhar()
        self._acertar()

    def _acompanhar(self):
        self.posicionar(self._partida.jogador.pos + Vector2(self._lado * self.rect.width / 2, 0))

    def _acertar(self):
        for alvo in pygame.sprite.spritecollide(self, self._partida.inimigos, False, pygame.sprite.collide_rect):
            if alvo not in self._atingidos:
                self._atingidos.add(alvo)
                self._partida.causar_dano(alvo, self._dano, Vector2(self._lado, 0), 180)

    def update(self, dt):
        self._restante -= dt
        if self._restante <= 0:
            self.kill()
            return
        self._acompanhar()
        self._acertar()

class Chicote(Arma):
    NOME = 'Chicote'
    DESCRICAO = 'Golpe lateral em área. Evolui para os dois lados.'
    RARIDADE = Raridade.COMUM
    COR = (240, 195, 100)
    NIVEIS = (EstatisticasArma(12, 1.3, quantidade=1, raio=1), EstatisticasArma(12, 1.3, quantidade=2, raio=1), EstatisticasArma(17, 1.3, quantidade=2, raio=1), EstatisticasArma(17, 1.3, quantidade=2, raio=1.2), EstatisticasArma(22, 1.1, quantidade=2, raio=1.2))

    def _atacar(self, partida, estatisticas):
        lado = -1 if partida.jogador.direcao_olhar.x < 0 else 1
        lados = (lado, -lado) if estatisticas.quantidade >= 2 else (lado,)
        for direcao in lados:
            partida.adicionar_efeito(Golpe(partida, direcao, estatisticas))
        return True
