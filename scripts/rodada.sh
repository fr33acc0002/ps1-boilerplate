#!/bin/bash
# Compara dois builds na MESMA rodada, 3 execuções alternadas (A B A B A B), com nice 0.
# Uso: . config.sh; ./rodada.sh <buildA> <buildB> [repetições=3] > $SCRATCH/rodada.log
HERE=$(cd "$(dirname "$0")" && pwd)
A=$1; B=$2; N=${3:-3}
echo "tomada=$(cat /sys/class/power_supply/ADP1/online 2>/dev/null) vlc=$(pgrep -c vlc) cluster=$(kind get clusters 2>&1 | head -1) load=$(cut -d' ' -f1-3 /proc/loadavg)"
run() {
  echo "=== $1 ($2) $(date +%T) tomada=$(cat /sys/class/power_supply/ADP1/online 2>/dev/null) load=$(cut -d' ' -f1 /proc/loadavg)"
  # systemd-run: processos do agente podem herdar nice 5; assim roda com nice 0 e enxerga o Wayland
  systemd-run --user --wait --pipe --quiet -E PATH="$PATH" -E LD_LIBRARY_PATH="$LD_LIBRARY_PATH" \
    -E TITLE_DIR="$TITLE_DIR" -E EXE="$EXE" -E CUE="$CUE" -E SCRATCH="$SCRATCH" -E PSX_PORT="$PSX_PORT" \
    python3 "$HERE/bench.py" "$2" "$1" 2>&1 | grep -E '"(s1_boot_fps|s2_game_fps|native_dispatch_pct)"|Error|Traceback|SystemExit'
}
for r in $(seq 1 $N); do run "$A-$r" "$A"; run "$B-$r" "$B"; done
echo "fim $(date +%T)"
