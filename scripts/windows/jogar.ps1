# Abre o launcher (controle, mods, Settings); PLAY inicia o jogo.
# Uso: .\jogar.ps1 [-Direto] [-Build quick] [-Debug4370]   (-Direto e -Debug4370 pulam o launcher)
param([string]$Build = 'quick', [switch]$Debug4370, [switch]$Direto)
. "$PSScriptRoot\env.ps1"
$dir = "$J\build\$Build"
if (-not (Test-Path "$dir\$NOME.exe")) { throw "sem executavel em $dir (rode .\build-quick.ps1)" }
if (Get-Process $NOME -ErrorAction SilentlyContinue) { throw 'o jogo ja esta aberto (uma instancia por vez)' }
# O medidor de fps fica em Settings > Display > Frame counter; a variavel venceria essa escolha.
if ($Debug4370) { $env:PSX_FPS_TELEMETRY = '1' } else { Remove-Item Env:PSX_FPS_TELEMETRY -ErrorAction SilentlyContinue }
$menu = if ($Direto -or $Debug4370) { '--no-launcher' } else { '--launcher' }
$opts = @($menu, '--disc', "`"$J\disc\$(Split-Path $CUE -Leaf)`"")
if ($Debug4370) { $env:PSX_DEBUG_SERVER = '1'; $opts += '--debug-port', '4370' }
$logs = "$P\tmp"; New-Item -ItemType Directory -Force $logs | Out-Null
$game = Start-Process "$dir\$NOME.exe" -ArgumentList $opts -WorkingDirectory $dir -PassThru `
  -RedirectStandardOutput "$logs\jogo.out" -RedirectStandardError "$logs\jogo.err"
Set-Content -LiteralPath "$logs\game.pid" -Value $game.Id
"jogo aberto, PID $($game.Id)"
