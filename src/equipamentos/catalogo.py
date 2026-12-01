from src.equipamentos.chicote import Chicote
from src.equipamentos.arma import Arma
from src.equipamentos.aura_de_alho import AuraDeAlho
from src.equipamentos.faca import Faca
from src.equipamentos.itens_passivos import Bracadeira, Candelabro, Duplicador, Espinafre, ItemPassivo, Tomo
from src.equipamentos.varinha_magica import VarinhaMagica
ARMAS: tuple[type[Arma], ...] = (VarinhaMagica, Faca, AuraDeAlho, Chicote)
ITENS: tuple[type[ItemPassivo], ...] = (Espinafre, Tomo, Candelabro, Bracadeira, Duplicador)
