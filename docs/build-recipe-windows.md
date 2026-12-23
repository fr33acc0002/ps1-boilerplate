# Receita no Windows (PowerShell)

Os comandos foram usados no título C em 22/12/2026 (Windows 11, AMD 4700S). Os modelos de `scripts/windows/` são versões genéricas dos scripts de lá: criaram do zero os títulos E e F.

## 1. Ferramentas (uma vez)
Portáteis, fora do C:. Lista, versão e SHA-256 do toolchain em `ambiente/4-maquina-windows-atual.md`. Nesta máquina já estão em `0recomp\ps1-tools`: `Toolchain`, `Python` (3.12) e `PortableGit`.

## 2. Pasta do projeto
Na pasta que contém `ps1-boilerplate` (o `novo-projeto.sh` é bash e não foi testado aqui):
```powershell
$B = "$PWD\ps1-boilerplate"; $D = "$PWD\ps1-title-d"
New-Item -ItemType Directory $D
Copy-Item "$B\patches", "$B\scripts", "$B\template" $D -Recurse
Copy-Item "$B\scripts\windows\*.ps1" $D
Set-Location $D
# editar env.ps1: $NOME e $CUE
. .\env.ps1
```
Não renomear a pasta depois do primeiro build.

## 3. psxrecomp fixado e patches
Os passos 3 e 4, até antes do build, estão em `.\criar-titulo.ps1`. À mão:
```powershell
New-Item -ItemType Directory $J; Set-Location $J
git init; git config core.autocrlf false
git -c core.autocrlf=false submodule add https://github.com/RetroPortingToolKit/psxrecomp.git psxrecomp
git -C psxrecomp config core.autocrlf false
git -C psxrecomp checkout a4243da598516bf9db6447cab104d4cf5555e95e
git add psxrecomp   # sem isto o title.py add volta para o commit mais novo e falha
foreach ($n in 'runtime-crash-fixes','fps-osd-frametime','pgo-consistent-debug-tools','pgo-atomic-counters','present-self-heal-whole-present','gpu-draw-pacing','aot-extent-duplicate-name','display-aspect-fps','openbios-initgun2') {
  git -C psxrecomp apply --check "$P\patches\$n.patch"; if (-not $?) { throw $n }
  git -C psxrecomp apply "$P\patches\$n.patch"
}
```

## 4. Título e build
```powershell
python psxrecomp\tools\title.py add --project-root . --disc $CUE --jobs 2
git -C recomp-ui checkout ca9e30287f74ba1dd6da580dfe318e1f58284e2b   # o add traz o mais novo
git -C recomp-ui submodule update --init --recursive; git add recomp-ui
git -C recomp-ui apply "$P\patches\recomp-ui-display-aspect-fps.patch"   # escrito para o ca9e3028
# title.toml: name = "<NOME do env.ps1>" em [title], senao o jogar.ps1 nao acha o .exe
& "$P\build-quick.ps1"
```
O `build-quick.ps1` liga o LTO do runtime (`-DPSX_RUNTIME_IPO=ON`; ganho em `03-desempenho.md`). Andamento de build e módulos: `scripts\andamento.ps1`.

## 5. Código nativo
Montar `aot\imagens.json` (formato no topo de `scripts\gerar_perfil_overlays.py`; como achar os endereços: `02-fluxo-de-construcao.md` §6b).
```powershell
python "$P\scripts\gerar_perfil_overlays.py" ($CUE -replace '\.cue$','.bin') aot\imagens.json aot\overlays.json
python psxrecomp\tools\aot_overlay_pipeline.py extract --profile aot\overlays.json --game-toml game.toml --recompiler psxrecomp\recompiler\build\psxrecomp-game.exe --work-dir build\aot-work --gcc (Get-Command gcc).Source --workers 2
python "$P\scripts\compilar_overlays.py"
```
O `extract` deve dizer `Verified N images / N recipes`. `$env:OVERLAY_JOBS=2` reduz os processos: cada um pode usar 3 GB.

Disco com várias faixas: o arquivo de dados é "... (Track 01).bin"; usar $CUE -replace '\.cue$',' (Track 01).bin'.

## 6. Jogar e medir
```powershell
& "$P\jogar.ps1"              # abre o launcher; PLAY inicia o jogo
& "$P\jogar.ps1" -Direto      # entra direto no jogo
& "$P\jogar.ps1" -Debug4370   # com o servidor de depuração
python "$P\scripts\medir_nativo.py" 10 partida
python "$P\scripts\dbgw.py" dma_hold_stats "screenshot path=D:/pasta/tela.png"
```
`native_lists` tem de ser 0; se não for, o patch 6 não entrou no build.

Widescreen e opções do menu: `09-widescreen-e-menu.md`.

## Cuidados do Windows
- **HD USB:** com um build lendo o disco, o jogo leva mais de 50 s para abrir, parado em espera de disco. Não é travamento. Não medir nem testar durante um build.
- **Carregar `env.ps1` em toda sessão:** sem ele, "Python não foi encontrado".
- **PowerShell 5.1 remove as aspas de JSON** nos argumentos: usar `dbgw.py`, não `dbg.py`.
- **`$p` e `$P` são a mesma variável** no PowerShell: não usar `$p` em laços.
- **CMake pode achar outro Python** pelo registro do Windows: `env.ps1` define `Python3_ROOT`.
- **`core.autocrlf=false` no clone**, para os patches aplicarem.
- **`quit` pode responder `emu busy or frozen`** e o jogo fechar mesmo assim: conferir pelo PID.
- **Espaço:** o título C deixou o D: com cerca de 6 GB livres, partindo de 8,8 GB com ferramentas, build e cache incluídos.
