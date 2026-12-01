from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from src.equipamentos.raridade import Raridade
if TYPE_CHECKING:
    from src.entidades.jogador import Jogador

class Equipamento(ABC):
    NOME = 'Equipamento'
    DESCRICAO = ''
    RARIDADE = Raridade.COMUM

    def __init__(self) -> None:
        self._nivel = 1

    @property
    def nivel(self) -> int:
        return self._nivel

    @property
    @abstractmethod
    def nivel_maximo(self) -> int:
        pass

    @property
    def no_nivel_maximo(self) -> bool:
        return self._nivel >= self.nivel_maximo

    @abstractmethod
    def descricao_proximo_nivel(self) -> str:
        pass

    @abstractmethod
    def equipar(self, jogador: Jogador) -> bool:
        pass

    def subir_nivel(self) -> None:
        if self.no_nivel_maximo:
            raise ValueError(f'{self.NOME} já está no nível máximo ({self.nivel_maximo})')
        self._nivel += 1
