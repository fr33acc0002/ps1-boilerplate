# Ambiente 4: esta máquina Windows (sem Linux)

Avaliação de 22/12/2026. **Instalado, compilado e rodando no mesmo dia**; a receita está em `../build-recipe-windows.md`. As tabelas abaixo guardam o estado inicial; os resultados estão no fim. Fontes: inspeção da máquina e arquivos do psxrecomp no commit fixado `a4243da5`. Completa o `3-nova-maquina-linux-e-windows.md`.

## O que a máquina tem
| Item | Encontrado | Serve? |
|---|---|---|
| Sistema | Windows 11 Pro 22631, caminhos longos ligados | sim |
| CPU / RAM | AMD 4700S, 8 núcleos / 16 threads, 16 GB | sim |
| GPU | Radeon RX 6600 | sim |
| Disco D: (dados, NTFS) | **8,8 GB livres** | apertado, ver abaixo |
| Disco C: (sistema, NTFS) | 67 GB livres | regra do usuário: não instalar aqui |
| Python | só 3.9 (`py -3`); `python` é o atalho da Microsoft Store | **não**: o cache AOT exige 3.11+ |
| Git, bash do Git | ausentes | **falta** |
| CMake, Ninja, compilador, gdb | ausentes do PATH; sem `C:\msys64`, `D:\msys64` nem Visual Studio | **falta** |
| WSL | nenhuma distribuição listada; o `bash.exe` do System32 é só o do WSL | não usar |
| BIOS retail SCPH-1001 | não procurada | só o modo `release` exige |

## O que foi instalado
Tudo portátil, em `<raiz>\ps1-tools\`, sem instalador com privilégio:
1. **Toolchain** `cmake-clang-v1-windows-x64.zip`, release v1.0.14 do RetroPorting-Toolchains (200 MB compactado). Traz clang, CMake e Ninja. SHA-256: `28da9742385e7ff875b3d9311e8ed89dbdc84f27b6ecba2bc0d0acc11f6d2b4d`.
2. **PortableGit** (Git + bash).
3. **Python 3.12** portátil, só para este ambiente. O 3.9 do usuário fica como está.

Por sessão do PowerShell, com o `bin` do toolchain **primeiro** no PATH:
```powershell
$T = '<raiz>\ps1-tools'
$env:PSXRECOMP_TOOLCHAIN_DIR = "$T\Toolchain"
$env:Path = "$T\Toolchain\bin;$T\Python;$T\PortableGit\cmd;$env:Path"
```
Teste de carga antes de culpar o código: `psxrecomp-game --help` (o **recompilador**, nunca o jogo) deve sair com 0 e imprimir o uso. Saída diferente de 0 sem texto = DLL errada no PATH.

**Clang ou gcc?** Proposta: o ZIP com clang, recomendado pelo framework e pequeno. O custo é sair do que os títulos A e B validaram, que foi gcc. O plano B é o MSYS2 MinGW64 em `D:\msys64`, mais perto da receita antiga e maior.

**Espaço:** o tamanho de um build completo no Windows não foi medido. Conferir o D: depois do `quick` e antes do cache AOT; o build final acrescenta outra árvore.

## Diferenças em relação à receita Linux
| Item | No Windows |
|---|---|
| `setup_project.ps1` | citado no README e no GETTING_STARTED, mas **não existe** em `tools/new_project_layout/` no `a4243da5`. Usar `tools/title.py add` / `build` |
| `title.py add` | clona também o `recomp-ui` no HEAD, sem versão fixada: anotar o commit usado |
| `novo-projeto.sh` | bash; recusa destino existente e procura o `env.sh` do título A. Refazer os passos em PowerShell |
| 5 patches | SHA-256 iguais aos do `patches/README.md` e finais de linha LF. Usar `core.autocrlf=false` no clone. **Aplicação e compilação não testadas aqui** |
| `pgo-atomic-counters` | só altera o ramo gcc do `runtime.cmake`: sem efeito com clang |
| PGO com clang | suportado pelo CLI (`.profraw` + `llvm-profdata merge`). O `build-final.sh` foi escrito para gcc: adaptar. Conferir se o ZIP traz `llvm-profdata` |
| Cache AOT | gera `.dll` em `cache/<id>/gcc/win-x64/...`; os `.so` do Linux não servem. A doc usa `--gcc` com MinGW gcc; **com o clang do ZIP, não testado** |
| Seções demais no objeto (MinGW antigo) | `-Wa,-mbig-obj` |

## Scripts Python do boilerplate
| Script | Estado |
|---|---|
| `isols.py` | **testado no Windows**: `ls`, `cat`, `exehdr` e `xa` funcionam |
| todos os `.py` | a sintaxe passa no Python 3.9 |
| `psxtcp.py` | precisa de ajuste em `launch()` (`./EXE` relativo ao `cwd` e sem `.exe`), `freq_avg()` (lê `/proc/cpuinfo`) e `close()` (SIGTERM no Windows encerra à força; o caminho limpo é o `quit` por TCP) |
| `bench.py`, `nav.py`, `pgo_train_real.py` | dependem do `psxtcp.py`; execução não testada |
| `stall_capture.py`, `stall.gdb` | não servem (SIGUSR2) |
| `repro_hidden.py` | trata de um problema do XWayland; não se aplica |
| `*.sh` | dependem de bash, `/proc` ou `/sys`; portar os necessários |

## Ordem
1. Aprovar as instalações e o destino. 2. Extrair e testar as versões. 3. Clonar o psxrecomp no `a4243da5` e rodar `git apply --check` nos 5 patches. 4. Compilar o recompilador e testar o `--help`. 5. Só então o build `quick`.

## Resultado (22/12/2026)
| Dúvida | Resposta medida |
|---|---|
| Os patches compilam no Windows? | sim, os 5 originais e o sexto (`gpu-draw-pacing`), com clang 22.1.8 |
| O clang do ZIP serve para o cache AOT? | sim: 15/15 módulos, 255 s com 6 processos |
| Tempo do `quick` | cerca de 6 min do zero com 2 jobs; cerca de 110 s com ccache quente |
| Espaço | 6,54 GB livres depois do primeiro build; 6,1 GB depois do cache e dos rebuilds |
| Python | o CMake achava o 3.9 pelo registro: resolvido com `Python3_ROOT` no `env.ps1` |
| PowerShell 5.1 | remove aspas de JSON em argumentos: usar `scripts/dbgw.py` no lugar do `dbg.py` |
| `llvm-profdata` | presente no toolchain; PGO e LTO não testados |
