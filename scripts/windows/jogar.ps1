# Abre o jogo com o medidor de fps ligado. Uso: .\jogar.ps1 [-Build quick] [-Debug4370]
param([string]$Build = 'quick', [switch]$Debug4370)
. "$PSScriptRoot\env.ps1"
$dir = "$J\build\$Build"
if (-not (Test-Path "$dir\$NOME.exe")) { throw "sem executavel em $dir (rode .\build-quick.ps1)" }
if (Get-Process $NOME -ErrorAction SilentlyContinue) { throw 'o jogo ja esta aberto (uma instancia por vez)' }
$env:PSX_FPS_TELEMETRY = '1'
$opts = @('--no-launcher', '--disc', "`"$J\disc\$(Split-Path $CUE -Leaf)`"")
if ($Debug4370) { $env:PSX_DEBUG_SERVER = '1'; $opts += '--debug-port', '4370' }
$logs = "$P\tmp"; New-Item -ItemType Directory -Force $logs | Out-Null
$game = Start-Process "$dir\$NOME.exe" -ArgumentList $opts -WorkingDirectory $dir -PassThru `
  -RedirectStandardOutput "$logs\jogo.out" -RedirectStandardError "$logs\jogo.err"
Set-Content -LiteralPath "$logs\game.pid" -Value $game.Id
"jogo aberto, PID $($game.Id)"
