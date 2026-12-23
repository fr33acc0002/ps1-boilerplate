# Situacao curta dos processos longos. Uso: andamento.ps1 [segundos de espera] [texto que encerra a espera]
param([int]$Espera = 0, [string]$Ate = 'quick OK|FALHOU')
$P = Split-Path $PSScriptRoot; $J = "$P\$((Get-Content "$P\env.ps1") -match '^\$NOME' -replace '^.*?''([^'']+)''.*$','$1')"
# le so os ultimos 64 KB: o log do codigo nativo passa de 80 MB
function Read-Shared($f) {
  if (-not (Test-Path $f)) { return '' }
  $s = [IO.File]::Open($f, 'Open', 'Read', 'ReadWrite'); if ($s.Length -gt 65536) { [void]$s.Seek(-65536, 'End') }; $r = New-Object IO.StreamReader($s); $t = $r.ReadToEnd(); $r.Close(); $t
}
function Get-LastLine($f) { $l = (Read-Shared $f).TrimEnd() -split "`n" | Select-Object -Last 1; if ($l) { $l.Substring(0, [math]::Min(150, $l.Length)).Trim() } }
$fim = (Get-Date).AddSeconds($Espera)
while ((Get-Date) -lt $fim -and ((Read-Shared "$P\tmp\build.log") + (Read-Shared "$P\tmp\aot.fim")) -notmatch $Ate) { Start-Sleep 3 }
$n = 0; if (Test-Path "$J\build\quick\.ninja_log") { Copy-Item "$J\build\quick\.ninja_log" "$P\tmp\ninja.txt"; $n = [IO.File]::ReadAllLines("$P\tmp\ninja.txt").Count - 1 }
"$(Get-Date -Format HH:mm:ss) build: $n itens prontos | $(Get-LastLine "$P\tmp\build.log")"
if (Test-Path "$P\tmp\build.err") { "  $(Get-LastLine "$P\tmp\build.err")" }
"aot: $(@(Get-ChildItem "$J\build\aot-parts" -Recurse -Include *.dll -ErrorAction SilentlyContinue).Count) dll | $(Get-LastLine "$P\tmp\aot.log")"
(Get-Process clang, clang++, ninja, python, git, gcc, cc1 -ErrorAction SilentlyContinue | Group-Object Name | ForEach-Object { "$($_.Name)=$($_.Count)" }) -join ' '
