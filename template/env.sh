# Ambiente de build compartilhado (sysroot + tools-venv), fora do disco do sistema. Usar: . ./env.sh
# PSX_TOOLS = pasta criada por ps1-boilerplate-v2/scripts/setup-ambiente.sh (nesta máquina: ../ps1-metal-slug1).
PSX_TOOLS="${PSX_TOOLS:-$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)/ps1-metal-slug1}"
. "$PSX_TOOLS/env.sh"
