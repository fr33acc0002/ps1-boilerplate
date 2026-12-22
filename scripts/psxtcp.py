"""Cliente comum do servidor de debug do psxrecomp (JSON por linha, 127.0.0.1).
Versão a4243da5: UMA conexão por comando e UM cliente por vez (um monitor
consultando o jogo durante o bench quebra as respostas).
Variáveis: PSX_PORT, EXE, CUE, SCRATCH (ver config.sh)."""
import json, os, signal, socket, subprocess, time

PORT = int(os.environ.get("PSX_PORT", "4370"))
SCRATCH = os.environ.get("SCRATCH", ".")
EXE = os.environ.get("EXE", "")
CUE = os.environ.get("CUE", "")

# Botões ativos em baixo: 0xFFFF & ~(soma dos bits). Bits: Select 0, Start 3, cima 4,
# direita 5, baixo 6, esquerda 7, L2 8, R2 9, L1 10, R1 11, triângulo 12, círculo 13, X 14, quadrado 15.
def mask(*bits):
    return 0xFFFF & ~sum(1 << b for b in bits)
START, UP, RIGHT, DOWN, LEFT = mask(3), mask(4), mask(5), mask(6), mask(7)
CROSS, CIRCLE, TRIANGLE, SQUARE = mask(14), mask(13), mask(12), mask(15)


def cmd(d, timeout=30):
    s = socket.create_connection(("127.0.0.1", PORT), timeout=timeout)
    f = s.makefile("rwb"); d.setdefault("id", 1)
    f.write((json.dumps(d) + "\n").encode()); f.flush()
    r = json.loads(f.readline()); s.close(); return r


def frame():
    return cmd({"cmd": "frame"})["frame"]


def wait_frame(n):
    """Espera o contador de quadros (vblanks) chegar a n. Devolve o instante."""
    while frame() < n:
        time.sleep(0.05)
    return time.monotonic()


def press(buttons, frames=6, wait=0):
    cmd({"cmd": "press", "buttons": buttons, "frames": frames})
    if wait:
        wait_frame(frame() + wait)


def shot(label="shot"):
    """Captura a tela (única forma no Wayland). Devolve a largura: ela identifica a tela."""
    return cmd({"cmd": "screenshot", "path": f"{SCRATCH}/{label}.png"})["width"]


def launch(build_dir, label, extra_env=None, args=()):
    """Abre o jogo com servidor de debug, resolução 1x e PSX_VSYNC=0 (issue #4). Espera o TCP responder."""
    env = dict(os.environ, PSX_DEBUG_SERVER="1", PSX_INTERNAL_RESOLUTION="1x", PSX_VSYNC="0", PSX_FPS_TELEMETRY="1")
    env.update(extra_env or {})
    log = open(f"{SCRATCH}/{label}.log", "w")
    p = subprocess.Popen([f"./{EXE}", "--no-launcher", "--disc", CUE, "--debug-port", str(PORT), *args],
                         cwd=build_dir, env=env, stdout=log, stderr=subprocess.STDOUT)
    open(f"{SCRATCH}/game.pid", "w").write(str(p.pid))
    while True:
        try:
            frame(); return p
        except OSError:
            if p.poll() is not None:
                raise SystemExit("o jogo saiu no boot; ver " + log.name)
            time.sleep(0.2)


def close(p, quit_first=True):
    """Fecha pelo TCP 'quit' (limpo: grava .gcda do PGO); senão SIGTERM e, por fim, kill."""
    if quit_first:
        try: cmd({"cmd": "quit"}, timeout=10)
        except Exception: pass
        for _ in range(30):
            if p.poll() is not None: return True
            time.sleep(1)
    if p.poll() is None:
        p.send_signal(signal.SIGTERM)
        try: p.wait(20)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
    return False


def freq_avg():
    v = [float(l.split(":")[1]) for l in open("/proc/cpuinfo") if l.startswith("cpu MHz")]
    return round(sum(v) / len(v))


def on_ac():
    try: return open("/sys/class/power_supply/ADP1/online").read().strip() == "1"
    except OSError: return None
