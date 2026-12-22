# Ambiente 3: máquina nova com Linux e Windows

Estratégia para quando a máquina nova tem (ou terá) **os dois sistemas**, seja em dual boot, seja Windows com WSL. O psxrecomp suporta Windows oficialmente (é o alvo de desenvolvimento do autor: `psxrecomp/README.md`, `docs/BUILDING.md`, `docs/GETTING_STARTED.md`, `docs/WINDOWS_TOOLCHAIN_TRAPS.md`). Mas **todo o nosso conhecimento dos títulos A e B veio do Linux**; o título C foi feito direto no Windows.

## Recomendação
1. **Fazer o recomp no Linux** (ambiente 2: `2-nova-maquina-linux.md`). É onde os scripts, as medições e os patches funcionam.
2. **Windows só para jogar ou para um port Windows**, depois que o título estiver estável no Linux: compilar o mesmo repositório do título no Windows (o código gerado e o `game.toml` são os mesmos; o cache AOT **não**, porque é `.so` ELF; no Windows vira DLL e precisa ser recompilado lá).

## Linux (na mesma máquina)
Igual ao ambiente 2. Num dual boot, guardar o ambiente (`PSX_TOOLS`) e os projetos numa partição de dados **ext4**; NTFS/exFAT perdem permissões de execução e symlinks (o sysroot depende de symlinks). Se a pasta tiver de ser lida pelos dois sistemas, guardar só os docs e o disco do jogo na partição compartilhada.

## Windows nativo
Ferramentas (do `psxrecomp/README.md`), instaladas **fora do C:** quando possível:
| Peça | Opção |
|---|---|
| Git + bash | Git for Windows (`winget install Git.Git`); o bash dele roda os scripts de setup do framework |
| Python 3 | `winget install Python.Python.3.12` (chamar como `py -3`, não `python`, se houver MSYS2/Cygwin no PATH) |
| Compilador + CMake + Ninja | **Recomendado:** pacote `cmake-clang-v1-windows-x64.zip` do RetroPorting-Toolchains, extraído numa pasta (ex.: `D:\RecompDev\Toolchain`), sem instalador; `$env:PSXRECOMP_TOOLCHAIN_DIR` e `$env:Path` apontando para ela. Alternativas: MSYS2 MinGW64 (`pacman -S mingw-w64-x86_64-toolchain ... cmake ninja ccache`) ou Visual Studio Build Tools 2022 |
| Rust | só para títulos com bancos de código comprimidos (`x86_64-pc-windows-gnu` no MinGW) |

Sem sudo no Windows = sem instalador com privilégio: o pacote ZIP do toolchain e o MSYS2 numa pasta de dados (`D:\msys64`) atendem à regra "não instalar no disco principal". Git e Python pelo winget vão para o C: por padrão; usar as versões portáteis se o usuário quiser tudo fora do C:.

Armadilhas (`psxrecomp/docs/WINDOWS_TOOLCHAIN_TRAPS.md`): pôr o `bin` do toolchain **primeiro** no PATH em toda shell (outra `libstdc++-6.dll` antes faz o binário sair sem mensagem, código `-1073741511` ou `127` no Git Bash); compilar em pasta curta (`C:\t\...`); testar `psxrecomp-game --help` **da ferramenta recompiladora** (não do jogo) antes de tudo.

## O que do boilerplate NÃO funciona no Windows (sem adaptação)
| Item | Por quê | Alternativa |
|---|---|---|
| `setup-ambiente.sh`, `env.sh`, sysroot | apt/dpkg, caminhos POSIX | toolchain ZIP ou MSYS2 |
| `novo-projeto.sh`, `jogar.sh`, `build-final.sh`, `rodada.sh` | bash + caminhos Linux | rodar no Git Bash/MSYS2 ajustando caminhos; o `setup_project.ps1` citado na doc do framework não existe no `a4243da5`, usar `tools/title.py` |
| `stall.gdb`, `stall_capture.py` (SIGUSR2, ptrace) | sinais POSIX | depurador do Visual Studio/WinDbg |
| `repro_hidden.py` e o patch 9c | problema específico do XWayland | patch inofensivo, mas o motivo não existe no Windows |
| Patches de núcleo | testados só com gcc/Linux | aplicar e **verificar** no Windows antes de confiar; os de PGO (`pgo-*`) supõem gcc (MinGW ok; MSVC usa outro PGO) |
| PGO/LTO | receitas gcc | MinGW gcc: mesmas flags; clang: `-fprofile-instr-generate`/`llvm-profdata`; MSVC: `/GL` + `/LTCG:PGI` |
| `psxtcp.py`, `bench.py`, `nav.py`, `isols.py`, `pgo_train_real.py` | Python puro + TCP | `isols.py` testado no Windows; `psxtcp.py` precisa de ajustes e os demais dependem dele (`4-maquina-windows-atual.md`) |

## WSL2 (Windows com Linux dentro)
Possível: o ambiente 2 dentro do WSL2 (Ubuntu 24.04) e o jogo pela WSLg. Mas: GPU via camada de tradução (desempenho de render pior), e o disco do Windows montado em `/mnt/c` é lento para build. Medidas de fps no WSL **não** comparam com Linux nativo. Bom para compilar, ruim para medir.

## Ordem sugerida numa máquina com os dois
1. Linux: ambiente 2, projeto novo, até o build final LTO+PGO e 15 min sem crash.
2. Commit do repositório do título (sem disco, sem BIOS, sem cache).
3. Windows: clonar o mesmo repositório, toolchain ZIP, build `quick`, cache AOT compilado lá, jogar.
4. Registrar no `../08-lacunas.md` o que funcionou no Windows (o título C já rodou lá).

## Estado
Avaliação da máquina Windows atual em `4-maquina-windows-atual.md` (22/12/2026). O build, os 6 patches e o cache AOT funcionaram no Windows com o título C: usar `../build-recipe-windows.md`. O que este arquivo diz sobre MSYS2, Visual Studio, WSL2 e PGO continua sendo plano, não receita testada.
