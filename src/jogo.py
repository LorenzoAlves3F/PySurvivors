from enum import Enum, auto
import logging
import pygame
from src import config
from src.dados.banco import BancoDados
from src.sistemas.audio import Audio
from src.ui.telas_progresso import TelasProgresso, texto
from src.entidades.personagens import PERSONAGENS
from src.partida import ARMAS_INICIAIS, Partida
from src.sistemas.dificuldade import Dificuldade
from src.ui.fontes import Texto, fonte
from src.ui.hud import GerenciadorUI
from src.ui.tela_game_over import TelaGameOver
from src.ui.tela_level_up import TelaLevelUp
from src.ui.tela_menu import TelaMenu
from src.ui.tela_pausa import TelaPausa
from src.ui.tela_selecao import TelaSelecaoPersonagem
TECLAS_OPCOES = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}

class Estado(Enum):
    RANKING = auto()
    LOJA = auto()
    MENU = auto()
    SELECAO_PERSONAGEM = auto()
    JOGANDO = auto()
    PAUSA = auto()
    LEVEL_UP = auto()
    GAME_OVER = auto()

class Jogo:

    def __init__(self, personagem: str | None=None, dificuldade: Dificuldade=Dificuldade.MEDIO) -> None:
        pygame.init()
        self._tela = pygame.display.set_mode((config.LARGURA, config.ALTURA))
        pygame.display.set_caption(config.TITULO)
        self._relogio = pygame.time.Clock()
        self._personagem = personagem if personagem is not None else config.PERSONAGEM_INICIAL
        self.banco = BancoDados()
        self.audio = Audio()
        self._progresso = TelasProgresso(self.banco)
        self._digitando_nome = False
        self._nome = ''
        self._resultado = ''
        self._novos = ''
        self._salvou = False
        self._dificuldade = dificuldade
        if personagem is None:
            try:
                self._dificuldade = Dificuldade[self.banco.valor('dificuldade', 'MEDIO')]
            except KeyError:
                pass
        self._partida: Partida | None = self._nova_partida() if personagem is not None else None
        self._estado = Estado.JOGANDO if personagem is not None else Estado.MENU
        self._rodando = True
        self._ui = GerenciadorUI()
        self._tela_game_over = TelaGameOver()
        self._tela_level_up = TelaLevelUp()
        self._tela_menu = TelaMenu()
        self._tela_pausa = TelaPausa()
        self._tela_selecao = TelaSelecaoPersonagem(ARMAS_INICIAIS)
        self._mostrar_hitboxes = False
        self._texto_fps = Texto(22, config.COR_TEXTO)
        self._aviso_invencivel = fonte(22).render('Invencível (I)', True, config.COR_AVISO_DEBUG)

    @property
    def estado(self) -> Estado:
        return self._estado

    @property
    def rodando(self) -> bool:
        return self._rodando

    @property
    def dificuldade(self) -> Dificuldade:
        return self._dificuldade

    @property
    def partida(self) -> Partida | None:
        return self._partida

    def executar(self) -> None:
        while self._rodando:
            dt = min(self._relogio.tick(config.FPS) / 1000, config.DT_MAXIMO)
            self.passo(dt)
        self.banco.fechar()
        pygame.quit()

    def passo(self, dt: float) -> None:
        for evento in pygame.event.get():
            self._tratar_evento(evento)
            if not self._rodando:
                return
        if self._estado is Estado.JOGANDO:
            assert self._partida is not None
            self._partida.atualizar(dt)
            if not self._partida.jogador.vivo:
                logging.info('Game Over: tempo=%.2f abates=%d fase=%s', self._partida.tempo, self._partida.abates, self._partida.fases.atual.NOME)
                self._estado = Estado.GAME_OVER
                self._digitando_nome = True
                self._nome = ''
                self._resultado = ''
                self._novos = ''
                pygame.key.start_text_input()
                self.audio.tocar('game_over')
            elif self._partida.level_ups_pendentes > 0:
                self._abrir_level_up()
        self.audio.volume(self._estado is not Estado.JOGANDO)
        self._desenhar()

    def _nova_partida(self) -> Partida:
        bonus_loja = self.banco.bonus()
        if config.DEBUG:
            for chave, valor in config.BONUS_LOJA_TESTE.items():
                bonus_loja[chave] = bonus_loja.get(chave, 0) + valor
        partida = Partida(PERSONAGENS[self._personagem], bonus_loja, self._dificuldade)
        partida.audio = self.audio
        return partida

    def _reiniciar(self) -> None:
        self._salvou = False
        self._digitando_nome = False
        pygame.key.stop_text_input()
        self._partida = self._nova_partida()
        self._estado = Estado.JOGANDO

    def _voltar_menu(self) -> None:
        if self._partida is not None and self._estado is not Estado.GAME_OVER:
            logging.info('Partida abandonada: tempo=%.2f', self._partida.tempo)
        self._partida = None
        self._tela_level_up.mostrar([])
        self._estado = Estado.MENU

    def _confirmar_menu(self) -> None:
        if self._tela_menu.acao == 'iniciar':
            self._tela_selecao.liberados = set(PERSONAGENS) if config.DEBUG else self.banco.liberados()
            self._tela_selecao.mostrar(self._personagem)
            self._estado = Estado.SELECAO_PERSONAGEM
        elif self._tela_menu.acao == 'dificuldade':
            self._dificuldade = self._dificuldade.alternar()
            self.banco.definir('dificuldade', self._dificuldade.name)
        elif self._tela_menu.acao == 'ranking':
            self._estado = Estado.RANKING
        elif self._tela_menu.acao == 'loja':
            self._estado = Estado.LOJA
        elif self._tela_menu.acao == 'sair':
            self._rodando = False

    def _confirmar_personagem(self) -> None:
        if self._tela_selecao.personagem not in self._tela_selecao.liberados:
            return
        self._personagem = self._tela_selecao.personagem
        self._reiniciar()

    def _abrir_level_up(self) -> None:
        assert self._partida is not None
        self.audio.tocar('level_up')
        self._estado = Estado.LEVEL_UP
        self._tela_level_up.mostrar(self._partida.sortear_upgrades())

    def _escolher_upgrade(self, indice: int) -> None:
        assert self._partida is not None
        opcoes = self._tela_level_up.opcoes
        if indice >= len(opcoes):
            return
        self._partida.aplicar_upgrade(opcoes[indice])
        if self._partida.level_ups_pendentes > 0:
            self._tela_level_up.mostrar(self._partida.sortear_upgrades())
        else:
            self._estado = Estado.JOGANDO

    def _rerrolar_upgrades(self) -> None:
        assert self._partida is not None
        novas = self._partida.rerrolar_upgrades()
        if novas is not None:
            self._tela_level_up.mostrar(novas)

    def _salvar_resultado(self):
        if self._salvou:
            return
        p = self._partida
        posicao, novos = self.banco.salvar_partida(self._nome.strip() or 'Jogador', self._personagem, p.dificuldade.nome, p.tempo, p.abates, p.jogador.nivel, p.moedas)
        self._salvou = True
        self._digitando_nome = False
        pygame.key.stop_text_input()
        self._resultado = f'{posicao}º lugar no ranking' if posicao else 'Não foi possível salvar esta partida.'
        self._novos = '  '.join(('Personagem liberado: ' + PERSONAGENS[n].NOME + '!' for n in novos))

    def _tratar_evento(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.WINDOWFOCUSLOST and self._estado is Estado.JOGANDO:
            self._estado = Estado.PAUSA
            return
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_F2:
            self.audio.alternar()
            return
        if self._estado is Estado.GAME_OVER and self._digitando_nome:
            if evento.type == pygame.TEXTINPUT:
                self._nome = (self._nome + ''.join((c for c in evento.text if c.isalnum() or c == ' ')))[:12]
            elif evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._salvar_resultado()
                elif evento.key == pygame.K_BACKSPACE:
                    self._nome = self._nome[:-1]
            if evento.type != pygame.QUIT:
                return
        if self._estado in (Estado.LOJA, Estado.RANKING):
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self._voltar_menu()
                elif self._estado is Estado.LOJA:
                    if evento.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                        passo = {pygame.K_UP: -1, pygame.K_DOWN: 1, pygame.K_LEFT: -6, pygame.K_RIGHT: 6}[evento.key]
                        self._progresso.selecionada = (self._progresso.selecionada + passo) % len(self._progresso.chaves)
                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self._progresso.comprar()
            elif self._estado is Estado.LOJA and evento.type == pygame.MOUSEMOTION:
                self._progresso.selecionar_em(evento.pos)
            elif self._estado is Estado.LOJA and evento.type == pygame.MOUSEBUTTONDOWN and (evento.button == 1):
                if self._progresso.selecionar_em(evento.pos):
                    self._progresso.comprar()
            if evento.type != pygame.QUIT:
                return
        if evento.type == pygame.QUIT:
            if self._estado is Estado.GAME_OVER and self._digitando_nome:
                self._salvar_resultado()
            self._rodando = False
        elif evento.type == pygame.KEYDOWN:
            if self._estado is Estado.MENU:
                self._tratar_tecla_menu(evento.key)
            elif self._estado is Estado.SELECAO_PERSONAGEM:
                self._tratar_tecla_selecao(evento.key)
            elif self._estado is Estado.JOGANDO and evento.key == pygame.K_ESCAPE:
                self._estado = Estado.PAUSA
            elif self._estado is Estado.PAUSA:
                if evento.key == pygame.K_ESCAPE:
                    self._estado = Estado.JOGANDO
                elif evento.key == pygame.K_m:
                    self._voltar_menu()
            elif self._estado is Estado.GAME_OVER:
                if evento.key == pygame.K_r:
                    self._reiniciar()
                elif evento.key == pygame.K_m:
                    self._voltar_menu()
            elif self._estado is Estado.LEVEL_UP:
                self._tratar_tecla_level_up(evento.key)
            if config.DEBUG and self._estado in (Estado.JOGANDO, Estado.LEVEL_UP, Estado.PAUSA):
                self._tratar_tecla_debug(evento.key)
        elif evento.type == pygame.MOUSEMOTION:
            if self._estado is Estado.MENU:
                self._tela_menu.selecionar_em(evento.pos)
            elif self._estado is Estado.SELECAO_PERSONAGEM:
                self._tela_selecao.selecionar_em(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self._estado is Estado.MENU:
                if self._tela_menu.selecionar_em(evento.pos):
                    self._confirmar_menu()
            elif self._estado is Estado.SELECAO_PERSONAGEM:
                if self._tela_selecao.selecionar_em(evento.pos):
                    self._confirmar_personagem()
            elif self._estado is Estado.LEVEL_UP:
                indice = self._tela_level_up.opcao_em(evento.pos)
                if indice is not None:
                    self._escolher_upgrade(indice)

    def _tratar_tecla_menu(self, tecla: int) -> None:
        if tecla in (pygame.K_w, pygame.K_UP):
            self._tela_menu.mover(-1)
        elif tecla in (pygame.K_s, pygame.K_DOWN):
            self._tela_menu.mover(1)
        elif tecla in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
            self._confirmar_menu()
        elif tecla in (pygame.K_LEFT, pygame.K_RIGHT) and self._tela_menu.acao == 'dificuldade':
            self._dificuldade = self._dificuldade.alternar(-1 if tecla == pygame.K_LEFT else 1)
            self.banco.definir('dificuldade', self._dificuldade.name)

    def _tratar_tecla_selecao(self, tecla: int) -> None:
        if tecla == pygame.K_ESCAPE:
            self._voltar_menu()
        elif tecla in TECLAS_OPCOES:
            self._tela_selecao.selecionar(TECLAS_OPCOES[tecla])
            self._confirmar_personagem()
        elif tecla in (pygame.K_LEFT, pygame.K_RIGHT):
            self._tela_selecao.mover(-1 if tecla == pygame.K_LEFT else 1)
        elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._confirmar_personagem()

    def _tratar_tecla_level_up(self, tecla: int) -> None:
        if tecla in TECLAS_OPCOES:
            self._escolher_upgrade(TECLAS_OPCOES[tecla])
        elif tecla == pygame.K_r:
            self._rerrolar_upgrades()

    def _tratar_tecla_debug(self, tecla: int) -> None:
        assert self._partida is not None
        if tecla == pygame.K_F12:
            raise RuntimeError('Erro de demonstração do logging (F12)')
        if tecla == pygame.K_h:
            self._mostrar_hitboxes = not self._mostrar_hitboxes
        elif tecla == pygame.K_i:
            self._partida.jogador.alternar_invencivel_teste()
        elif tecla == pygame.K_l and self._estado in (Estado.JOGANDO, Estado.LEVEL_UP):
            self._partida.forcar_level_up()

    def _desenhar(self) -> None:
        self._tela.fill(config.COR_FUNDO)
        if self._estado in (Estado.RANKING, Estado.LOJA):
            self._progresso.desenhar(self._tela, self._estado is Estado.LOJA)
            self._desenhar_aviso()
            pygame.display.flip()
            return
        if self._estado is Estado.MENU:
            self._tela_menu.desenhar(self._tela, self._dificuldade)
            self._desenhar_aviso()
            pygame.display.flip()
            return
        if self._estado is Estado.SELECAO_PERSONAGEM:
            self._tela_selecao.desenhar(self._tela, self._dificuldade)
            pygame.display.flip()
            return
        assert self._partida is not None
        self._partida.desenhar(self._tela, self._mostrar_hitboxes)
        self._ui.desenhar(self._tela, self._partida)
        if self._estado is Estado.PAUSA:
            self._tela_pausa.desenhar(self._tela)
        elif self._estado is Estado.LEVEL_UP:
            self._tela_level_up.desenhar(self._tela, self._partida)
        elif self._estado is Estado.GAME_OVER:
            self._tela_game_over.desenhar(self._tela, self._partida)
            pygame.draw.rect(self._tela, config.COR_FUNDO, (100, 465, config.LARGURA - 200, 180), border_radius=12)
            if self._digitando_nome:
                texto(self._tela, 'Digite seu nome (até 12 caracteres):', (240, 485), 32)
                texto(self._tela, (self._nome or '_') + '  |  Enter: salvar', (240, 530), 36, config.COR_XP)
            else:
                texto(self._tela, self._resultado, (240, 485), 30, config.COR_XP)
                texto(self._tela, self._novos, (140, 530), 26)
                texto(self._tela, 'R: jogar de novo  |  M: menu', (240, 585), 30)
        self._desenhar_aviso()
        if config.DEBUG:
            self._desenhar_debug()
        pygame.display.flip()

    def _desenhar_aviso(self):
        if self.banco.aviso:
            texto(self._tela, self.banco.aviso, (20, config.ALTURA - 25), 23, (255, 180, 100))

    def _desenhar_debug(self) -> None:
        assert self._partida is not None
        texto_fps = self._texto_fps.superficie(f'FPS: {round(self._relogio.get_fps())}')
        posicao_fps = texto_fps.get_rect(bottomright=(config.LARGURA - 10, config.ALTURA - 10))
        self._tela.blit(texto_fps, posicao_fps)
        if self._partida.jogador.invencivel_teste:
            self._tela.blit(self._aviso_invencivel, self._aviso_invencivel.get_rect(bottomright=(config.LARGURA - 10, posicao_fps.top - 6)))
