#!/usr/bin/env python3
"""Cliente do servidor de debug sem JSON na linha de comando (o PowerShell 5.1 perde as aspas).
Uso: dbgw.py frame dispatch_stats "screenshot path=D:/x.png" "press buttons=0xFFF7 frames=6" "wait 2"
Porta: PSX_PORT (padrao 4370). Respostas cortadas em DBG_MAX caracteres (padrao 1500)."""
import json, os, socket, sys, time

port = int(os.environ.get("PSX_PORT", "4370"))
limit = int(os.environ.get("DBG_MAX", "1500"))


def value(v):
    try:
        return int(v, 0)
    except ValueError:
        return v


for i, arg in enumerate(sys.argv[1:], 1):
    name, *pairs = arg.split(" ")
    if name == "wait":
        time.sleep(float(pairs[0])); continue
    d = {"cmd": name, "id": i, **{k: value(v) for k, v in (p.split("=", 1) for p in pairs)}}
    with socket.create_connection(("127.0.0.1", port), timeout=15) as s:
        f = s.makefile("rwb"); f.write((json.dumps(d) + "\n").encode()); f.flush()
        print(f"{name}: {f.readline().decode(errors='replace').strip()[:limit]}")
