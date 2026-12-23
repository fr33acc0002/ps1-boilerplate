#!/usr/bin/env python3
"""Acha as cadeias de descarte horizontal por vertice e imprime o bloco [widescreen.cull] do game.toml.
So le o executavel e imprime enderecos. Uso: sitios_descarte.py <bin> <ARQUIVO.EXE> [largura=320]

Formas reconhecidas, com SX lido por lh/lhu ate 3 instrucoes antes:
  direita : slti rt,SX,W ou W+1 seguido de desvio            -> slti_sites
  esquerda: bgez SX,manter ... bltz SX,descartar             -> bgez_sites / bltz_sites
  as duas : sltiu rt,SX,W ou W+1 seguido de desvio           -> screen_x_sites
Um teste de sinal so conta como X se ler o mesmo deslocamento de um teste de direita a menos de 0x140 bytes."""
import collections, struct, sys

import isols

NEAR = 0x140


def main():
    path, name = sys.argv[1:3]
    width = int(sys.argv[3], 0) if len(sys.argv) > 3 else 320
    with open(path, "rb") as f:
        data = isols.read_file(f, isols.find(isols.listing(f)[1], name))
    base, size = struct.unpack_from("<II", data, 0x18)
    w = struct.unpack_from(f"<{size // 4}I", data, 0x800)

    def load(i, reg):
        """deslocamento do lh/lhu que alimenta reg, ou None"""
        for k in range(i - 1, max(-1, i - 4), -1):
            op, rt = w[k] >> 26, w[k] >> 16 & 31
            if op in (33, 37) and rt == reg:
                return w[k] & 0xFFFF
            if w[k] and op not in (4, 5, 1) and rt == reg:
                return None
        return None

    right, unsigned, skipped = {}, {}, []
    for i, x in enumerate(w):
        op, rs, rt, im = x >> 26, x >> 21 & 31, x >> 16 & 31, x & 0xFFFF
        if op not in (10, 11) or im not in (width, width + 1):
            continue
        off, nxt = load(i, rs), w[i + 1]
        branch = nxt >> 26 in (4, 5) and rt in (nxt >> 21 & 31, nxt >> 16 & 31)
        # ajuste de limite (ori/addiu rt,zero,W no delay slot) nao e descarte
        clamp = any(v >> 26 in (9, 13) and v >> 21 & 31 == 0 and (v & 0xFFFF) in (width - 1, width, width + 1)
                    for v in w[i + 2:i + 5])
        if off is None or not branch or clamp:
            skipped.append(base + i * 4)
        else:
            (right if op == 10 else unsigned)[i] = off
    left = collections.defaultdict(list)
    for i, x in enumerate(w):
        if x >> 26 != 1 or (x >> 16 & 31) not in (0, 1):
            continue
        off = load(i, x >> 21 & 31)
        if off is not None and any(abs(i - k) * 4 < NEAR and off == o for k, o in right.items()):
            left["bgez_sites" if x >> 16 & 31 else "bltz_sites"].append(i)

    def emit(key, items):
        a = [f'"0x{base + i * 4:08X}"' for i in sorted(items)]
        print(f"{key} = [")
        for k in range(0, len(a), 6):
            print("  " + ", ".join(a[k:k + 6]) + ",")
        print("]")

    print("[widescreen.cull]")
    emit("slti_sites", right)
    for key in ("bgez_sites", "bltz_sites"):
        emit(key, left[key])
    emit("screen_x_sites", unsigned)
    print("fora da lista (ver a mao):", " ".join(f"{a:08X}" for a in skipped), file=sys.stderr)


main()
