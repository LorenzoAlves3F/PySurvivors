import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import logging
logging.disable(logging.CRITICAL)
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch
import pygame
from src import config
from src.dados.banco import BancoDados, LOJA
from src.entidades.chefe import Chefe
from src.entidades.inimigo import Inimigo
from src.entidades.personagens import PERSONAGENS
from src.equipamentos.chicote import Chicote
from src.jogo import Estado, Jogo
from src.partida import Partida
from src.sistemas.dificuldade import Dificuldade
from src.sistemas.audio import Audio
from src.ui.assets import carregar

class BancoTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.temp.name) / 'teste.db'
        self.banco = BancoDados(self.arquivo)

    def tearDown(self):
        self.banco.fechar()
        self.temp.cleanup()

    def test_ranking_persistente_desempate_e_desbloqueios(self):
        self.assertEqual(self.banco.salvar_partida('Ana', 'mago', 'Médio', 300, 300, 10, 50), (1, ['cacador']))
        self.assertEqual(self.banco.salvar_partida('Bia', 'mago', 'Médio', 300, 400, 11, 25), (1, ['guardiao']))
        self.banco.fechar()
        self.banco = BancoDados(self.arquivo)
        self.assertEqual([r['nome'] for r in self.banco.ranking()], ['Bia', 'Ana'])
        self.assertEqual(self.banco.liberados(), set(PERSONAGENS))
        self.assertEqual(self.banco.valor('moedas'), '75')

    def test_compras_limites_saldo_e_bonus(self):
        self.assertIn('insuficientes', self.banco.comprar('dano'))
        self.banco.definir('moedas', 1000)
        for _ in range(5):
            self.assertEqual(self.banco.comprar('dano'), 'Compra realizada!')
        self.assertIn('máximo', self.banco.comprar('dano'))
        self.assertEqual(self.banco.valor('moedas'), '775')
        self.assertAlmostEqual(self.banco.bonus()['dano'], 0.25)
        self.banco.comprar('reviver')
        self.assertIn('máximo', self.banco.comprar('reviver'))

    def test_falha_de_gravacao_reverte_tudo(self):
        self.banco.conexao.execute("CREATE TRIGGER falhar BEFORE INSERT ON desbloqueios BEGIN SELECT RAISE(ABORT, 'teste'); END")
        self.assertEqual(self.banco.salvar_partida('Ana', 'mago', 'Médio', 300, 10, 2, 50), (None, []))
        self.assertEqual(self.banco.ranking(), [])
        self.assertEqual(self.banco.valor('moedas'), '0')
        self.assertTrue(self.banco.aviso)

    def test_banco_corrompido_nao_impede_leitura_ou_compra(self):
        self.banco.fechar()
        self.arquivo.write_bytes(b'arquivo corrompido')
        self.banco = BancoDados(self.arquivo)
        self.assertEqual(self.banco.ranking(), [])
        self.assertEqual(self.banco.liberados(), {'mago'})
        self.assertTrue(self.banco.comprar('dano'))
        self.assertTrue(self.banco.aviso)

class JogoTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((config.LARGURA, config.ALTURA))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.bancos = []

        def banco():
            b = BancoDados(Path(self.temp.name) / 'jogo.db')
            self.bancos.append(b)
            return b
        self.mock = patch('src.jogo.BancoDados', side_effect=banco)
        self.mock.start()

    def tearDown(self):
        self.mock.stop()
        for b in self.bancos:
            b.fechar()
        self.temp.cleanup()
        pygame.event.clear()

    def tecla(self, jogo, tecla):
        jogo._tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=tecla))

    def test_fases_transicao_cenario_e_reinicio(self):
        from src.sistemas.fases import Bosque, Ruinas
        j = Jogo('mago')
        p = j.partida
        piso = p._camera._tile_chao
        p._tempo = 120 - 1 / 30
        with patch('src.sistemas.fases.logging.info') as registro:
            j.passo(1 / 30)
        self.assertIsInstance(p.fases.atual, Ruinas)
        self.assertIsNot(p._camera._tile_chao, piso)
        self.assertTrue(any(('Mudança de fase' in str(c) for c in registro.call_args_list)))
        p.fases.atual.restante = 0
        j.passo(1 / 30)
        self.assertEqual(len(p.runas), 3)
        tempos = [r.tempo for r in p.runas]
        self.tecla(j, pygame.K_ESCAPE)
        j.passo(1 / 30)
        self.assertEqual([r.tempo for r in p.runas], tempos)
        self.tecla(j, pygame.K_ESCAPE)
        j.passo(1 / 30)
        self.assertTrue(all((r.tempo > t for r, t in zip(p.runas, tempos))))
        j._reiniciar()
        self.assertIsInstance(j.partida.fases.atual, Bosque)
        self.assertEqual(len(j.partida.runas), 0)

    def test_runas_aviso_desvio_dano_unico_e_expiracao(self):
        from src.sistemas.fases import Runa
        p = Partida(PERSONAGENS['mago'], {})
        runa = Runa(p.jogador.pos, p.jogador, p.runas)
        vida = p.jogador.vida
        runa.update(1.49)
        self.assertEqual(p.jogador.vida, vida)
        runa.update(0.02)
        self.assertLess(p.jogador.vida, vida)
        depois = p.jogador.vida
        runa.update(0.1)
        self.assertEqual(p.jogador.vida, depois)
        runa.update(0.6)
        self.assertEqual(len(p.runas), 0)
        p.jogador._tempo_invencivel = 0
        runa = Runa(p.jogador.pos, p.jogador, p.runas)
        p.jogador.posicionar((500, 0))
        runa.update(1.51)
        self.assertEqual(p.jogador.vida, depois)

    def test_menu_loja_ranking_bloqueios_e_pausa(self):
        j = Jogo()
        for i, estado in [(2, Estado.RANKING), (3, Estado.LOJA)]:
            j._tela_menu._selecionada = i
            self.tecla(j, pygame.K_RETURN)
            self.assertIs(j.estado, estado)
            j.passo(1 / 30)
            self.tecla(j, pygame.K_ESCAPE)
        j._tela_menu._selecionada = 0
        self.tecla(j, pygame.K_RETURN)
        self.tecla(j, pygame.K_2)
        self.assertIs(j.estado, Estado.SELECAO_PERSONAGEM)
        self.tecla(j, pygame.K_1)
        self.assertIs(j.estado, Estado.JOGANDO)
        self.tecla(j, pygame.K_ESCAPE)
        tempo = j.partida.tempo
        j.passo(1 / 30)
        self.assertEqual(j.partida.tempo, tempo)

    def test_mouse_compra_e_perda_de_foco_pausa(self):
        j = Jogo()
        j.banco.definir('moedas', 15)
        j._estado = Estado.LOJA
        j._tratar_evento(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=j._progresso.retangulos[0].center))
        self.assertEqual(j.banco.niveis()['vida_maxima'], 1)
        self.assertEqual(j.banco.valor('moedas'), '0')
        j._reiniciar()
        j._tratar_evento(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.assertIs(j.estado, Estado.PAUSA)

    def test_audio_com_arquivo_valido_mudo_e_sem_dispositivo(self):
        import wave
        pasta = Path(self.temp.name) / 'assets' / 'sons'
        pasta.mkdir(parents=True)
        modulo = Path(self.temp.name) / 'src' / 'sistemas' / 'audio.py'
        with wave.open(str(pasta / 'tiro.wav'), 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(b'\x00\x00' * 2205)
        with patch('src.sistemas.audio.__file__', str(modulo)):
            audio = Audio()
            self.assertIn('tiro', audio.sons)
            audio.tocar('tiro')
            self.assertIn('tiro', audio._ultimos)
            audio.alternar()
            self.assertTrue(audio.mudo)
            audio.volume(True)
            with patch('pygame.mixer.get_init', return_value=None), patch('pygame.mixer.init', side_effect=pygame.error('sem dispositivo')):
                silencioso = Audio()
                silencioso.tocar('tiro')
                self.assertFalse(silencioso.sons)

    def test_nome_rm_nao_reinicia_e_salva_uma_vez(self):
        j = Jogo(personagem='mago')
        j.partida._moedas = 40
        j.partida.jogador._vida = 0
        j.passo(1 / 30)
        self.assertTrue(j._digitando_nome)
        self.tecla(j, pygame.K_r)
        self.tecla(j, pygame.K_m)
        self.assertIs(j.estado, Estado.GAME_OVER)
        j._tratar_evento(pygame.event.Event(pygame.TEXTINPUT, text='Rm Lorenzo!123456789'))
        self.assertEqual(j._nome, 'Rm Lorenzo12')
        self.tecla(j, pygame.K_RETURN)
        j._salvar_resultado()
        self.assertEqual(len(j.banco.ranking()), 1)
        self.assertEqual(j.banco.valor('moedas'), '40')
        j.passo(1 / 30)
        self.tecla(j, pygame.K_r)
        self.assertIs(j.estado, Estado.JOGANDO)

    def test_dificuldade_e_bonus_sao_restaurados(self):
        j = Jogo()
        j.banco.definir('moedas', 30)
        j.banco.comprar('vida_maxima')
        j._tela_menu._selecionada = 1
        self.tecla(j, pygame.K_RETURN)
        outro = Jogo()
        self.assertEqual(outro.dificuldade, Dificuldade.DIFICIL)
        outro._reiniciar()
        self.assertEqual(outro.partida.jogador.atributos.vida_maxima, PERSONAGENS['mago'].ATRIBUTOS_BASE.vida_maxima + 10)

    def test_chefe_periodico_investida_morte_e_recompensas(self):
        p = Partida(PERSONAGENS['mago'], {})
        p._tempo = 120
        p._atualizar_chefe(0)
        chefe = p.chefe
        self.assertIsInstance(chefe, Chefe)
        self.assertEqual(chefe.vida, 960)
        chefe.update(6)
        self.assertEqual(chefe.estado, 'preparando')
        chefe.update(0.8)
        self.assertEqual(chefe.estado, 'investindo')
        p._tempo = 240
        p._atualizar_chefe(0)
        self.assertIs(p.chefe, chefe)
        p.causar_dano(chefe, 100000)
        self.assertEqual(p.abates, 1)
        self.assertEqual(len(p.gemas), 4)
        self.assertEqual(len(p.coletaveis), 14)
        p._atualizar_chefe(0)
        self.assertIsNot(p.chefe, chefe)

    def test_horda_cheia_nao_remove_chefe_ou_inimigos_visiveis(self):
        p = Partida(PERSONAGENS['mago'], {})
        p._tempo = 120
        p._atualizar_chefe(0)
        chefe = p.chefe
        chefe.posicionar((1100, 0))
        visivel = Inimigo((100, 0), p.jogador, p.inimigos, p._camera)
        for _ in range(config.MAXIMO_INIMIGOS - 2):
            Inimigo((-1100, 0), p.jogador, p.inimigos, p._camera)
        p._gerenciador_inimigos._abrir_vagas_fora_da_tela(10)
        self.assertTrue(chefe.alive())
        self.assertTrue(visivel.alive())
        self.assertEqual(len(p.inimigos), config.MAXIMO_INIMIGOS - 10)

    def test_chicote_atinge_uma_vez_e_dois_lados(self):
        p = Partida(PERSONAGENS['mago'], {})
        p.inimigos.empty()
        alvo = Inimigo((70, 0), p.jogador, p.inimigos, p._camera, multiplicador_vida=10)
        arma = Chicote()
        with patch.object(config, 'CHANCE_CRITICO', 0):
            arma._atacar(p, arma.estatisticas(p.jogador.atributos))
            vida = alvo.vida
            p._camera.update(0.03)
            self.assertEqual(alvo.vida, vida)
            self.assertLess(vida, 200)
            arma.subir_nivel()
            esquerdo = Inimigo((-70, 0), p.jogador, p.inimigos, p._camera)
            arma._atacar(p, arma.estatisticas(p.jogador.atributos))
            self.assertLess(esquerdo.vida, 20)

    def test_assets_ausentes_invalidos_e_animados(self):
        with patch('src.ui.assets.PASTA', Path(self.temp.name)):
            carregar.cache_clear()
            self.assertEqual(carregar('teste', 16, 16), ())
            arquivo = Path(self.temp.name) / 'teste.png'
            arquivo.write_bytes(b'erro')
            carregar.cache_clear()
            self.assertEqual(carregar('teste', 16, 16), ())
            pygame.image.save(pygame.Surface((64, 16), pygame.SRCALPHA), str(arquivo))
            carregar.cache_clear()
            self.assertEqual(len(carregar('teste', 16, 16)), 4)
        carregar.cache_clear()
if __name__ == '__main__':
    unittest.main()
