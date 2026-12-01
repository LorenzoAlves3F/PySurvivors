from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from src import config
from src.equipamentos.equipamento import Equipamento
from src.equipamentos.raridade import Raridade
if TYPE_CHECKING:
    from src.partida import Partida

class Upgrade(ABC):

    def __init__(self, titulo: str, descricao: str, raridade: Raridade) -> None:
        self._titulo = titulo
        self._descricao = descricao
        self._raridade = raridade

    @property
    def titulo(self) -> str:
        return self._titulo

    @property
    def descricao(self) -> str:
        return self._descricao

    @property
    def raridade(self) -> Raridade:
        return self._raridade

    @abstractmethod
    def aplicar(self, partida: Partida) -> None:
        pass

class UpgradeEquipamento(Upgrade):

    def __init__(self, classe: type[Equipamento], existente: Equipamento | None=None) -> None:
        if existente is None:
            titulo, descricao = (f'{classe.NOME} (novo)', classe.DESCRICAO)
        else:
            titulo, descricao = (f'{classe.NOME} Nv {existente.nivel + 1}', existente.descricao_proximo_nivel())
        super().__init__(titulo, descricao, classe.RARIDADE)
        self._classe = classe
        self._existente = existente

    @property
    def classe(self) -> type[Equipamento]:
        return self._classe

    @property
    def novo(self) -> bool:
        return self._existente is None

    def aplicar(self, partida: Partida) -> None:
        jogador = partida.jogador
        if self._existente is not None:
            self._existente.subir_nivel()
        else:
            self._classe().equipar(jogador)
        jogador.recalcular_atributos()

class UpgradeReservaCura(Upgrade):

    def __init__(self) -> None:
        super().__init__('Frango assado', f'Recupera {config.CURA_RESERVA} de vida.', Raridade.COMUM)

    def aplicar(self, partida: Partida) -> None:
        partida.jogador.curar(config.CURA_RESERVA)

class UpgradeReservaMoedas(Upgrade):

    def __init__(self) -> None:
        super().__init__('Saco de moedas', f'+{config.MOEDAS_RESERVA} moedas.', Raridade.COMUM)

    def aplicar(self, partida: Partida) -> None:
        partida.ganhar_moedas(config.MOEDAS_RESERVA)
