import pygame
from src.entidades.atributos import Atributos
from src.entidades.jogador import Jogador
from src.ui.imagens import carregar_animacoes_cacador, carregar_animacoes_guardiao, carregar_animacoes_mago

class Mago(Jogador):
    NOME = 'Mago'
    DESCRICAO = 'Equilibrado. A cada 5 níveis, 5% a menos de recarga (até 25%).'
    COR = (110, 130, 255)
    ATRIBUTOS_BASE = Atributos()

    @classmethod
    def animacoes_caminhada(cls) -> dict[str, tuple[pygame.Surface, ...]]:
        return carregar_animacoes_mago() or super().animacoes_caminhada()

    def _aplicar_bonus_proprio(self, atributos: Atributos) -> Atributos:
        reducao = min(0.05 * (self.nivel // 5), 0.25)
        return atributos.com_bonus('recarga', -reducao)

class Cacador(Jogador):
    NOME = 'Caçador'
    DESCRICAO = 'Rápido e frágil. Ganha +1 projétil nos níveis 10 e 20.'
    COR = (90, 200, 120)
    ATRIBUTOS_BASE = Atributos(vida_maxima=80, velocidade=230)
    POSSUI_DIRECOES_VERTICAIS = False

    @classmethod
    def animacoes_caminhada(cls) -> dict[str, tuple[pygame.Surface, ...]]:
        return carregar_animacoes_cacador() or super().animacoes_caminhada()

    def _aplicar_bonus_proprio(self, atributos: Atributos) -> Atributos:
        extras = sum((1 for nivel in (10, 20) if self.nivel >= nivel))
        return atributos.com_bonus('quantidade', extras)

class Guardiao(Jogador):
    NOME = 'Guardião'
    DESCRICAO = 'Resistente e lento. A cada 5 níveis, +0,2 de regeneração por segundo (até +1,0).'
    COR = (230, 170, 60)
    ATRIBUTOS_BASE = Atributos(vida_maxima=150, velocidade=160, armadura=2)
    POSSUI_DIRECOES_VERTICAIS = False

    @classmethod
    def animacoes_caminhada(cls) -> dict[str, tuple[pygame.Surface, ...]]:
        return carregar_animacoes_guardiao() or super().animacoes_caminhada()

    def _aplicar_bonus_proprio(self, atributos: Atributos) -> Atributos:
        bonus = min(0.2 * (self.nivel // 5), 1.0)
        return atributos.com_bonus('regeneracao', bonus)
PERSONAGENS: dict[str, type[Jogador]] = {'mago': Mago, 'cacador': Cacador, 'guardiao': Guardiao}
