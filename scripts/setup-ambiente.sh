#!/bin/bash
# Monta o ambiente de build do psxrecomp SEM sudo e FORA do disco do sistema (sysroot + venv + env.sh).
# Reproduz o que foi feito à mão no título A (ps1-metal-slug1/title-a/docs/DEVLOG.md, 17/12/2026).
# Uso: setup-ambiente.sh <DESTINO no disco externo>     ex.: setup-ambiente.sh /media/<user>/<disco>/recomp/ps1-tools
# Depois: export PSX_TOOLS=<DESTINO> (ou edite config.sh) e ". <DESTINO>/env.sh" antes de cmake/ninja/gcc/pkg-config.
# NUNCA usa sudo nem apt install/upgrade: os pacotes -dev são baixados (apt-get download) e extraídos (dpkg -x)
# no sysroot; os pacotes que já existem no sistema não são tocados.
# Testado só no Ubuntu 24.04 (x86-64). Em outra versão, a lista de pacotes pode mudar: o script avisa o que faltar.
set -euo pipefail
D=${1:?uso: setup-ambiente.sh <DESTINO no disco externo>}
mkdir -p "$D"; D=$(cd "$D" && pwd)
case "$D" in /|/usr*|/home|/opt*|/var*) echo "DESTINO no disco do sistema ($D): escolha um caminho no disco externo"; exit 1;; esac
ROOT=$D/sysroot/root; DEBS=$D/sysroot/debs; mkdir -p "$ROOT" "$DEBS" "$D/sysroot/toollib"
export PIP_CACHE_DIR=$D/.cache/pip TMPDIR=$D/.tmp; mkdir -p "$PIP_CACHE_DIR" "$TMPDIR"   # caches fora de ~/.cache e /tmp

echo "== 1. Pré-requisitos do sistema (não são instalados por este script)"
falta=0
for c in gcc g++ make git python3 apt-get dpkg; do command -v $c >/dev/null || { echo "  FALTA: $c"; falta=1; }; done
python3 -c 'import venv, ensurepip' 2>/dev/null || { echo "  FALTA: python3-venv (módulo venv/ensurepip)"; falta=1; }
[ $falta = 0 ] || { echo "Peça ao dono da máquina para instalar o que falta (são ferramentas básicas)."; exit 1; }
echo "  gcc $(gcc -dumpversion), python $(python3 -V | cut -d' ' -f2)"

echo "== 2. venv com cmake, ninja e capstone ($D/tools-venv)"
[ -x "$D/tools-venv/bin/python" ] || python3 -m venv "$D/tools-venv"
"$D/tools-venv/bin/pip" install -q --upgrade pip
"$D/tools-venv/bin/pip" install -q cmake==4.5.1 ninja==1.13.2 capstone==5.0.9

