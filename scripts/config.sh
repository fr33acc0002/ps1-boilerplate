# Variáveis do projeto, lidas por todos os scripts (bash: ". config.sh"; Python: os.environ).
# Copiado para a raiz do projeto pelo novo-projeto.sh. PREENCHER os campos marcados.
RECOMP="${RECOMP:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"   # pasta-mãe do projeto (config.sh fica na raiz do projeto)
# Ambiente de build (sysroot + tools-venv + env.sh), sempre no disco externo. Máquina nova: scripts/setup-ambiente.sh <destino>.
export PSX_TOOLS="${PSX_TOOLS:-$RECOMP/ps1-metal-slug1}"
export PROJ="${PROJ:-$RECOMP/ps1-title-X}"            # PREENCHER: pasta do projeto (nome genérico)
export TITLE_DIR="$PROJ/title-x"                       # PREENCHER: repositório git do título
export EXE="${EXE:-NOME_DO_EXECUTAVEL}"                # PREENCHER: nome do binário em build/<modo>/ (o title.py deriva do nome do disco)
export CUE="${CUE:-../../disc/NOME_DO_DISCO.cue}"      # PREENCHER: relativo a build/<modo>/
export BIOS_RETAIL="${BIOS_RETAIL:-$RECOMP/ps1-metal-slug1/bios-ps1-backup/scph1001.bin}"   # só local, exigida pelo modo release
export PSX_PORT="${PSX_PORT:-4370}"
export SCRATCH="${SCRATCH:-$PROJ/tmp}"                 # logs, capturas e resultados de bench (fora do git)
export SYSROOT="$PSX_TOOLS/sysroot/root"
mkdir -p "$SCRATCH"
[ -f "$PSX_TOOLS/env.sh" ] || { echo "sem $PSX_TOOLS/env.sh: rode scripts/setup-ambiente.sh <destino> e exporte PSX_TOOLS"; return 1; }
. "$PSX_TOOLS/env.sh"
