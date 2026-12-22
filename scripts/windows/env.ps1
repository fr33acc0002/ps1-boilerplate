# Ambiente do projeto no Windows. Uso: . .\env.ps1  (em toda sessao nova do PowerShell)
# Copiar para a raiz do projeto e ADAPTAR as duas linhas abaixo.
$NOME = 'title-x'                       # ADAPTAR: nome generico, igual ao da pasta do titulo
$CUE = 'D:\caminho\do\jogo.cue'         # ADAPTAR
$P = $PSScriptRoot
$J = "$P\$NOME"
if ($env:PSX_TOOLS) { $T = $env:PSX_TOOLS } else { $T = "$(Split-Path $P)\ps1-tools" }
$env:PSXRECOMP_TOOLCHAIN_DIR = "$T\Toolchain"
$env:Path = "$T\Toolchain\bin;$T\Python;$T\PortableGit\cmd;$T\PortableGit\bin;$env:Path"
$env:PYTHONUTF8 = '1'
$env:Python3_ROOT = "$T\Python"        # sem isto o CMake pode achar outro Python pelo registro do Windows
$env:CCACHE_DIR = "$T\ccache"; $env:CCACHE_MAXSIZE = '1G'   # cache fora do C:
