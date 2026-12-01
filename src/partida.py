import heapq
import logging
import random
import pygame
from pygame.math import Vector2
from src import config
from src.entidades.coletaveis import Coletavel, Gema, Moeda
from src.entidades.chefe import Chefe
from src.ui.fontes import fonte
from src.entidades.entidade import Entidade
from src.entidades.inimigo import Inimigo
from src.entidades.jogador import Jogador
from src.entidades.numero_dano import NumeroDano
from src.entidades.personagens import Cacador, Guardiao, Mago
from src.entidades.projetil import Projetil
from src.equipamentos.arma import Arma
from src.equipamentos.aura_de_alho import AuraDeAlho
from src.equipamentos.faca import Faca
from src.equipamentos.varinha_magica import VarinhaMagica
from src.sistemas.camera import GrupoCamera
from src.sistemas.fases import GerenciadorFases
from src.sistemas.dificuldade import Dificuldade
from src.sistemas.drops import sortear_drops
from src.sistemas.gerenciador_inimigos import GerenciadorInimigos
from src.sistemas.gerenciador_upgrades import GerenciadorUpgrades
from src.sistemas.upgrades import Upgrade
ARMAS_INICIAIS: dict[type[Jogador], type[Arma]] = {Mago: VarinhaMagica, Cacador: Faca, Guardiao: AuraDeAlho}

