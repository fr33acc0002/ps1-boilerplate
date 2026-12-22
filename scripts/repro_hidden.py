#!/usr/bin/env python3
"""Teste da janela oculta (issue #4 do título B): mede q/s visível, minimizada (xdotool) e restaurada.
Com o patch present-self-heal-whole-present e vsync LIGADO, a minimizada deve se recuperar (~36 q/s),
não ficar em ~1 q/s. Uso: . config.sh; python3 repro_hidden.py <build>"""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxtcp import cmd, frame, launch, close

S = os.environ["SYSROOT"]
XDO = [S + "/usr/bin/xdotool"]; XENV = dict(os.environ, LD_LIBRARY_PATH=S + "/usr/lib/x86_64-linux-gnu")
def xdo(*a): return subprocess.run(XDO + list(a), env=XENV, capture_output=True, text=True).stdout.split()
def rate(secs):
    a = frame(); time.sleep(secs); return round((frame() - a) / secs, 1)

build = sys.argv[1]
p = launch(os.path.join(os.environ["TITLE_DIR"], "build", build), f"hidden-{build}", {"PSX_VSYNC": "1"})
try:
    while frame() < 1500: time.sleep(1)
    wins = xdo("search", "--pid", str(p.pid))
    vis = rate(10)
    for w in wins: xdo("windowminimize", w)
    time.sleep(2); hid = rate(15)
    for w in wins: xdo("windowactivate", w); xdo("windowmap", w)
    time.sleep(3); back = rate(10)
    print(f"{build}: visível {vis} | minimizada {hid} | restaurada {back} q/s")
finally:
    close(p, quit_first=False)
