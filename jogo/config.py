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
TAMANHO_PERSONAGEM = 30
VELOCIDADE_PACMAN = 5
CORES_FANTASMAS = [VERMELHO, ROSA, VERDE, LARANJA]
DISTANCIA_MINIMA_SPAWN = 100

# Tempos em milissegundos
DURACAO_FUGA = 5000
TEMPO_RENASCIMENTO = 5000

# Comida, pílulas de poder e pontos
TAMANHO_COMIDA = 10
TAMANHO_PILULA = 16
INTERVALO_PISCA = 250
PONTOS_COMIDA = 1
PONTOS_PILULA = 5
PONTOS_FANTASMA = 10

# Chance de o fantasma escolher um caminho qualquer em um cruzamento
CHANCE_ALEATORIA = 0.1

# Regras
VIDAS = 3
AVISO_FIM_DA_FUGA = 2000   # os fantasmas piscam nos últimos 2 segundos
ESPERA_APOS_MORTE = 1500
ARQUIVO_RECORDE = RAIZ / "recorde.txt"

# Visual
ALTURA_PLACAR = 40
ESPESSURA_PAREDE = 4
AZUL_ASSUSTADO = (30, 60, 200)
AZUL_PUPILA = (20, 20, 160)
