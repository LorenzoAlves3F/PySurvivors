import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import pygame

def main():
    pasta = Path(__file__).resolve().parent
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s', handlers=[RotatingFileHandler(pasta / 'error.log', maxBytes=2000000, backupCount=2, encoding='utf-8')])
    jogo = None
    try:
        from src.jogo import Jogo
        logging.info('Aplicação iniciada')
        jogo = Jogo()
        jogo.executar()
        return 0
    except Exception:
        logging.exception('Erro não tratado no jogo')
        return 1
    finally:
        if jogo is not None and pygame.get_init():
            jogo.banco.fechar()
        logging.info('Aplicação encerrada')
        pygame.quit()
if __name__ == '__main__':
    raise SystemExit(main())
