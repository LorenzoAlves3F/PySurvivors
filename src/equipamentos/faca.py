from __future__ import annotations
from typing import TYPE_CHECKING
from src import config
from src.entidades.projetil import Projetil
from src.equipamentos.arma import Arma, EstatisticasArma
from src.equipamentos.raridade import Raridade
if TYPE_CHECKING:
    from src.partida import Partida

class Faca(Arma):
    NOME = 'Faca'
    DESCRICAO = 'Lançada para onde você anda. Atravessa inimigos.'
    RARIDADE = Raridade.COMUM
    COR = (225, 225, 235)
    NIVEIS = (EstatisticasArma(dano=7, recarga=0.9, velocidade=450, quantidade=1, perfuracao=2, duracao=1.5, raio=5, empurrao=200), EstatisticasArma(dano=7, recarga=0.9, velocidade=450, quantidade=2, perfuracao=2, duracao=1.5, raio=5, empurrao=200), EstatisticasArma(dano=10, recarga=0.9, velocidade=450, quantidade=2, perfuracao=2, duracao=1.5, raio=5, empurrao=200), EstatisticasArma(dano=10, recarga=0.8, velocidade=500, quantidade=3, perfuracao=3, duracao=1.5, raio=5, empurrao=200), EstatisticasArma(dano=13, recarga=0.7, velocidade=500, quantidade=3, perfuracao=3, duracao=1.5, raio=6, empurrao=250))

    def _atacar(self, partida: Partida, estatisticas: EstatisticasArma) -> bool:
        jogador = partida.jogador
        direcao = jogador.direcao_olhar
        lateral = direcao.rotate(90)
        for i in range(estatisticas.quantidade):
            deslocamento = (i - (estatisticas.quantidade - 1) / 2) * config.ESPACAMENTO_FACAS
            partida.adicionar_projetil(Projetil(jogador.pos + lateral * deslocamento, direcao, velocidade=estatisticas.velocidade, dano=estatisticas.dano, perfuracao=estatisticas.perfuracao, duracao=estatisticas.duracao, raio=estatisticas.raio, cor=self.COR, empurrao=estatisticas.empurrao, asset='faca'))
        return True
