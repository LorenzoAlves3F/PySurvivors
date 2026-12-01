from pathlib import Path
import logging
import pygame

class Audio:

    def __init__(self):
        self.sons = {}
        self._ultimos = {}
        self.mudo = False
        self.musica = False
        pasta = Path(__file__).resolve().parents[2] / 'assets' / 'sons'
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error:
            logging.warning('Áudio indisponível', exc_info=True)
            return
        for nome in ('tiro', 'acerto', 'dano', 'coleta', 'level_up', 'chefe', 'game_over'):
            try:
                self.sons[nome] = pygame.mixer.Sound(str(pasta / (nome + '.wav')))
                self.sons[nome].set_volume(0.35)
            except (OSError, pygame.error):
                logging.warning('Som ausente ou inválido: %s', nome)
        try:
            pygame.mixer.music.load(str(pasta / 'musica.ogg'))
            pygame.mixer.music.set_volume(0.4)
            pygame.mixer.music.play(-1)
            self.musica = True
        except (OSError, pygame.error):
            logging.warning('Música ausente ou inválida')

    def tocar(self, nome):
        agora = pygame.time.get_ticks()
        if not self.mudo and nome in self.sons and (agora - self._ultimos.get(nome, -1000) >= 80):
            self.sons[nome].play()
            self._ultimos[nome] = agora

    def volume(self, pausa=False):
        if self.musica:
            pygame.mixer.music.set_volume(0 if self.mudo else 0.15 if pausa else 0.4)

    def alternar(self):
        self.mudo = not self.mudo
        if self.mudo and pygame.mixer.get_init():
            pygame.mixer.stop()
