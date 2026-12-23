#!/usr/bin/env python3
"""Anda, atira e pausa num dos modos por N segundos e registra, a cada 60 s: quadro, vblanks/s, falhas de som, instrucoes interpretadas por quadro (de ate 565 mil) e captura.
Uso: resistencia.py [segundos=900] [pasta das capturas=tmp]. Comecar ja dentro da fase.
ADAPTAR: RIDE (botoes, quadros) e os botoes que voltam a fase. A fase e reconhecida pela tela larga: usar com 16:9 ou 21:9.
PSX_VSYNC=0 no jogo.
Fora da fase (morte, video, texto) aperta start e X ate ela voltar. Sai com 1 se o quadro nao avancar."""
import os, sys, time
from psxtcp import CROSS, cmd, mask

secs = float(sys.argv[1]) if len(sys.argv) > 1 else 900
out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "tmp").replace("\\", "/")
RIDE = [((14,), 90), ((4, 14), 60), ((14, 5), 30), ((14,), 20), ((4,), 60), ((14, 7), 45), ((15,), 10), ((4, 14), 90), ((14, 5), 60)]


def sample():
    return time.monotonic(), cmd({"cmd": "frame"})["frame"], cmd({"cmd": "audio_stats"})["underruns"], cmd({"cmd": "dirty_ram_stats"})["insns_run"]


start = last = sample(); step = minute = levels = 0; playing = False
while time.monotonic() - start[0] < secs:
    if cmd({"cmd": "gpu_state"})["ws"]["nw_extra"] > 0:
        levels += not playing; playing = True
        bits, frames = RIDE[step % len(RIDE)]; step += 1
    else:
        playing = False; bits, frames = ((3,), (14,))[step % 2], 8; step += 1
    cmd({"cmd": "press", "buttons": mask(*bits), "frames": frames}); time.sleep(frames / 60 + (0.05 if playing else 2))
    if time.monotonic() - last[0] >= 60:
        now = sample(); minute += 1; dt = now[0] - last[0]
        cmd({"cmd": "screenshot", "path": f"{out}/res{minute:02d}.png"})
        print(f"{time.strftime('%H:%M:%S')} min {minute}: quadro {now[1]} vblanks/s={(now[1] - last[1]) / dt:.2f} "
              f"falhas de som=+{now[2] - last[2]} instrucoes interpretadas/quadro={(now[3] - last[3]) / max(1, now[1] - last[1]):.0f} fases={levels}", flush=True)
        if now[1] == last[1]: sys.exit("FALHOU: o quadro nao avancou")
        last = now
print("fim", "falhas de som no total", last[2] - start[2])
