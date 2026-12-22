"""ADAPTAR POR JOGO: navegação até a partida e "jogar" por script.
Usado por bench.py e pgo_train_real.py. O exemplo abaixo é o do título B (3D, direção):
menu principal com 640 de largura, partida com 384, modo demonstração após espera longa.

Regras (aprendidas a duras penas):
- Guiar pela TELA (largura do screenshot), não só por tempo: a intro/FMV sincroniza
  pelo relógio real, então esperas em quadros caem em telas diferentes em máquinas diferentes.
- Abortar se a tela não for a esperada. NUNCA segurar X numa tela desconhecida (pode
  gravar no memory card); conferir o hash de saves/card1.mcd antes e depois.
- Start pula UM vídeo por vez (logos e intro são vídeos separados).
"""
from psxtcp import START, CROSS, DOWN, LEFT, RIGHT, mask, press, shot, frame, wait_frame

MENU_W = 640      # ADAPTAR: largura da captura no menu principal
PARTIDA_W = 384   # ADAPTAR: largura da captura em jogo


def navegar_ate_partida(label, res):
    """Do boot (já passado o quadro ~2700) até a partida. Levanta SystemExit se se perder."""
    for _ in range(12):
        w = shot(label)
        if w == MENU_W:
            break
        if w == PARTIDA_W:  # modo demonstração: Start abre PAUSE; QUIT = 2x baixo + X
            press(START, 6, 60)
            for _ in range(2):
                press(DOWN, 6, 30)
            press(CROSS, 6, 300)
            res["saiu_da_demo"] = res.get("saiu_da_demo", 0) + 1
        else:  # vídeo/logo
            press(START, 6, 150)
    else:
        raise SystemExit("menu não apareceu")
    wait_frame(frame() + 100)
    for gap in [250] * 7 + [400] * 2:  # ADAPTAR: telas do menu até a partida
        press(CROSS, 6, gap)
    if shot(label) != PARTIDA_W:
        raise SystemExit("não chegou à partida; abortado sem segurar X")


# ADAPTAR: entrada fixa para o trecho medido (bench) e ciclo de jogo (treino do PGO).
ENTRADA_BENCH = (CROSS, 1500)  # segura X (acelera) por 1500 quadros
CICLO_TREINO = [(CROSS, 240), (mask(14, 7), 40), (CROSS, 180), (mask(14, 5), 40),
                (CROSS, 120), (mask(14, 5), 60), (CROSS, 200), (mask(14, 7), 60)]
