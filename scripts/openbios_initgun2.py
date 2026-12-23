"""Ensina a OpenBIOS a reconhecer mais uma variante da biblioteca de pistola de luz.

A OpenBIOS compara cada rotina que altera o kernel com uma lista de variantes
conhecidas e para com "Couldn't find C0 patch hash" quando nao acha. A variante
75677f04 faz o mesmo que `_initgun#1`: grava tres palavras em C0(06)+0x80, espaco
que a OpenBIOS ja reserva. A lista C0 e copiada para uma area vazia da imagem com
uma entrada a mais, que usa o tratador de `_initgun#1`; nenhum codigo novo entra.

Uso: openbios_initgun2.py <pasta do psxrecomp>"""
import hashlib, struct, sys
from pathlib import Path

root = Path(sys.argv[1]); image = root / "bios/openbios.bin"
OLD = "be97ad279c0330d4ab77334c922da3c869e5792078bbd321654d02f0303e491e"
b = bytearray(image.read_bytes())
if hashlib.sha256(b).hexdigest() != OLD: sys.exit("imagem diferente da esperada (ja alterada?)")
BASE, TABLE, NEW, COUNT = 0xBFC00000, 0xA420, 0x23000, 8
word = lambda o: struct.unpack_from("<I", b, o)[0]
assert not any(b[NEW:NEW + 0x100]), "area de destino em uso"
gun = next(o for o in range(TABLE, TABLE + COUNT * 12, 12) if word(o) == 0x5753F599)
assert b[word(gun + 8) - BASE:].startswith(b"_initgun#1\0")
name = NEW + (COUNT + 1) * 12
b[NEW:NEW + COUNT * 12] = b[TABLE:TABLE + COUNT * 12]
struct.pack_into("<III", b, NEW + COUNT * 12, 0x75677F04, word(gun + 4), BASE + name)
b[name:name + 11] = b"_initgun#2\0"
for off, old, new in ((0x7F78, 0x3C11BFC1, 0x3C11BFC2),          # lui s1, tabela
                      (0x7F84, 0x24130008, 0x24130009),          # quantidade
                      (0x7F88, 0x2631A420, 0x26313000)):         # addiu s1, tabela
    assert word(off) == old, hex(off)
    struct.pack_into("<I", b, off, new)
sha = hashlib.sha256(b).hexdigest()
# A leitura nativa do CD (rotina 1FC03A78) so aceita a imagem auditada. Essa rotina
# fica identica, entao a referencia acompanha a imagem.
PINS = ["bios/OpenBIOS.toml", "cmake/psx_openbios_read_job.cmake", "docs/performance/openbios-read-job.md",
        "runtime/tests/test_execution_profile.py", "runtime/tests/test_openbios_read_job.py",
        "runtime/tests/test_openbios_read_selection.py"]
texts = {p: (root / p).read_bytes() for p in PINS}
assert all(d.count(OLD.encode()) == 1 for d in texts.values())
image.write_bytes(b)
for p, d in texts.items(): (root / p).write_bytes(d.replace(OLD.encode(), sha.encode()).replace(b"'" + OLD[:8].encode() + b"'", b"'" + sha[:8].encode() + b"'"))
print("nova imagem", sha)
