#!/usr/bin/env python3
"""Compila cada receita de overlay em paralelo (6 processos, 1 job cada; OVERLAY_JOBS muda: cada um pode usar 3 GB) em pastas separadas e junta em build/quick/cache.
Uso (na pasta do titulo, com env.ps1 carregado): compilar_overlays.py [work-dir do extract]"""
import concurrent.futures as cf, filecmp, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path.cwd()
WORK = Path(sys.argv[1]) if len(sys.argv) > 1 else max((ROOT / "build/aot-work").glob("disc-aot-*"), key=os.path.getmtime)
PARTS, FINAL = ROOT / "build/aot-parts", ROOT / "build/quick/cache"
GCC = shutil.which("gcc")
T0 = time.time()


def compile_one(recipe):
    out = PARTS / recipe.stem
    out.mkdir(parents=True, exist_ok=True)
    t = time.time()
    with open(PARTS / f"{recipe.stem}.log", "w", encoding="utf-8") as log:
        code = subprocess.run([sys.executable, "-u", "psxrecomp/tools/compile_overlays.py", "--captures", str(recipe),
                               "--game-toml", "game.toml", "--recompiler", "psxrecomp/recompiler/build/psxrecomp-game.exe",
                               "--runtime-include", "psxrecomp/runtime/include", "--out-dir", str(out),
                               "--gcc", GCC, "--jobs", "1"], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    print(f"[{time.time()-T0:5.0f}s] {recipe.stem} codigo={code} dlls={len(list(out.rglob('*.dll')))} ({time.time()-t:.0f}s)", flush=True)
    return recipe.stem, code


recipes = sorted((WORK / "runtime-inputs").glob("*.json"), key=lambda p: -p.stat().st_size)
print(f"{len(recipes)} receitas de {WORK.name}", flush=True)
with cf.ThreadPoolExecutor(int(os.environ.get("OVERLAY_JOBS", "6"))) as pool:
    results = list(pool.map(compile_one, recipes))
bad = [n for n, c in results if c]
conflicts = copied = 0
for name, code in results:
    if code:
        continue
    base = PARTS / name
    for f in base.rglob("*"):
        if f.is_file():
            dst = FINAL / f.relative_to(base)
            if dst.exists():
                if not filecmp.cmp(f, dst, shallow=False):
                    conflicts += 1
                    print("CONFLITO", dst.relative_to(FINAL), flush=True)
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst); copied += 1
print(f"FIM {time.time()-T0:.0f}s copiados={copied} conflitos={conflicts} falhas={bad or 'nenhuma'}", flush=True)
sys.exit(1 if bad else 0)
