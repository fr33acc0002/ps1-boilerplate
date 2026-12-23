#!/bin/bash
# Cria um projeto PS1 novo a partir do boilerplate.
# Uso: novo-projeto.sh <nome-generico> <caminho do .cue>     ex.: novo-projeto.sh title-c "/.../jogo.cue"
# Cria recomp/ps1-<nome>/ com template + scripts e title-<x>/ com o psxrecomp fixado em a4243da5 e os 9 patches dele.
# NÃO roda o title.py add (faça depois de ler o disco: docs/02-fluxo-de-construcao.md §1-2).
set -e
NOME=$1; CUE=$2
[ -n "$NOME" ] && [ -f "$CUE" ] || { echo "uso: $0 <nome-generico> <.cue>"; exit 1; }
BP=$(cd "$(dirname "$0")/.." && pwd)
RECOMP=$(dirname "$BP")
PSX_TOOLS="${PSX_TOOLS:-$RECOMP/ps1-metal-slug1}"
[ -f "$PSX_TOOLS/env.sh" ] || { echo "sem $PSX_TOOLS/env.sh: rode $BP/scripts/setup-ambiente.sh <destino no disco externo> e exporte PSX_TOOLS=<destino>"; exit 1; }
P=$RECOMP/ps1-$NOME
[ -e "$P" ] && { echo "$P já existe"; exit 1; }
mkdir -p "$P"
cp -r "$BP/template/." "$P/"
mv "$P/gitignore" "$P/.gitignore.title"
cp "$BP"/scripts/*.py "$BP"/scripts/*.sh "$BP"/scripts/*.gdb "$P/"
sed -i "s#^export PSX_TOOLS=.*#export PSX_TOOLS=\"\${PSX_TOOLS:-$PSX_TOOLS}\"#; s#\$RECOMP/ps1-title-X#\$RECOMP/ps1-$NOME#; s#\$PROJ/title-x#\$PROJ/$NOME#" "$P/config.sh"
mkdir -p "$P/$NOME/docs"
mv "$P/docs/"* "$P/$NOME/docs/"; rmdir "$P/docs"; ln -s "$NOME/docs" "$P/docs" 2>/dev/null || true
mkdir -p "$P/$NOME/docs/patches"; cp "$BP"/patches/*.patch "$BP/patches/README.md" "$P/$NOME/docs/patches/"
mv "$P/.gitignore.title" "$P/$NOME/.gitignore"
mv "$P/title-rel-norings.toml" "$P/title-rel-rings.toml" "$P/$NOME/"
cd "$P/$NOME"
. "$PSX_TOOLS/env.sh"
git init -q
git submodule add -q https://github.com/RetroPortingToolKit/psxrecomp.git psxrecomp
git -C psxrecomp checkout -q a4243da598516bf9db6447cab104d4cf5555e95e
git add psxrecomp .gitignore
for p in runtime-crash-fixes fps-osd-frametime pgo-consistent-debug-tools pgo-atomic-counters present-self-heal-whole-present gpu-draw-pacing aot-extent-duplicate-name display-aspect-fps openbios-initgun2; do
  git -C psxrecomp apply --check "$PWD/docs/patches/$p.patch" && git -C psxrecomp apply "$PWD/docs/patches/$p.patch" && echo "patch OK: $p"
done
echo
echo "Projeto: $P"
echo "Próximos passos: preencher EXE/CUE em config.sh depois do 'title.py add'; ler o disco com isols.py;"
echo "  cd $P/$NOME && python3 psxrecomp/tools/title.py add --project-root . --disc \"$CUE\""
echo "  git -C recomp-ui checkout ca9e30287f74ba1dd6da580dfe318e1f58284e2b && git -C recomp-ui submodule update --init --recursive && git add recomp-ui"
echo "  git -C recomp-ui apply \"\$PWD/docs/patches/recomp-ui-display-aspect-fps.patch\"   (depois do add)"
echo "Sem commit: commitar só se o usuário pedir."
