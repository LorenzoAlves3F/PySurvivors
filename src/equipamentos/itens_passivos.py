from __future__ import annotations
from typing import TYPE_CHECKING
from src.entidades.atributos import Atributos
from src.equipamentos.arma import formatar_numero
from src.equipamentos.equipamento import Equipamento
from src.equipamentos.raridade import Raridade
if TYPE_CHECKING:
    from src.entidades.jogador import Jogador

class ItemPassivo(Equipamento):
    ATRIBUTO = ''
    BONUS_POR_NIVEL = 0.0
    NIVEL_MAXIMO = 5
    PERCENTUAL = True
    ROTULO = ('', '')

    @property
    def nivel_maximo(self) -> int:
        return self.NIVEL_MAXIMO

    def aplicar(self, atributos: Atributos) -> Atributos:
        return atributos.com_bonus(self.ATRIBUTO, self.BONUS_POR_NIVEL * self.nivel)

    def equipar(self, jogador: Jogador) -> bool:
        return jogador.adicionar_item(self)

    def descricao_proximo_nivel(self) -> str:
        if self.no_nivel_maximo:
            return 'Nível máximo.'
        total = self.BONUS_POR_NIVEL * (self.nivel + 1)
        return f'{self._formatar(self.BONUS_POR_NIVEL)} (total: {self._formatar(total)}).'

    def _formatar(self, valor: float) -> str:
        sinal = '+' if valor > 0 else '-'
        if self.PERCENTUAL:
            return f'{sinal}{formatar_numero(abs(valor) * 100)}% {self.ROTULO[0]}'
        singular, plural = self.ROTULO
        return f'{sinal}{formatar_numero(abs(valor))} {(singular if abs(valor) == 1 else plural)}'

class Espinafre(ItemPassivo):
    NOME = 'Espinafre'
    DESCRICAO = '+10% de dano em todas as armas.'
    ATRIBUTO = 'dano'
    BONUS_POR_NIVEL = 0.1
    ROTULO = ('de dano', 'de dano')

class Tomo(ItemPassivo):
    NOME = 'Tomo'
    DESCRICAO = 'As armas recarregam 8% mais rápido.'
    RARIDADE = Raridade.RARA
    ATRIBUTO = 'recarga'
    BONUS_POR_NIVEL = -0.08
    ROTULO = ('de recarga', 'de recarga')

class Candelabro(ItemPassivo):
    NOME = 'Candelabro'
    DESCRICAO = '+10% de área nos ataques.'
    ATRIBUTO = 'area'
    BONUS_POR_NIVEL = 0.1
    ROTULO = ('de área', 'de área')

class Bracadeira(ItemPassivo):
    NOME = 'Braçadeira'
    DESCRICAO = 'Projéteis 10% mais rápidos.'
    ATRIBUTO = 'velocidade_projetil'
    BONUS_POR_NIVEL = 0.1
    ROTULO = ('de velocidade', 'de velocidade')

class Duplicador(ItemPassivo):
    NOME = 'Duplicador'
    DESCRICAO = '+1 projétil em todas as armas.'
    RARIDADE = Raridade.EPICA
    ATRIBUTO = 'quantidade'
    BONUS_POR_NIVEL = 1
    NIVEL_MAXIMO = 2
    PERCENTUAL = False
    ROTULO = ('projétil', 'projéteis')