class Partida:

    def __init__(self, classe_jogador: type[Jogador], bonus_loja: dict[str, float], dificuldade: Dificuldade=Dificuldade.MEDIO) -> None:
        self.fases = GerenciadorFases()
        self.runas = pygame.sprite.Group()
        self.audio = None
        self.chefe = None
        self._proximo_chefe = config.INTERVALO_CHEFE
        self._aviso_chefe = 0.0
        self._dificuldade = dificuldade
        self._camera = GrupoCamera()
        self._inimigos: pygame.sprite.Group = pygame.sprite.Group()
        self._projeteis: pygame.sprite.Group = pygame.sprite.Group()
        self._coletaveis: pygame.sprite.Group = pygame.sprite.Group()
        self._gemas: pygame.sprite.Group = pygame.sprite.Group()
        self._jogador = classe_jogador((0, 0), bonus_loja, self._camera)
        self._jogador.adicionar_arma(ARMAS_INICIAIS[classe_jogador]())
        self._gerenciador_inimigos = GerenciadorInimigos(self._jogador, self._inimigos, self._camera, dificuldade=dificuldade)
        self._gerenciador_upgrades = GerenciadorUpgrades()
        self._tempo = 0.0
        self._abates = 0
        self._moedas = 0.0
        logging.info('Partida iniciada: personagem=%s dificuldade=%s fase=Bosque', classe_jogador.NOME, dificuldade.nome)
        self._level_ups_pendentes = 0

    @property
    def dificuldade(self) -> Dificuldade:
        return self._dificuldade

    @property
    def jogador(self) -> Jogador:
        return self._jogador

    @property
    def inimigos(self) -> pygame.sprite.Group:
        return self._inimigos

    @property
    def projeteis(self) -> pygame.sprite.Group:
        return self._projeteis

    @property
    def tempo(self) -> float:
        return self._tempo

    @property
    def abates(self) -> int:
        return self._abates

    @property
    def moedas(self) -> int:
        return int(self._moedas)

    @property
    def coletaveis(self) -> pygame.sprite.Group:
        return self._coletaveis

    @property
    def gemas(self) -> pygame.sprite.Group:
        return self._gemas

    @property
    def level_ups_pendentes(self) -> int:
        return self._level_ups_pendentes

    @property
    def rerrolagens(self) -> int:
        return self._gerenciador_upgrades.rerrolagens

    def sortear_upgrades(self) -> list[Upgrade]:
        return self._gerenciador_upgrades.sortear(self._jogador)

    def rerrolar_upgrades(self) -> list[Upgrade] | None:
        return self._gerenciador_upgrades.rerrolar(self._jogador)

    def aplicar_upgrade(self, upgrade: Upgrade) -> None:
        upgrade.aplicar(self)
        self._level_ups_pendentes = max(self._level_ups_pendentes - 1, 0)

    def forcar_level_up(self) -> None:
        falta = self._jogador.xp_para_proximo_nivel - self._jogador.xp
        self._level_ups_pendentes += self._jogador.ganhar_xp(falta, com_crescimento=False)

    def atualizar(self, dt: float) -> None:
        self._tempo += dt
        self.fases.atualizar(dt, self)
        self._camera.update(dt)
        self._gerenciador_inimigos.atualizar(dt, self._tempo)
        self._atualizar_chefe(dt)
        for arma in self._jogador.armas:
            arma.atualizar(dt, self)
        self._colidir_projeteis_inimigos()
        self._colidir_jogador_inimigos()
        self._atrair_coletaveis()
        self._coletar()

    def som(self, nome):
        if self.audio:
            self.audio.tocar(nome)

    def _atualizar_chefe(self, dt):
        self._aviso_chefe = max(0, self._aviso_chefe - dt)
        if self.chefe is not None and (not self.chefe.vivo):
            self.chefe = None
        if self._tempo + 1e-09 >= self._proximo_chefe and self.chefe is None:
            if len(self._inimigos) >= config.MAXIMO_INIMIGOS:
                self._gerenciador_inimigos._abrir_vagas_fora_da_tela(1)
            if len(self._inimigos) >= config.MAXIMO_INIMIGOS:
                return
            minutos = self._tempo / 60
            self.chefe = Chefe(self._gerenciador_inimigos._ponto_fora_da_tela(), self.jogador, self._inimigos, self._camera, multiplicador_vida=self.dificuldade.multiplicador_vida * (1 + config.CRESCIMENTO_VIDA_INIMIGOS * minutos), multiplicador_velocidade=self.dificuldade.multiplicador_velocidade, multiplicador_dano=1 + config.CRESCIMENTO_DANO_INIMIGOS * minutos)
            self._proximo_chefe = (int((self._tempo + 1e-09) / config.INTERVALO_CHEFE) + 1) * config.INTERVALO_CHEFE
            self._aviso_chefe = 3
            self.som('chefe')
            logging.info('Chefe apareceu: tempo=%.2f', self.tempo)

    def ganhar_xp(self, quantidade: float) -> None:
        self._level_ups_pendentes += self._jogador.ganhar_xp(quantidade)

    def ganhar_moedas(self, quantidade: float) -> None:
        self._moedas += quantidade * self._jogador.atributos.ganancia

    def adicionar_coletavel(self, coletavel: Coletavel) -> None:
        coletavel.add(self._camera, self._coletaveis)
        if isinstance(coletavel, Gema):
            coletavel.add(self._gemas)

    def adicionar_projetil(self, projetil: Projetil) -> None:
        projetil.add(self._camera, self._projeteis)
        self.som('tiro')

    def adicionar_efeito(self, efeito: Entidade) -> None:
        efeito.add(self._camera)

    def inimigos_mais_proximos(self, origem: Vector2, quantidade: int) -> list[Inimigo]:
        return heapq.nsmallest(quantidade, self._inimigos, key=lambda inimigo: inimigo.pos.distance_squared_to(origem))

    def causar_dano(self, alvo: Inimigo, dano: float, direcao: Vector2 | None=None, empurrao: float=0.0) -> None:
        if not alvo.vivo:
            return
        self.som('acerto')
        sorte = self._jogador.atributos.sorte
        critico = random.random() < config.CHANCE_CRITICO * sorte
        if critico:
            dano *= config.MULTIPLICADOR_CRITICO
        self.adicionar_efeito(NumeroDano(alvo.pos - Vector2(0, alvo.radius), dano, critico))
        if alvo.receber_dano(dano):
            self._abates += 1
            if isinstance(alvo, Chefe):
                for i in range(4):
                    self.adicionar_coletavel(Gema(alvo.pos + Vector2(24, 0).rotate(i * 90), self.jogador, config.XP_GEMA_VERMELHA))
                for i in range(10):
                    self.adicionar_coletavel(Moeda(alvo.pos + Vector2(40, 0).rotate(i * 36), self.jogador))
            else:
                for drop in sortear_drops(alvo.pos, sorte, self._jogador):
                    self.adicionar_coletavel(drop)
            alvo.kill()
        elif direcao is not None:
            alvo.empurrar(direcao, empurrao)

    def _colidir_projeteis_inimigos(self) -> None:
        colisoes = pygame.sprite.groupcollide(self._projeteis, self._inimigos, False, False, pygame.sprite.collide_circle)
        for projetil, atingidos in colisoes.items():
            for inimigo in atingidos:
                if not inimigo.vivo or not projetil.pode_atingir(inimigo):
                    continue
                projetil.registrar_acerto(inimigo)
                self.causar_dano(inimigo, projetil.dano, projetil.direcao, projetil.empurrao)

    def _colidir_jogador_inimigos(self) -> None:
        if self._jogador.invencivel:
            return
        encostaram = pygame.sprite.spritecollide(self._jogador, self._inimigos, False, pygame.sprite.collide_circle)
        if encostaram:
            self.som('dano')
            self._jogador.receber_dano(max((inimigo.dano for inimigo in encostaram)))

    def _atrair_coletaveis(self) -> None:
        centro = self._jogador.pos
        raio_ao_quadrado = self._jogador.atributos.raio_coleta ** 2
        for coletavel in self._coletaveis:
            if coletavel.ATRAI_NO_RAIO_DE_COLETA and (not coletavel.atraido) and (coletavel.pos.distance_squared_to(centro) <= raio_ao_quadrado):
                coletavel.atrair()

    def _coletar(self) -> None:
        for coletavel in pygame.sprite.spritecollide(self._jogador, self._coletaveis, False, pygame.sprite.collide_circle):
            self.som('coleta')
            coletavel.coletar(self)
            coletavel.kill()

    def desenhar(self, tela: pygame.Surface, mostrar_hitboxes: bool) -> None:
        self._camera.desenhar(tela, self._jogador, mostrar_hitboxes)
        if self.chefe and self.chefe.vivo:
            barra = pygame.Rect(config.LARGURA // 2 - 240, config.ALTURA - 44, 480, 18)
            pygame.draw.rect(tela, (40, 25, 45), barra)
            pygame.draw.rect(tela, (195, 75, 180), (barra.x, barra.y, round(barra.width * self.chefe.vida / self.chefe.vida_maxima), barra.height))
            rotulo = fonte(24).render('CHEFE', True, config.COR_TEXTO)
            tela.blit(rotulo, rotulo.get_rect(midbottom=(barra.centerx, barra.top - 4)))
        if self._aviso_chefe > 0:
            aviso = fonte(48).render('UM CHEFE SE APROXIMA!', True, (255, 215, 100))
            tela.blit(aviso, aviso.get_rect(center=(config.LARGURA // 2, 170)))
        if self.fases.aviso > 0:
            painel = pygame.Surface((860, 80), pygame.SRCALPHA)
            painel.fill((15, 20, 25, 235))
            tela.blit(painel, (config.LARGURA // 2 - 430, 210))
            for mensagem, tamanho, y in ((self.fases.atual.NOME, 34, 225), (self.fases.atual.OBJETIVO, 26, 263)):
                texto = fonte(tamanho).render(mensagem, True, config.COR_TEXTO)
                tela.blit(texto, texto.get_rect(center=(config.LARGURA // 2, y)))
        if mostrar_hitboxes:
            pygame.draw.circle(tela, config.COR_RAIO_COLETA, config.CENTRO, self._jogador.atributos.raio_coleta, 1)
