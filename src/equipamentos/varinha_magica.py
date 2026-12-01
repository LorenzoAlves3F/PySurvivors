from __future__ import annotations
from typing import TYPE_CHECKING
from src.entidades.projetil import Projetil
from src.equipamentos.arma import Arma, EstatisticasArma
from src.equipamentos.raridade import Raridade
if TYPE_CHECKING:
    from src.partida import Partida

class VarinhaMagica(Arma):
    NOME = 'Varinha Mágica'
    DESCRICAO = 'Atira no inimigo mais próximo.'
    RARIDADE = Raridade.COMUM
    COR = (150, 200, 255)
    NIVEIS = (EstatisticasArma(dano=10, recarga=1.2, velocidade=400, quantidade=1, perfuracao=1, duracao=2.0, raio=6, empurrao=300), EstatisticasArma(dano=10, recarga=1.2, velocidade=400, quantidade=2, perfuracao=1, duracao=2.0, raio=6, empurrao=300), EstatisticasArma(dano=15, recarga=1.2, velocidade=400, quantidade=2, perfuracao=1, duracao=2.0, raio=6, empurrao=300), EstatisticasArma(dano=15, recarga=1.0, velocidade=450, quantidade=3, perfuracao=1, duracao=2.0, raio=6, empurrao=300), EstatisticasArma(dano=20, recarga=1.0, velocidade=450, quantidade=3, perfuracao=2, duracao=2.0, raio=7, empurrao=350))

    def _atacar(self, partida: Partida, estatisticas: EstatisticasArma) -> bool:
        origem = partida.jogador.pos
        alvos = partida.inimigos_mais_proximos(origem, estatisticas.quantidade)
        if not alvos:
            return False
        for i in range(estatisticas.quantidade):
            alvo = alvos[i % len(alvos)]
            direcao = alvo.pos - origem
            if direcao.length_squared() == 0:
                direcao = partida.jogador.direcao_olhar
            partida.adicionar_projetil(Projetil(origem, direcao, velocidade=estatisticas.velocidade, dano=estatisticas.dano, perfuracao=estatisticas.perfuracao, duracao=estatisticas.duracao, raio=estatisticas.raio, cor=self.COR, empurrao=estatisticas.empurrao))
        return True