echo "== 3. Pacotes -dev para o SDL3 e o runtime (só os que o sistema não tem)"
# Lista do título A (sysroot/novos.txt + novos2.txt + xdotool), sem ccache/libhiredis (quebram o build) e sem clang (opcional).
PKGS="libasound2-dev libblkid-dev libdbus-1-dev libdrm-dev libegl-dev libegl1-mesa-dev libgbm-dev libgirepository-2.0-0
libgl-dev libgl1-mesa-dev libgles-dev libgles1 libglib2.0-dev libglib2.0-dev-bin libglvnd-core-dev libglvnd-dev libglx-dev
libmount-dev libopengl-dev libpciaccess-dev libpcre2-dev libpcre2-posix3 libpkgconf3 libpulse-dev libselinux1-dev
libsepol-dev libudev-dev libwayland-bin libwayland-dev libxcursor-dev libxext-dev libxfixes-dev libxi-dev libxinerama-dev
libxkbcommon-dev libxrandr-dev libxrender-dev libxss-dev libxtst-dev pkg-config pkgconf pkgconf-bin python3-packaging
uuid-dev wayland-protocols xdotool libxdo3"
disp=""; for p in $PKGS; do apt-cache show "$p" >/dev/null 2>&1 && disp="$disp $p" || echo "  aviso: pacote não existe nesta versão: $p"; done
# Simulação: "Inst nome (versão" = pacote NOVO; "Inst nome [versão-antiga]" = atualização do sistema (ignorada, não mexe no sistema)
novos=$(apt-get -s install $disp 2>/dev/null | awk '/^Inst / && $3 !~ /^\[/ {print $2}' | grep -vE '^(ccache|libhiredis)' || true)
echo "  $(echo $novos | wc -w) pacotes novos para o sysroot"
cd "$DEBS"
for p in $novos; do ls "${p}"_*.deb >/dev/null 2>&1 || apt-get download "$p" >/dev/null 2>&1 || echo "  falhou download: $p"; done
for f in "$DEBS"/*.deb; do dpkg -x "$f" "$ROOT"; done     # aspas: nomes com %3a

echo "== 4. Ajustes do sysroot"
for dir in "$ROOT/usr/lib/x86_64-linux-gnu/pkgconfig" "$ROOT/usr/lib/pkgconfig" "$ROOT/usr/share/pkgconfig"; do
  [ -d "$dir" ] && sed -i "s#=/usr#=$ROOT/usr#g" "$dir"/*.pc 2>/dev/null || true
done
# symlinks .so de desenvolvimento que apontam para bibliotecas que só existem no sistema
n=0; for l in "$ROOT"/usr/lib/x86_64-linux-gnu/*.so; do
  [ -L "$l" ] && [ ! -e "$l" ] || continue
  t=$(basename "$(readlink "$l")"); [ -e "/usr/lib/x86_64-linux-gnu/$t" ] && ln -sf "/usr/lib/x86_64-linux-gnu/$t" "$l" && n=$((n+1))
done; echo "  $n symlinks religados ao sistema"
[ -e "$ROOT/usr/lib/x86_64-linux-gnu/libpkgconf.so.3" ] && ln -sf "$ROOT/usr/lib/x86_64-linux-gnu/libpkgconf.so.3" "$D/sysroot/toollib/libpkgconf.so.3"
rm -f "$ROOT/usr/bin/ccache"

echo "== 5. env.sh"
cat > "$D/env.sh" <<EOF
# Ambiente do psxrecomp: ferramentas e sysroot fora do disco do sistema (gerado por setup-ambiente.sh em $(date +%F)).
P="$D"
R="\$P/sysroot/root"
export PATH="\$P/tools-venv/bin:\$R/usr/bin:\$PATH"
export PKG_CONFIG_PATH="\$R/usr/lib/x86_64-linux-gnu/pkgconfig:\$R/usr/lib/pkgconfig:\$R/usr/share/pkgconfig"
export CMAKE_PREFIX_PATH="\$R/usr"
export C_INCLUDE_PATH="\$R/usr/include:\$R/usr/include/x86_64-linux-gnu:\$R/usr/include/dbus-1.0:\$R/usr/lib/x86_64-linux-gnu/dbus-1.0/include"
export CPLUS_INCLUDE_PATH="\$C_INCLUDE_PATH"
export LIBRARY_PATH="\$R/usr/lib/x86_64-linux-gnu"
export LD_LIBRARY_PATH="\$P/sysroot/toollib:\${LD_LIBRARY_PATH:-}"
export PIP_CACHE_DIR="\$P/.cache/pip"
EOF

echo "== 6. Teste"
. "$D/env.sh"
echo "  cmake $(cmake --version | head -1 | awk '{print $3}'), ninja $(ninja --version)"
for m in x11 xext xrandr xcursor xi xtst wayland-client xkbcommon alsa libudev dbus-1 egl gl; do
  pkg-config --exists $m && printf "  ok %s\n" $m || printf "  FALTA pkg-config: %s\n" $m
done
echo "Pronto. Use: export PSX_TOOLS=$D   (lido por config.sh e novo-projeto.sh)"
