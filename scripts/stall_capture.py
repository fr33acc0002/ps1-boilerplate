#!/usr/bin/env python3
"""Captura pilhas de todas as threads quando o jogo trava (CPU parada, q/s ~0).
Roda o jogo DENTRO do gdb (pai; ptrace_scope=1 impede gdb -p). Mede q/s a cada 5 s; se < LIMITE
por 10 s, manda 3 SIGUSR2 (stall.gdb grava 'thread apply all bt'). Uso: . config.sh; python3 stall_capture.py <build> [minutos=6]"""
import json, os, signal, socket, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from psxtcp import SCRATCH, EXE, CUE, PORT, frame

build = sys.argv[1]; minutos = float(sys.argv[2]) if len(sys.argv) > 2 else 6
LIMITE = 5
bdir = os.path.join(os.environ["TITLE_DIR"], "build", build)
env = dict(os.environ, PSX_DEBUG_SERVER="1", PSX_INTERNAL_RESOLUTION="1x", STALL_LOG=f"{SCRATCH}/stall-stacks.txt")
g = subprocess.Popen(["gdb", "-q", "-nx", "-batch", "-x", f"{HERE}/stall.gdb", "--args", f"./{EXE}", "--no-launcher",
                      "--disc", CUE, "--debug-port", str(PORT)], cwd=bdir, env=env,
                     stdout=open(f"{SCRATCH}/stall-gdb.out", "w"), stderr=subprocess.STDOUT)
pid = None
try:
    t_end = time.time() + 60 * minutos; baixos = 0
    while time.time() < t_end:
        time.sleep(5)
        try:
            a = frame(); time.sleep(5); q = (frame() - a) / 5
        except OSError:
            continue
        pid = pid or int(subprocess.run(["pgrep", "-P", str(g.pid)], capture_output=True, text=True).stdout.split()[0])
        print(f"{time.strftime('%T')} {q:.1f} q/s", flush=True)
        baixos = baixos + 1 if q < LIMITE else 0
        if baixos >= 2:
            for _ in range(3):
                os.kill(pid, signal.SIGUSR2); time.sleep(3)
            print("pilhas gravadas em", env["STALL_LOG"]); break
finally:
    if pid:
        try: os.kill(pid, signal.SIGTERM)
        except ProcessLookupError: pass
    try: g.wait(30)
    except subprocess.TimeoutExpired: g.kill(); g.wait()
