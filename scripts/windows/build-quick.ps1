# Build quick (RelWithDebInfo + LTO no runtime, 2 jobs) + controles. Uso: .\build-quick.ps1  (feche o jogo antes)
. "$PSScriptRoot\env.ps1"
Set-Location $J
$disco = "disc\$(Split-Path $CUE -Leaf)"
"$(Get-Date -Format HH:mm:ss) inicio"
python -u psxrecomp\tools\title.py build --project-root . --mode quick --jobs 2 "--cmake-arg=-DCMAKE_BUILD_TYPE=RelWithDebInfo" "--cmake-arg=-DPSX_RUNTIME_IPO=ON" --disc $disco
if ($LASTEXITCODE -ne 0) { "$(Get-Date -Format HH:mm:ss) FALHOU build quick (codigo $LASTEXITCODE)"; exit 1 }
Copy-Item "$P\template\docs\controles\*" "$J\build\quick\" -Force
Get-ChildItem "$J\build\quick" -Filter *.exe | ForEach-Object { "$($_.Name) $([math]::Round($_.Length/1MB,1)) MB" }
"$(Get-Date -Format HH:mm:ss) build quick OK"
