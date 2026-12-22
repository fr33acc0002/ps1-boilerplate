#!/usr/bin/env python3
"""Gera aot/overlays.json (psxrecomp AOT methods v1) para codigo em endereco fixo e sem compressao.
Grava so metadados: deslocamento, tamanho, endereco e SHA-256.
Uso: gerar_perfil_overlays.py <bin> <imagens.json> <saida.json>

imagens.json (os numeros sao do jogo; hexadecimal entre aspas):
{ "game_id": "SCUS-00000",
  "images":  [ {"file": "DIR/DADOS.DAT", "offset": "0x1000", "size": "0x3000", "address": "0x80080000"} ],
  "exclude": [ {"files": ["DEMO/DEMO.EXE"], "reason": "demo de outro jogo"} ] }
Motor cujo fim e a reserva dos overlays: declarar so o tamanho ate o endereco deles."""
import hashlib, json, os, sys

import isols


def num(v):
    return int(v, 0) if isinstance(v, str) else v


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    path, spec_path, out = sys.argv[1:]
    with open(spec_path, encoding="utf-8") as g:
        spec = json.load(g)
    with open(path, "rb") as f:
        sha1 = hashlib.sha1()
        for block in iter(lambda: f.read(1 << 20), b""):
            sha1.update(block)
        files = isols.listing(f)[1]
        extents = []
        for im in spec["images"]:
            _, lba, total, _ = isols.find(files, im["file"])
            off, size, addr = num(im["offset"]), num(im["size"]) & ~3, num(im["address"])
            if size <= 0 or off + size > total:
                sys.exit(f"fora do arquivo: {im}")
            first = off // 2048
            data = b"".join(isols.sector(f, lba + s)[0] for s in range(first, (off + size + 2047) // 2048))
            body = data[off - first * 2048:][:size]
            extents.append(dict(file=im["file"], file_offset=hex(off), base=hex(addr), address=hex(addr),
                                size=hex(size), load_addr=hex(addr), sha256=hashlib.sha256(body).hexdigest()))
    declared = sorted({im["file"] for im in spec["images"]})
    profile = dict(
        schema="psxrecomp AOT methods v1", game_id=spec["game_id"], disc_hashes=dict(sha1=sha1.hexdigest()),
        strict_bounds=True, cross_image_call_roots=True, expected_records=len(extents),
        generic_exclude_files=[dict(files=declared, reason="imagens declaradas em images")] + spec.get("exclude", []),
        images=[dict(method="fixed_address_extents", allow_missing=True, extents=extents)])
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as g:
        json.dump(profile, g, indent=2, ensure_ascii=False)
        g.write("\n")
    print(f"{out}: {len(extents)} imagens")


if __name__ == "__main__":
    main()
