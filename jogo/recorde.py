from jogo import config


def carregar():
    try:
        return int(config.ARQUIVO_RECORDE.read_text())
    except (OSError, ValueError):
        return 0  # primeira vez jogando, ou arquivo inválido


def salvar(pontos):
    config.ARQUIVO_RECORDE.write_text(str(pontos))
