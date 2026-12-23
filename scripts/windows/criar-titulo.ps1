# Etapa 2: psxrecomp fixado, patches, title.py add e patch do recomp-ui. Uso: .\criar-titulo.ps1 [-SoBaixar]
# -SoBaixar para depois dos patches; rodar de novo continua dali.
param([switch]$SoBaixar)
. "$PSScriptRoot\env.ps1"
$ErrorActionPreference='Continue'
function Parar($m){ "$(Get-Date -Format HH:mm:ss) FALHOU $m"; exit 1 }
if (-not (Test-Path "$J\baixado.ok")) {
if (Test-Path $J) { Parar "$J ja existe" }
New-Item -ItemType Directory $J | Out-Null; Set-Location $J
"$(Get-Date -Format HH:mm:ss) clone do psxrecomp"
git init -q; git config core.autocrlf false
git -c core.autocrlf=false submodule add -q https://github.com/RetroPortingToolKit/psxrecomp.git psxrecomp; if ($LASTEXITCODE) { Parar 'clone' }
git -C psxrecomp config core.autocrlf false
git -C psxrecomp checkout -q a4243da598516bf9db6447cab104d4cf5555e95e; if ($LASTEXITCODE) { Parar 'checkout' }
git add psxrecomp
foreach ($n in 'runtime-crash-fixes','fps-osd-frametime','pgo-consistent-debug-tools','pgo-atomic-counters','present-self-heal-whole-present','gpu-draw-pacing','aot-extent-duplicate-name','display-aspect-fps','openbios-initgun2') {
  git -C psxrecomp apply --check "$P\patches\$n.patch"; if ($LASTEXITCODE) { Parar $n }
  git -C psxrecomp apply "$P\patches\$n.patch"; "patch OK $n"
}
git submodule update --init --recursive; if ($LASTEXITCODE) { Parar 'submodulos' }
Set-Content "$J\baixado.ok" ok
}
if ($SoBaixar) { "$(Get-Date -Format HH:mm:ss) baixado"; exit 0 }
Set-Location $J; Remove-Item "$J\baixado.ok"
"$(Get-Date -Format HH:mm:ss) title.py add"
python -u psxrecomp\tools\title.py add --project-root . --disc $CUE --jobs 2; if ($LASTEXITCODE) { Parar 'title.py add' }
# O add traz o recomp-ui mais novo; fixar a versao testada com o a4243da5.
git -C recomp-ui checkout -q ca9e30287f74ba1dd6da580dfe318e1f58284e2b; if ($LASTEXITCODE) { Parar 'checkout do recomp-ui' }
git -C recomp-ui submodule update --init --recursive -q; git add recomp-ui
git -C recomp-ui apply --check "$P\patches\recomp-ui-display-aspect-fps.patch"; if ($LASTEXITCODE) { Parar 'patch do recomp-ui' }
git -C recomp-ui apply "$P\patches\recomp-ui-display-aspect-fps.patch"
"$(Get-Date -Format HH:mm:ss) titulo criado"
