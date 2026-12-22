#!/usr/bin/env python3
"""Benchmark determinístico em quadros do jogo (boot S1 + partida S2).
Uso: . config.sh; python3 bench.py <build> <rótulo>   (ex.: bench.py quick q1)
Saída: $SCRATCH/bench-<rótulo>.json. Rodar com a máquina na tomada, sem cluster/VLC,
e UM cliente TCP por vez. Para comparar builds, use rodada.sh (execuções alternadas)."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxtcp import SCRATCH, cmd, frame, wait_frame, launch, close, freq_avg, on_ac, press
import nav


def main():
    build, label = sys.argv[1], sys.argv[2]
    build_dir = os.path.join(os.environ["TITLE_DIR"], "build", build)
    res = {"build": build, "label": label, "tomada": on_ac()}
    p = launch(build_dir, f"bench-{label}")
    try:
        t0 = time.monotonic()
        a = wait_frame(300); b = wait_frame(2700)          # S1: boot sem entrada
        res["s1_boot_fps"] = round(2400 / (b - a), 1)
        nav.navegar_ate_partida(f"bench-{label}", res)
        btn, n = nav.ENTRADA_BENCH                         # S2: 1200 quadros em jogo
        press(btn, n)
        f = frame(); a = wait_frame(f + 60); b = wait_frame(f + 1260)
        res["s2_game_fps"] = round(1200 / (b - a), 1)
        res["cpu_mhz"] = freq_avg()
        res["perf"] = {k: v for k, v in cmd({"cmd": "perf"}).items() if k in ("fps", "p50_us", "p95_us")}
        st = cmd({"cmd": "overlay_loader_status"})
        tot = st["dispatch_native"] + st["dispatch_interp_fallback"]
        res["native_dispatch_pct"] = round(100 * st["dispatch_native"] / tot, 3) if tot else None
        res["total_s"] = round(time.monotonic() - t0, 1)
    finally:
        close(p, quit_first=False)
    json.dump(res, open(f"{SCRATCH}/bench-{label}.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
