#!/usr/bin/env python3
"""Joga partidas seguidas por N segundos e registra, a cada 60 s: quadro, vblanks/s, fps, falhas de som e uma captura.
Uso: resistencia.py [segundos=900] [pasta das capturas=tmp] [segundos por partida=100]
Comecar numa partida, num replay, em "Race Over" ou no menu com o cursor em "Go!".
Sai com 1 se o jogo parar de responder, se o quadro nao avancar ou se o script se perder.

Telas: menus rodam o modulo FRONTEND (despachos nativos > 0); partida e replay rodam so o motor (0)."""
import os, sys, time
from psxtcp import CROSS, DOWN, START, TRIANGLE, UP, cmd, mask

secs = float(sys.argv[1]) if len(sys.argv) > 1 else 900
out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "tmp").replace("\\", "/")
round_s = float(sys.argv[3]) if len(sys.argv) > 3 else 100
CYCLE = [(CROSS, 180), (mask(14, 7), 30), (CROSS, 120), (mask(14, 7), 45), (mask(15, 5), 50), (CROSS, 150), (mask(14, 5), 25)]
st = {}


def native():
    return cmd({"cmd": "overlay_loader_status"})["dispatch_native"]


def in_menu():
    a = native(); time.sleep(0.5)
    return native() - a > 50


def tap(button, wait):
    cmd({"cmd": "press", "buttons": button, "frames": 8}); time.sleep(wait); report()


def report():
    now = time.monotonic()
    if now - st["mark"] < 60:
        return
    st["n"] += 1
    f, p, a = cmd({"cmd": "frame"})["frame"], cmd({"cmd": "perf"}), cmd({"cmd": "audio_stats"})
    cd = next(t for t in a["taps"] if t["name"] == "cd_in")["audible"]
    cmd({"cmd": "screenshot", "path": f"{out}/res{st['n']:02d}.png"})
    print(f"{time.strftime('%H:%M:%S')} min {st['n']}: quadro {f} vblanks/s={(f - st['f']) / (now - st['mark']):.2f} "
          f"fps={p['fps']} p99={p['p99_us'] / 1000:.1f}ms falhas de som={a['underruns'] - st['u']} "
          f"cd_in audivel=+{cd - st['cd']} partidas={st['rounds']}", flush=True)
    if f == st["f"]:
        sys.exit("FALHOU: o quadro nao avancou")
    st.update(mark=now, f=f, cd=cd)


def drive(limit):
    """Dirige ate o limite ou ate um menu aparecer."""
    end, step = time.monotonic() + limit, 0
    while time.monotonic() < end:
        for _ in CYCLE:
            buttons, frames = CYCLE[step % len(CYCLE)]; step += 1
            cmd({"cmd": "press", "buttons": buttons, "frames": frames})
            time.sleep(frames / 60 + 0.05); report()
        if in_menu():
            return


def leave():
    """Da partida ou do replay ate "Race Over"."""
    if in_menu():
        return
    tap(TRIANGLE, 9)                      # replay: sair
    if in_menu():
        return
    tap(START, 1.5)                       # partida: pausa, Retire, Yes
    for _ in range(3):
        tap(DOWN, 0.8)
    tap(CROSS, 2); tap(UP, 1); tap(CROSS, 12)
    if not in_menu():
        cmd({"cmd": "screenshot", "path": f"{out}/perdido.png"})
        sys.exit("PERDIDO: nao chegou a Race Over; ver perdido.png")


def main():
    t0 = time.monotonic()
    a = cmd({"cmd": "audio_stats"})
    st.update(mark=t0, f=cmd({"cmd": "frame"})["frame"], u=a["underruns"], n=0, rounds=0,
              cd=next(t for t in a["taps"] if t["name"] == "cd_in")["audible"])
    while time.monotonic() - t0 < secs:
        leave()
        # Repetir DOWN e seguro: o cursor para em Quit e em Go!
        time.sleep(3)
        for wait in (10, 16):             # Race Over: Quit; menu: Go!
            for _ in range(3):
                tap(DOWN, 1)
            tap(CROSS, wait)
        if in_menu():
            cmd({"cmd": "screenshot", "path": f"{out}/perdido.png"})
            sys.exit("PERDIDO: a partida nao comecou; ver perdido.png")
        st["rounds"] += 1
        drive(round_s)
    print(f"FIM sem travar: {(time.monotonic() - t0) / 60:.1f} min, {st['rounds']} partidas", flush=True)


try:
    main()
except OSError as e:
    sys.exit(f"FALHOU: o jogo nao respondeu ({e})")
