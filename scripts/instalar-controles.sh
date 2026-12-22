#!/bin/bash
# Copia o mapa de teclas padrão do usuário, as teclas de volume e o volume inicial (10%) para um build.
# Uso: . config.sh; ./instalar-controles.sh <build>   (ex.: quick, rel-pgo-lto). Fechar e reabrir o jogo para valer.
# Fonte: $TITLE_DIR/docs/controles/ (keybinds.ini [player1], config.ini [KeyMap] VolumeUp/VolumeDown, settings.toml [audio] volume=10, input.ini do controle)
set -e
SRC="$TITLE_DIR/docs/controles"; DST="$TITLE_DIR/build/${1:?uso: instalar-controles.sh <build>}"
[ -d "$DST" ] || { echo "build não existe: $DST"; exit 1; }
cp "$SRC"/keybinds.ini "$SRC"/config.ini "$SRC"/settings.toml "$SRC"/input.ini "$DST/"
grep -A3 "^\[player1\]" "$DST/keybinds.ini" | head -4; grep -i "^Volume" "$DST/config.ini"; grep "^volume" "$DST/settings.toml"
