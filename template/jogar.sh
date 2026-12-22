#!/bin/bash
# Abre o jogo com o medidor de fps + frametime no canto superior esquerdo (tecla F liga/desliga).
# BUILD=rel-pgo-lto (final) | quick.  VSYNC=0 (padrão): não trava a ~1 q/s com a janela oculta (XWayland).
. "$(dirname "$0")/config.sh"
cd "$TITLE_DIR/build/${BUILD:-rel-pgo-lto}" 2>/dev/null || cd "$TITLE_DIR/build/quick" || exit 1
export PSX_FPS_TELEMETRY=1 PSX_INTERNAL_RESOLUTION=1x PSX_VSYNC=${VSYNC:-0}
exec "./$EXE" --no-launcher --disc "$CUE" "$@"
