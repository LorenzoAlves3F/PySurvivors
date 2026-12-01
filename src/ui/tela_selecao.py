import pygame
from src import config
from src.entidades.personagens import PERSONAGENS
from src.equipamentos.arma import Arma
from src.entidades.jogador import Jogador
from src.sistemas.dificuldade import Dificuldade
from src.ui.fontes import Texto, fonte, quebrar_linhas
TAMANHO_CARTA = (320, 360)
ESPACO_CARTAS = 32
TOPO_CARTAS = 210
MARGEM_CARTA = 20

class TelaSelecaoPersonagem:

    def __init__(self, armas_iniciais: dict[type[Jogador], type[Arma]]) -> None:
        self.liberados = set(PERSONAGENS)
        self._chaves = tuple(PERSONAGENS)
        self._selecionada = 0
        self._titulo = fonte(72).render('Escolha seu personagem', True, config.COR_XP)
        self._dificuldade = Texto(30, config.COR_TEXTO)
        self._instrucao = fonte(26).render('1-3 ou clique: iniciar  |  Setas esquerda/direita + Enter: escolher  |  ESC: menu', True, config.COR_TEXTO)
        largura, altura = TAMANHO_CARTA
        largura_total = len(self._chaves) * largura + (len(self._chaves) - 1) * ESPACO_CARTAS
        x = (config.LARGURA - largura_total) // 2
        self._cartas: list[tuple[pygame.Rect, pygame.Surface, pygame.Surface]] = []
        for indice, chave in enumerate(self._chaves):
            classe = PERSONAGENS[chave]
            retangulo = pygame.Rect(x + indice * (largura + ESPACO_CARTAS), TOPO_CARTAS, largura, altura)
            self._cartas.append((retangulo, self._criar_carta(indice, classe, armas_iniciais[classe], config.COR_CARTA), self._criar_carta(indice, classe, armas_iniciais[classe], config.COR_CARTA_DESTAQUE)))

    @property
    def personagem(self) -> str:
        return self._chaves[self._selecionada]

    def mostrar(self, personagem: str) -> None:
        self._selecionada = self._chaves.index(personagem)

    def mover(self, passo: int) -> None:
        self._selecionada = (self._selecionada + passo) % len(self._chaves)

    def selecionar(self, indice: int) -> None:
        self._selecionada = indice

    def selecionar_em(self, posicao: tuple[int, int]) -> bool:
        for indice, (retangulo, _, _) in enumerate(self._cartas):
            if retangulo.collidepoint(posicao):
                self.selecionar(indice)
                return True
        return False

    def desenhar(self, tela: pygame.Surface, dificuldade: Dificuldade) -> None:
        x = config.LARGURA // 2
        tela.blit(self._titulo, self._titulo.get_rect(center=(x, 100)))
        texto = self._dificuldade.superficie(f'Dificuldade: {dificuldade.nome}')
        tela.blit(texto, texto.get_rect(center=(x, 160)))
        for indice, (retangulo, normal, destaque) in enumerate(self._cartas):
            tela.blit(destaque if indice == self._selecionada else normal, retangulo)
            if indice == self._selecionada:
                pygame.draw.rect(tela, PERSONAGENS[self._chaves[indice]].COR, retangulo, 3, border_radius=12)
            chave = self._chaves[indice]
            if chave not in self.liberados:
                veu = pygame.Surface(retangulo.size, pygame.SRCALPHA)
                veu.fill((10, 12, 20, 220))
                tela.blit(veu, retangulo)
                meta = 'Sobreviva 5:00 em uma partida' if chave == 'cacador' else 'Some 500 abates no total'
                for j, linha in enumerate(('BLOQUEADO', meta)):
                    aviso = fonte(25).render(linha, True, config.COR_TEXTO)
                    tela.blit(aviso, aviso.get_rect(center=(retangulo.centerx, retangulo.centery + j * 35)))
        tela.blit(self._instrucao, self._instrucao.get_rect(center=(x, 635)))

    @staticmethod
    def _criar_carta(indice: int, classe: type[Jogador], arma: type[Arma], cor: config.Cor) -> pygame.Surface:
        largura, altura = TAMANHO_CARTA
        carta = pygame.Surface((largura, altura), pygame.SRCALPHA)
        pygame.draw.rect(carta, cor, carta.get_rect(), border_radius=12)
        titulo = fonte(36).render(f'[{indice + 1}] {classe.NOME}', True, classe.COR)
        carta.blit(titulo, titulo.get_rect(midtop=(largura // 2, 22)))
        retrato = classe.quadros_animacao()[0]
        carta.blit(retrato, retrato.get_rect(center=(largura // 2, 100)))
        atributos = classe.ATRIBUTOS_BASE
        linhas = [f'Vida: {atributos.vida_maxima:g}  |  Velocidade: {atributos.velocidade:g}']
        linhas += quebrar_linhas(f'Arma: {arma.NOME}', 26, largura - 2 * MARGEM_CARTA)
        y = 142
        for linha in linhas:
            texto = fonte(26).render(linha, True, config.COR_TEXTO)
            carta.blit(texto, (MARGEM_CARTA, y))
            y += 28
        y += 16
        for linha in quebrar_linhas(classe.DESCRICAO, 24, largura - 2 * MARGEM_CARTA):
            texto = fonte(24).render(linha, True, config.COR_TEXTO)
            carta.blit(texto, (MARGEM_CARTA, y))
            y += 26
        return carta
