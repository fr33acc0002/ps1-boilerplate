#!/bin/bash
# Build final de uma vez (título B: +~55% sobre o quick): release sem anéis + LTO + PGO de partida real.
# Pré-requisitos: os 5 patches aplicados; build/quick/cache pronto; nav.py adaptado; BIOS retail local.
# Uso: . config.sh; ./build-final.sh [nome=rel-pgo-lto]   (~40 min; -j2; status a cada 3 min pelo Monitor)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
N=${1:-rel-pgo-lto}
B=$TITLE_DIR/build/$N
cd "$TITLE_DIR"
[ -f title-rel-norings.toml ] || { echo "falta title-rel-norings.toml (template/)"; exit 1; }
EXTRA=(-DPSXRECOMP_ROOT=$TITLE_DIR/psxrecomp -DPSX_BUILD_MODE=release -DPSX_TITLE_MANIFEST=title-rel-norings.toml
       -DPython3_EXECUTABLE=$(which python3) -DPSXRECOMP_BIOS_SCPH1001_IMAGE=$BIOS_RETAIL -DPSX_DEBUG_TOOLS=OFF
       -DPSX_RUNTIME_IPO=ON)
conf() { cmake -S "$TITLE_DIR" -B "$B" -G Ninja -DCMAKE_MAKE_PROGRAM=$(which ninja) -DCMAKE_BUILD_TYPE=Release \
           -DPSX_PGO=$1 "${EXTRA[@]}" > "$SCRATCH/final-conf-$1.log" 2>&1; }
echo "ETAPA instrumentado (generate) $(date +%T)"
conf generate
cmake --build "$B" -j 2 > "$SCRATCH/final-build-gen.log" 2>&1
# o cache AOT TEM de estar no build antes do treino (sem ele o perfil é do interpretador)
[ -d "$B/cache" ] || cp -r "$TITLE_DIR/build/quick/cache" "$B/cache"
cp "$TITLE_DIR"/build/quick/{keybinds.ini,config.ini,settings.toml} "$B/" 2>/dev/null || true
rm -rf "$B/pgo"; mkdir -p "$B/pgo"
for r in 1 2; do
  echo "ETAPA treino $r/2 (partida real, 180 s) $(date +%T)"
  python3 "$HERE/pgo_train_real.py" "$N" "final$r" 180
done
echo "PERFIS $(find "$B/pgo" -name '*.gcda' | wc -l) .gcda"
echo "ETAPA otimizado (use) $(date +%T)"
conf use
cmake --build "$B" -j 2 > "$SCRATCH/final-build-use.log" 2>&1
echo "ETAPA fim $(date +%T)"
grep -E "^PSX_PGO:|^PSX_RUNTIME_IPO:|^PSX_BUILD_MODE:|^PSX_DIAGNOSTIC_RINGS" "$B/CMakeCache.txt"
ls -la "$B/$EXE"
