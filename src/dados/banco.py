from datetime import datetime
from pathlib import Path
import logging
import sqlite3
LOJA = {'vida_maxima': ('Vida', 10, 5), 'velocidade': ('Velocidade', 10, 5), 'dano': ('Dano', 0.05, 5), 'recarga': ('Recarga', -0.03, 5), 'raio_coleta': ('Coleta', 15, 5), 'armadura': ('Armadura', 1, 5), 'regeneracao': ('Regeneração', 0.2, 5), 'sorte': ('Sorte', 0.1, 5), 'crescimento': ('Experiência', 0.1, 5), 'ganancia': ('Ganância', 0.1, 5), 'reviver': ('Reviver', 1, 1)}

class BancoDados:

    def __init__(self, caminho=None):
        self.aviso = ''
        self.conexao = None
        try:
            self.conexao = sqlite3.connect(str(caminho or Path(__file__).resolve().parents[2] / 'pysurvivors.db'))
            self.conexao.row_factory = sqlite3.Row
            self.conexao.executescript('\n                CREATE TABLE IF NOT EXISTS ranking(id INTEGER PRIMARY KEY AUTOINCREMENT,\n                    nome TEXT, personagem TEXT, dificuldade TEXT, tempo REAL, abates INTEGER, nivel INTEGER, data TEXT);\n                CREATE TABLE IF NOT EXISTS progresso(chave TEXT PRIMARY KEY, valor TEXT);\n                CREATE TABLE IF NOT EXISTS loja(atributo TEXT PRIMARY KEY, nivel INTEGER);\n                CREATE TABLE IF NOT EXISTS desbloqueios(personagem TEXT PRIMARY KEY);\n            ')
            self.conexao.commit()
        except sqlite3.Error:
            self._falha()

    def _falha(self):
        logging.exception('Falha no banco de dados')
        self.aviso = 'Falha no banco: progresso não salvo. Consulte error.log.'

    def valor(self, chave, padrao='0'):
        try:
            if self.conexao:
                linha = self.conexao.execute('SELECT valor FROM progresso WHERE chave=?', (chave,)).fetchone()
                return linha[0] if linha else padrao
        except sqlite3.Error:
            self._falha()
        return padrao

    def definir(self, chave, valor):
        try:
            if self.conexao:
                with self.conexao:
                    self.conexao.execute('INSERT OR REPLACE INTO progresso VALUES (?,?)', (chave, str(valor)))
        except sqlite3.Error:
            self._falha()

    def niveis(self):
        try:
            if self.conexao:
                return dict(self.conexao.execute('SELECT atributo,nivel FROM loja'))
        except sqlite3.Error:
            self._falha()
        return {}

    def bonus(self):
        return {chave: LOJA[chave][1] * nivel for chave, nivel in self.niveis().items() if chave in LOJA}

    def liberados(self):
        resultado = {'mago'}
        try:
            if self.conexao:
                resultado.update((r[0] for r in self.conexao.execute('SELECT personagem FROM desbloqueios')))
        except sqlite3.Error:
            self._falha()
        return resultado

    def comprar(self, atributo):
        if atributo not in LOJA or not self.conexao:
            return 'Compra indisponível.'
        try:
            with self.conexao:
                self.conexao.execute('BEGIN IMMEDIATE')
                nivel = self.niveis().get(atributo, 0)
                moedas = int(self.valor('moedas'))
                preco = 15 * (nivel + 1)
                if nivel >= LOJA[atributo][2]:
                    return 'Atributo no nível máximo.'
                if moedas < preco:
                    return 'Moedas insuficientes.'
                self.conexao.execute('INSERT OR REPLACE INTO loja VALUES (?,?)', (atributo, nivel + 1))
                self.conexao.execute('INSERT OR REPLACE INTO progresso VALUES (?,?)', ('moedas', str(moedas - preco)))
            return 'Compra realizada!'
        except sqlite3.Error:
            self._falha()
            return self.aviso

    def salvar_partida(self, nome, personagem, dificuldade, tempo, abates, nivel, moedas):
        if not self.conexao:
            return (None, [])
        try:
            with self.conexao:
                self.conexao.execute('BEGIN IMMEDIATE')
                cursor = self.conexao.execute('INSERT INTO ranking(nome,personagem,dificuldade,tempo,abates,nivel,data) VALUES (?,?,?,?,?,?,?)', (nome, personagem, dificuldade, tempo, abates, nivel, datetime.now().astimezone().isoformat()))
                identificador = cursor.lastrowid
                total = int(self.valor('abates')) + abates
                saldo = int(self.valor('moedas')) + moedas
                self.conexao.executemany('INSERT OR REPLACE INTO progresso VALUES (?,?)', [('abates', str(total)), ('moedas', str(saldo))])
                novos = []
                liberados = self.liberados()
                for chave, meta in [('cacador', tempo >= 300), ('guardiao', total >= 500)]:
                    if meta and chave not in liberados:
                        self.conexao.execute('INSERT INTO desbloqueios VALUES (?)', (chave,))
                        novos.append(chave)
                posicao = self.conexao.execute('SELECT COUNT(*)+1 FROM ranking WHERE tempo>? OR (tempo=? AND abates>?) OR (tempo=? AND abates=? AND id<?)', (tempo, tempo, abates, tempo, abates, identificador)).fetchone()[0]
            logging.info('Resultado salvo: id=%s dificuldade=%s tempo=%.2f abates=%d', identificador, dificuldade, tempo, abates)
            return (posicao, novos)
        except sqlite3.Error:
            self._falha()
            return (None, [])

    def ranking(self):
        try:
            if self.conexao:
                return self.conexao.execute('SELECT * FROM ranking ORDER BY tempo DESC, abates DESC, id ASC LIMIT 10').fetchall()
        except sqlite3.Error:
            self._falha()
        return []

    def fechar(self):
        if self.conexao:
            self.conexao.close()
