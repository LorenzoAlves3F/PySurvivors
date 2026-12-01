from __future__ import annotations
from typing import TYPE_CHECKING
import pygame
from src.entidades.aura import Aura
from src.equipamentos.arma import Arma, EstatisticasArma
from src.equipamentos.raridade import Raridade
if TYPE_CHECKING:
    from src.partida import Partida

class AuraDeAlho(Arma):
    NOME = 'Aura de Alho'
    DESCRICAO = 'Dá dano a cada segundo em quem chega perto.'
    RARIDADE = Raridade.RARA
    COR = (200, 240, 140)
    NIVEIS = (EstatisticasArma(dano=5, recarga=1.0, raio=60, empurrao=200), EstatisticasArma(dano=6, recarga=1.0, raio=70, empurrao=200), EstatisticasArma(dano=8, recarga=1.0, raio=75, empurrao=220), EstatisticasArma(dano=8, recarga=0.85, raio=85, empurrao=220), EstatisticasArma(dano=11, recarga=0.85, raio=95, empurrao=250))

    def __init__(self) -> None:
        super().__init__()
        self._aura: Aura | None = None

    def atualizar(self, dt: float, partida: Partida) -> None:
        raio = self.estatisticas(partida.jogador.atributos).raio
        if self._aura is None or not self._aura.alive():
            self._aura = Aura(partida.jogador.pos, raio, self.COR)
            partida.adicionar_efeito(self._aura)
        self._aura.acompanhar(partida.jogador.pos, raio)
        super().atualizar(dt, partida)

    def _atacar(self, partida: Partida, estatisticas: EstatisticasArma) -> bool:
        if self._aura is None:
            return False
        dentro = pygame.sprite.spritecollide(self._aura, partida.inimigos, False, pygame.sprite.collide_circle)
        for inimigo in dentro:
            partida.causar_dano(inimigo, estatisticas.dano, inimigo.pos - partida.jogador.pos, estatisticas.empurrao)
        return bool(dentro)
