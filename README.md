# Pac-Man em Python

Réplica do Pac-Man feita com Python e pygame.

## Como rodar

```bash
pip install -r requirements.txt
python main.py
```

Os sons vão em `assets/audios/` (`eat_dot_0.wav`, `eat_fruit.wav`, `death_0.wav`,
`fright.wav`, `eat_ghost.wav`, `intermission.wav`) e o logo em
`assets/imagens/pacman-logo-1.png`.

## Controles

| Tecla | Ação |
|---|---|
| Setas | mover |
| P | pausar e continuar |
| Enter | começar e reiniciar |

## Regras

- Coma toda a comida e as pílulas para passar de nível (são 4 níveis).
- Comida vale 10 e pílula vale 50.
- Com a pílula, coma os fantasmas: 200, 400, 800 e 1600 pontos.
- Você tem 3 vidas e ganha uma extra aos 10.000 pontos.

## Fantasmas

| Cor | Comportamento |
|---|---|
| Vermelho | persegue o Pac-Man |
| Rosa | mira à frente dele |
| Verde | cerca pelo lado oposto ao do vermelho |
| Laranja | persegue de longe e recua de perto |

## Estrutura

```
main.py          inicia o jogo
jogo/
  partida.py     laço principal e regras
  personagem.py  movimento pela grade
  pacman.py      Pac-Man
  fantasma.py    fantasmas
  labirinto.py   paredes, comida e caminhos
  niveis.py      mapas e dificuldade
  telas.py       telas e mensagens
  recursos.py    sons, imagem e fontes
  recorde.py     salva o recorde
  config.py      ajustes
```
