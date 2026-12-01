import random
from src import config
from src.entidades.jogador import Jogador
from src.equipamentos import catalogo
from src.sistemas.upgrades import Upgrade, UpgradeEquipamento, UpgradeReservaCura, UpgradeReservaMoedas

class GerenciadorUpgrades:

    def __init__(self) -> None:
        self._rerrolagens = config.REROLAGENS

    @property
    def rerrolagens(self) -> int:
        return self._rerrolagens

    def sortear(self, jogador: Jogador) -> list[Upgrade]:
        candidatas = self._candidatas(jogador)
        if not candidatas:
            return [UpgradeReservaCura(), UpgradeReservaMoedas()]
        escolhidas: list[Upgrade] = []
        while candidatas and len(escolhidas) < config.OPCOES_LEVEL_UP:
            pesos = [self._peso(opcao, jogador.atributos.sorte) for opcao in candidatas]
            sorteada = random.choices(candidatas, weights=pesos, k=1)[0]
            candidatas.remove(sorteada)
            escolhidas.append(sorteada)
        return escolhidas

    def rerrolar(self, jogador: Jogador) -> list[Upgrade] | None:
        if self._rerrolagens <= 0:
            return None
        self._rerrolagens -= 1
        return self.sortear(jogador)

    def _candidatas(self, jogador: Jogador) -> list[Upgrade]:
        candidatas: list[Upgrade] = []
        grupos = ((jogador.armas, config.MAXIMO_ARMAS, catalogo.ARMAS), (jogador.itens, config.MAXIMO_ITENS, catalogo.ITENS))
        for equipados, espacos, disponiveis in grupos:
            candidatas += [UpgradeEquipamento(type(equipamento), equipamento) for equipamento in equipados if not equipamento.no_nivel_maximo]
            if len(equipados) < espacos:
                tem = {type(equipamento) for equipamento in equipados}
                candidatas += [UpgradeEquipamento(classe) for classe in disponiveis if classe not in tem]
        return candidatas

    @staticmethod
    def _peso(opcao: Upgrade, sorte: float) -> float:
        return opcao.raridade.peso * sorte ** opcao.raridade.expoente_sorte
