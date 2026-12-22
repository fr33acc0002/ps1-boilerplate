#!/usr/bin/env python3
"""Cliente do servidor de debug (uma conexão por comando).
Uso: dbg.py '{"cmd":"frame"}' '{"cmd":"overlay_loader_status"}' ...   (porta: PSX_PORT, padrão 4370)"""
import json, os, socket, sys
port = int(os.environ.get("PSX_PORT", "4370"))
for i, a in enumerate(sys.argv[1:], 1):
    d = json.loads(a); d.setdefault("id", i)
    s = socket.create_connection(("127.0.0.1", port), timeout=30)
    f = s.makefile("rwb")
    f.write((json.dumps(d) + "\n").encode()); f.flush()
    print(f.readline().decode().strip()[:3000]); s.close()
