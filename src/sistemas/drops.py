import random
from pygame.math import Vector2
from src import config
from src.entidades.coletaveis import Coletavel, Frango, Gema, Ima, Moeda
from src.entidades.entidade import Entidade

def sortear_drops(pos: Vector2, sorte: float, alvo: Entidade) -> list[Coletavel]:
    drops: list[Coletavel] = [Gema(pos, alvo, _sortear_valor_gema(sorte))]
    for classe, chance in ((Moeda, config.CHANCE_MOEDA), (Frango, config.CHANCE_FRANGO), (Ima, config.CHANCE_IMA)):
        if random.random() < chance * sorte:
            drops.append(classe(_ponto_perto(pos), alvo))
    return drops

def _sortear_valor_gema(sorte: float) -> int:
    sorteio = random.random()
    if sorteio < config.CHANCE_GEMA_VERMELHA * sorte:
        return config.XP_GEMA_VERMELHA
    if sorteio < (config.CHANCE_GEMA_VERMELHA + config.CHANCE_GEMA_VERDE) * sorte:
        return config.XP_GEMA_VERDE
    return config.XP_GEMA_AZUL

def _ponto_perto(pos: Vector2) -> Vector2:
    return pos + Vector2(config.ESPALHAMENTO_DROPS, 0).rotate(random.uniform(0, 360))
