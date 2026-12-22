#!/usr/bin/env python3
"""Mede, numa janela curta, a fracao nativa dos despachos e o fps. Uso: medir_nativo.py [segundos=8] [rotulo]"""
import json, os, socket, sys, time

PORT = int(os.environ.get("PSX_PORT", "4370"))


def cmd(name, **kw):
    with socket.create_connection(("127.0.0.1", PORT), timeout=15) as s:
        f = s.makefile("rwb"); f.write((json.dumps(dict(cmd=name, id=1, **kw)) + "\n").encode()); f.flush()
        return json.loads(f.readline())


def main():
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else 8
    label = sys.argv[2] if len(sys.argv) > 2 else "medida"
    a, fa, ta = cmd("overlay_loader_status"), cmd("frame")["frame"], time.monotonic()
    time.sleep(secs)
    b, fb, tb = cmd("overlay_loader_status"), cmd("frame")["frame"], time.monotonic()
    n = b["dispatch_native"] - a["dispatch_native"]
    i = b["dispatch_interp_fallback"] - a["dispatch_interp_fallback"]
    p = cmd("perf")
    print(f"{label}: nativo={100*n/max(1,n+i):.2f}% (nativo {n}, interpretado {i}) vblanks/s={(fb-fa)/(tb-ta):.1f} "
          f"fps={p['fps']} p99={p['p99_us']/1000:.1f}ms max={p['max_us']/1000:.1f}ms engasgos={p['hitches']} "
          f"loads={b['loads']} invalidacoes={b['invalidations']} ultimo={b['last_msg'].split('/')[-1][:60]}")


main()
