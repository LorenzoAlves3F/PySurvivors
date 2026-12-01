from __future__ import annotations
from abc import abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING
from src import config
from src.entidades.atributos import Atributos
from src.equipamentos.equipamento import Equipamento
if TYPE_CHECKING:
    from src.entidades.jogador import Jogador
    from src.partida import Partida

@dataclass(frozen=True)
class EstatisticasArma:
    dano: float
    recarga: float
    velocidade: float = 0.0
    quantidade: int = 1
    perfuracao: int = 1
    duracao: float = 0.0
    raio: float = 0.0
    empurrao: float = 0.0
_ROTULOS_ESTATISTICAS = {'dano': ('de dano', 'de dano'), 'recarga': ('s de recarga', 's de recarga'), 'velocidade': ('de velocidade', 'de velocidade'), 'quantidade': ('projétil', 'projéteis'), 'perfuracao': ('de perfuração', 'de perfuração'), 'duracao': ('s de duração', 's de duração'), 'raio': ('de área', 'de área'), 'empurrao': ('de empurrão', 'de empurrão')}

def formatar_numero(valor: float) -> str:
    return f'{round(valor, 2):g}'.replace('.', ',')

class Arma(Equipamento):
    NIVEIS: tuple[EstatisticasArma, ...] = ()
    COR: config.Cor = (255, 255, 255)

    def __init__(self) -> None:
        super().__init__()
        self._tempo_recarga = 0.0

    @property
    def nivel_maximo(self) -> int:
        return len(self.NIVEIS)

    def equipar(self, jogador: Jogador) -> bool:
        return jogador.adicionar_arma(self)

    def descricao_proximo_nivel(self) -> str:
        if self.no_nivel_maximo:
            return 'Nível máximo.'
        atual, proximo = (self.NIVEIS[self.nivel - 1], self.NIVEIS[self.nivel])
        mudancas = []
        for campo, (singular, plural) in _ROTULOS_ESTATISTICAS.items():
            diferenca = getattr(proximo, campo) - getattr(atual, campo)
            if diferenca != 0:
                sinal = '+' if diferenca > 0 else '-'
                rotulo = singular if abs(diferenca) == 1 else plural
                mudancas.append(f'{sinal}{formatar_numero(abs(diferenca))} {rotulo}')
        return ', '.join(mudancas) + '.'

    def estatisticas(self, atributos: Atributos) -> EstatisticasArma:
        base = self.NIVEIS[self.nivel - 1]
        return EstatisticasArma(dano=base.dano * atributos.dano, recarga=base.recarga * max(atributos.recarga, config.RECARGA_MINIMA), velocidade=min(base.velocidade * atributos.velocidade_projetil, config.VELOCIDADE_MAXIMA_PROJETIL), quantidade=base.quantidade + atributos.quantidade, perfuracao=base.perfuracao, duracao=base.duracao * atributos.duracao, raio=base.raio * atributos.area, empurrao=base.empurrao)

    def atualizar(self, dt: float, partida: Partida) -> None:
        if self._tempo_recarga > 0:
            self._tempo_recarga -= dt
            if self._tempo_recarga > 0:
                return
        estatisticas = self.estatisticas(partida.jogador.atributos)
        if self._atacar(partida, estatisticas):
            self._tempo_recarga += estatisticas.recarga
        else:
            self._tempo_recarga = 0

    @abstractmethod
    def _atacar(self, partida: Partida, estatisticas: EstatisticasArma) -> bool:
        pass
