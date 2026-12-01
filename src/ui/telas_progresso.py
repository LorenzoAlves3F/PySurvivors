import pygame
from src import config
from src.dados.banco import LOJA
from src.ui.fontes import fonte
from src.ui.hud import formatar_tempo

def texto(tela, mensagem, pos, tamanho=28, cor=None):
    tela.blit(fonte(tamanho).render(mensagem, True, cor or config.COR_TEXTO), pos)

class TelasProgresso:

    def __init__(self, banco):
        self.banco = banco
        self.selecionada = 0
        self.mensagem = ''
        self.chaves = tuple(LOJA)
        self.retangulos = [pygame.Rect(70 + i // 6 * 580, 160 + i % 6 * 68, 550, 60) for i in range(len(self.chaves))]

    def comprar(self):
        self.mensagem = self.banco.comprar(self.chaves[self.selecionada])

    def selecionar_em(self, pos):
        for i, rect in enumerate(self.retangulos):
            if rect.collidepoint(pos):
                self.selecionada = i
                return True
        return False

    def desenhar(self, tela, loja):
        texto(tela, 'Loja permanente' if loja else 'Ranking de sobrevivência', (70, 55), 56, config.COR_XP)
        texto(tela, 'ESC: voltar ao menu  |  F2: ligar/desligar áudio', (70, 660), 24)
        if loja:
            texto(tela, f"Moedas: {self.banco.valor('moedas')}  |  Setas: escolher  |  Enter/clique: comprar", (70, 115), 26)
            niveis = self.banco.niveis()
            for i, chave in enumerate(self.chaves):
                nome, bonus, maximo = LOJA[chave]
                nivel = niveis.get(chave, 0)
                rect = self.retangulos[i]
                pygame.draw.rect(tela, config.COR_CARTA_DESTAQUE if i == self.selecionada else config.COR_CARTA, rect, border_radius=8)
                if i == self.selecionada:
                    pygame.draw.rect(tela, config.COR_XP, rect, 2, border_radius=8)
                preco = 'MÁXIMO' if nivel >= maximo else f'{15 * (nivel + 1)} moedas'
                texto(tela, f'{nome} {nivel}/{maximo}  ({bonus:+g}/nível)  |  {preco}', (rect.x + 12, rect.y + 18), 25)
            texto(tela, self.mensagem, (70, 595), 28, config.COR_XP)
        else:
            texto(tela, 'Ordem: maior tempo; desempate por abates.', (70, 118), 26)
            colunas = (70, 125, 350, 540, 720, 880, 1040)
            for x, nome in zip(colunas, ('#', 'Nome', 'Personagem', 'Dificuldade', 'Tempo', 'Abates', 'Nível')):
                texto(tela, nome, (x, 170), 27, config.COR_XP)
            linhas = self.banco.ranking()
            if not linhas:
                texto(tela, 'Nenhuma partida salva. Jogue para entrar no ranking!', (70, 240))
            for i, linha in enumerate(linhas):
                y = 218 + i * 38
                valores = (str(i + 1), linha['nome'], linha['personagem'].capitalize(), linha['dificuldade'], formatar_tempo(linha['tempo']), str(linha['abates']), str(linha['nivel']))
                for x, valor in zip(colunas, valores):
                    texto(tela, valor, (x, y), 26)
