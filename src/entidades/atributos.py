from __future__ import annotations
from dataclasses import dataclass, fields, replace

@dataclass(frozen=True)
class Atributos:
    vida_maxima: float = 100.0
    velocidade: float = 200.0
    raio_coleta: float = 70.0
    armadura: float = 0.0
    regeneracao: float = 0.0
    dano: float = 1.0
    recarga: float = 1.0
    area: float = 1.0
    velocidade_projetil: float = 1.0
    duracao: float = 1.0
    quantidade: int = 0
    sorte: float = 1.0
    crescimento: float = 1.0
    ganancia: float = 1.0
    reviver: int = 0

    def com_bonus(self, nome: str, valor: float) -> Atributos:
        if nome not in _NOMES:
            raise KeyError(f'Atributo desconhecido: {nome!r}')
        return replace(self, **{nome: getattr(self, nome) + valor})
_NOMES = frozenset((campo.name for campo in fields(Atributos)))
