from __future__ import annotations
from enum import Enum

class Dificuldade(Enum):
    FACIL = ('Fácil', 0.85, 0.75, 0.75)
    MEDIO = ('Médio', 1.0, 1.0, 1.0)
    DIFICIL = ('Difícil', 1.15, 1.4, 1.35)

    def __init__(self, nome: str, velocidade: float, vida: float, spawn: float) -> None:
        self.nome = nome
        self.multiplicador_velocidade = velocidade
        self.multiplicador_vida = vida
        self.multiplicador_spawn = spawn

    def alternar(self, passo: int=1) -> Dificuldade:
        dificuldades = list(type(self))
        return dificuldades[(dificuldades.index(self) + passo) % len(dificuldades)]
