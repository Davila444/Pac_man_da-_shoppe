from pathlib import Path

# Caminhos calculados a partir deste arquivo: o jogo roda de qualquer diretório
RAIZ = Path(__file__).resolve().parent.parent
PASTA_AUDIOS = RAIZ / "assets" / "audios"
PASTA_IMAGENS = RAIZ / "assets" / "imagens"

# Tela
LARGURA_MAXIMA = 600
ALTURA_MAXIMA = 600
FPS = 30

# Cores
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
AMARELO = (255, 255, 0)
VERMELHO = (255, 0, 0)
AZUL = (0, 0, 255)
ROSA = (255, 182, 193)
VERDE = (0, 255, 0)
LARANJA = (255, 165, 0)

# Personagens
TAMANHO_PERSONAGEM = 20
VELOCIDADE_PACMAN = 5
CORES_FANTASMAS = [VERMELHO, ROSA, VERDE, LARANJA]
DISTANCIA_MINIMA_SPAWN = 100

# Tempos em milissegundos
DURACAO_FUGA = 5000
TEMPO_RENASCIMENTO = 5000

# Comida, frutas e pontos
TAMANHO_COMIDA = 10
TAMANHO_FRUTA = 20
CHANCE_FRUTA = 0.1
PONTOS_COMIDA = 1
PONTOS_FRUTA = 5
PONTOS_FANTASMA = 10
