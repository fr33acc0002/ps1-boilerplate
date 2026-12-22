#!/usr/bin/env python3
"""Treino do PGO com partida real: navega até a partida (nav.py), joga ~SECS s
(ciclo nav.CICLO_TREINO) e sai pelo TCP 'quit' (limpo, grava os .gcda).
Uso: . config.sh; python3 pgo_train_real.py <build> <rótulo> [segundos=180]
O build instrumentado roda a ~10 q/s: cada rodada leva ~12-15 min (boot e menus inclusos)."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxtcp import frame, wait_frame, launch, close, press, shot
import nav


def main():
    build, label = sys.argv[1], sys.argv[2]
    secs = int(sys.argv[3]) if len(sys.argv) > 3 else 180
    build_dir = os.path.join(os.environ["TITLE_DIR"], "build", build)
    res = {"label": label}
    p = launch(build_dir, f"train-{label}", {"PSX_HOST_MUTE": "1"})
    try:
        wait_frame(2700)
        nav.navegar_ate_partida(f"train-{label}", res)
        res["largura_na_partida"] = shot(f"train-{label}")
        t0 = time.monotonic(); f0 = frame(); i = 0
        while time.monotonic() - t0 < secs:
            b, n = nav.CICLO_TREINO[i % len(nav.CICLO_TREINO)]; i += 1
            press(b, n, n)
        res["quadros_jogando"] = frame() - f0
        res["segundos"] = round(time.monotonic() - t0)
    finally:
        res["saida_limpa"] = close(p, quit_first=True)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
