from enum import Enum
from src.config import Cor

class Raridade(Enum):
    COMUM = ('Comum', 100, 0, (200, 200, 210))
    RARA = ('Rara', 35, 1, (80, 160, 255))
    EPICA = ('Épica', 12, 2, (190, 90, 255))

    def __init__(self, nome: str, peso: int, expoente_sorte: int, cor: Cor) -> None:
        self.nome = nome
        self.peso = peso
        self.expoente_sorte = expoente_sorte
        self.cor = cor
