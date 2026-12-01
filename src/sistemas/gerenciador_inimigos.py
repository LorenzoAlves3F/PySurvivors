import random
import pygame
from pygame.math import Vector2
from src import config
from src.entidades.entidade import Entidade
from src.entidades.inimigo import Brutamontes, Inimigo, Morcego
from src.sistemas.dificuldade import Dificuldade

class GerenciadorInimigos:

    def __init__(self, jogador: Entidade, inimigos: pygame.sprite.AbstractGroup, *outros_grupos: pygame.sprite.AbstractGroup, dificuldade: Dificuldade=Dificuldade.MEDIO) -> None:
        self._jogador = jogador
        self._inimigos = inimigos
        self._grupos = (inimigos, *outros_grupos)
        self._tempo_desde_spawn = 0.0
        self._dificuldade = dificuldade

    def atualizar(self, dt: float, tempo: float) -> None:
        tempo = round(tempo, 9)
        self._tempo_desde_spawn += dt
        intervalo = config.INTERVALO_SPAWN / self._dificuldade.multiplicador_spawn
        while self._tempo_desde_spawn + 1e-09 >= intervalo:
            self._tempo_desde_spawn = max(self._tempo_desde_spawn - intervalo, 0.0)
            self._gerar_leva(tempo)
        self._reposicionar_distantes()
        self._separar_inimigos()

    def _gerar_leva(self, tempo: float) -> None:
        minutos = tempo / 60
        quantidade = int(config.INIMIGOS_POR_SPAWN + config.INIMIGOS_EXTRAS_POR_MINUTO * minutos)
        self._abrir_vagas_fora_da_tela(quantidade)
        vagas = config.MAXIMO_INIMIGOS - len(self._inimigos)
        tipos, pesos = ([Inimigo], [60])
        if tempo >= config.TEMPO_LIBERAR_MORCEGO:
            tipos.append(Morcego)
            pesos.append(30)
        if tempo >= config.TEMPO_LIBERAR_BRUTAMONTES:
            tipos.append(Brutamontes)
            pesos.append(10)
        for _ in range(min(quantidade, vagas)):
            tipo = random.choices(tipos, weights=pesos, k=1)[0]
            tipo(self._ponto_fora_da_tela(), self._jogador, *self._grupos, multiplicador_vida=self._dificuldade.multiplicador_vida * (1 + config.CRESCIMENTO_VIDA_INIMIGOS * minutos), multiplicador_velocidade=self._dificuldade.multiplicador_velocidade, multiplicador_dano=1 + config.CRESCIMENTO_DANO_INIMIGOS * minutos)

    def _abrir_vagas_fora_da_tela(self, quantidade: int) -> None:
        faltam = quantidade - (config.MAXIMO_INIMIGOS - len(self._inimigos))
        if faltam <= 0:
            return
        centro = self._jogador.pos
        fora_da_tela = []
        for inimigo in self._inimigos:
            if type(inimigo).__name__ == 'Chefe':
                continue
            distancia = inimigo.pos - centro
            if abs(distancia.x) > config.LARGURA / 2 + inimigo.radius or abs(distancia.y) > config.ALTURA / 2 + inimigo.radius:
                fora_da_tela.append(inimigo)
        fora_da_tela.sort(key=lambda inimigo: inimigo.pos.distance_squared_to(centro), reverse=True)
        for inimigo in fora_da_tela[:faltam]:
            inimigo.kill()

    def _ponto_fora_da_tela(self) -> Vector2:
        deslocamento = Vector2(config.DISTANCIA_SPAWN, 0).rotate(random.uniform(0, 360))
        return self._jogador.pos + deslocamento

    def _reposicionar_distantes(self) -> None:
        centro = self._jogador.pos
        limite = config.DISTANCIA_MAXIMA_INIMIGO ** 2
        for inimigo in self._inimigos:
            if inimigo.pos.distance_squared_to(centro) > limite:
                inimigo.posicionar(self._ponto_fora_da_tela())

    def _separar_inimigos(self) -> None:
        inimigos = self._inimigos.sprites()
        if not inimigos:
            return
        posicoes = [inimigo.pos for inimigo in inimigos]
        centro_jogador = self._jogador.pos
        tamanho = max(config.TAMANHO_CELULA_INIMIGOS, 2 * max((i.radius for i in inimigos)))
        for _ in range(config.PASSAGENS_SEPARACAO):
            grade: dict[tuple[int, int], list[int]] = {}
            celulas = [(int(pos.x // tamanho), int(pos.y // tamanho)) for pos in posicoes]
            for indice, celula in enumerate(celulas):
                grade.setdefault(celula, []).append(indice)
            for indice, inimigo in enumerate(inimigos):
                cx, cy = celulas[indice]
                for x in range(cx - 1, cx + 2):
                    for y in range(cy - 1, cy + 2):
                        for outro in grade.get((x, y), ()):
                            if outro <= indice:
                                continue
                            diferenca = posicoes[indice] - posicoes[outro]
                            alcance = inimigo.radius + inimigos[outro].radius
                            distancia_quadrada = diferenca.length_squared()
                            if distancia_quadrada >= alcance * alcance:
                                continue
                            if distancia_quadrada == 0:
                                direcao = Vector2(1, 0).rotate((indice + outro) % 8 * 45)
                                distancia = 0.0
                            else:
                                distancia = distancia_quadrada ** 0.5
                                direcao = diferenca / distancia
                            correcao = direcao * ((alcance - distancia) / 2)
                            posicoes[indice] += correcao
                            posicoes[outro] -= correcao
            for indice, inimigo in enumerate(inimigos):
                direcao = posicoes[indice] - centro_jogador
                alcance = inimigo.radius + self._jogador.radius - config.FOLGA_CONTATO
                distancia_quadrada = direcao.length_squared()
                if getattr(inimigo, 'estado', '') == 'investindo':
                    continue
                if distancia_quadrada < alcance * alcance:
                    if distancia_quadrada == 0:
                        direcao = Vector2(1, 0).rotate(indice % 8 * 45)
                    else:
                        direcao = direcao.normalize()
                    posicoes[indice] = centro_jogador + direcao * alcance
        for inimigo, posicao in zip(inimigos, posicoes):
            inimigo.posicionar(posicao)
