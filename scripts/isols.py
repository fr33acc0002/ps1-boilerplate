#!/usr/bin/env python3
"""Lista arquivos de um BIN MODE2/2352 (ISO9660) e imprime metadados.
Uso: isols.py <bin> [ls|cat <PATH>|exehdr <PATH>|xa]"""
import struct, sys

SECT = 2352

def sector(f, lba):
    f.seek(lba * SECT)
    raw = f.read(SECT)
    return raw[24:24 + 2048], raw

def walk(f, lba, size, path, out):
    data = b""
    for i in range((size + 2047) // 2048):
        data += sector(f, lba + i)[0]
    off = 0
    while off < len(data):
        ln = data[off]
        if ln == 0:
            off = (off // 2048 + 1) * 2048
            continue
        rec = data[off:off + ln]
        elba = struct.unpack_from("<I", rec, 2)[0]
        esize = struct.unpack_from("<I", rec, 10)[0]
        flags = rec[25]
        nlen = rec[32]
        name = rec[33:33 + nlen]
        off += ln
        if name in (b"\x00", b"\x01"):
            continue
        name = name.decode("ascii", "replace")
        # XA attributes after name (+pad)
        xa_off = 33 + nlen + (1 - nlen % 2)
        xa = rec[xa_off:xa_off + 14]
        attr = struct.unpack_from(">H", xa, 4)[0] if len(xa) >= 6 and xa[6:8] == b"XA" else 0
        full = path + "/" + name
        if flags & 2:
            walk(f, elba, esize, full, out)
        else:
            out.append((full, elba, esize, attr))

def listing(f):
    pvd = sector(f, 16)[0]
    root = pvd[156:156 + 34]
    rlba = struct.unpack_from("<I", root, 2)[0]
    rsize = struct.unpack_from("<I", root, 10)[0]
    out = []
    walk(f, rlba, rsize, "", out)
    return pvd, out

def find(out, p):
    for e in out:
        if e[0].upper().split(";")[0].lstrip("/") == p.upper().split(";")[0].lstrip("/"):
            return e
    raise SystemExit("nao achei " + p)

def read_file(f, e):
    _, lba, size, _ = e
    d = b""
    for i in range((size + 2047) // 2048):
        d += sector(f, lba + i)[0]
    return d[:size]

def main():
    f = open(sys.argv[1], "rb")
    cmd = sys.argv[2] if len(sys.argv) > 2 else "ls"
    pvd, out = listing(f)
    if cmd == "ls":
        print("volume:", pvd[40:72].decode().strip(), "system:", pvd[8:40].decode().strip())
        for full, lba, size, attr in sorted(out, key=lambda e: -e[2]):
            print(f"{size:>11} lba={lba:<7} attr={attr:04x} {full}")
    elif cmd == "cat":
        sys.stdout.write(read_file(f, find(out, sys.argv[3])).decode("ascii", "replace"))
    elif cmd == "exehdr":
        d = read_file(f, find(out, sys.argv[3]))
        if d[:8] != b"PS-X EXE":
            print("nao e PS-X EXE; primeiros bytes:", d[:16].hex()); return
        pc0, gp0, taddr, tsize = struct.unpack_from("<IIII", d, 0x10)
        sp = struct.unpack_from("<I", d, 0x30)[0]
        print(f"pc0=0x{pc0:08x} gp=0x{gp0:08x} t_addr=0x{taddr:08x} t_size=0x{tsize:x} ({tsize}) sp=0x{sp:08x}")
        print("regiao:", d[0x4c:0x80].split(b"\0")[0].decode("ascii", "replace"))
    elif cmd == "xa":
        # conta submodes de setores de um arquivo (video/audio/data)
        e = find(out, sys.argv[3])
        _, lba, size, _ = e
        n = (size + 2047) // 2048 if not e[3] & 0x4000 else size // 2048
        cnt = {}
        for i in range(min(n, 4000)):
            raw = sector(f, lba + i)[1]
            sm = raw[18]
            k = ("form2" if sm & 0x20 else "form1") + ("+audio" if sm & 4 else "") + ("+video" if sm & 2 else "") + ("+data" if sm & 8 else "")
            cnt[k] = cnt.get(k, 0) + 1
        print(cnt)

if __name__ == "__main__":
    main()
