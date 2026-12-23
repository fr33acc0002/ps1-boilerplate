# 03. Desempenho: o que rende, o que não rende e como agrupar

> **Antes de otimizar, medir o `quick`.** No título C (AMD 4700S + RX 6600) ele já segura 59,94 fps, com p99 de 17,9 a 19 ms, e nada deste documento foi necessário. As medições param no limite do jogo, então não mostram a folga. A receita abaixo é para máquina fraca ou jogo que fica abaixo do alvo.

Base: `ps1-police-chases/docs/performance/` (frentes 01–11, de 21/12/2026) e `ps1-metal-slug1/title-a/docs/PERFORMANCE_DIAGNOSIS.md` / `optimize.md`. Máquina: i5-8265U (15 W compartilhados com a GPU), Ubuntu 24.04, GNOME no Wayland (a SDL3 roda via XWayland).

## Resultado do título B: de 25–29 para ~57 q/s em jogo (~96% de 60)
| Técnica | Ganho em jogo | Custo | Veredito |
|---|---|---|---|
| Cache AOT do motor (código nativo de 25% para 99,9%, título A) | ~9 → ~36 q/s | ~1 h de gcc | **obrigatório** |
| `RelWithDebInfo` em vez de Debug (título A) | 9 → 23 q/s | 0 | **obrigatório** |
| Resolução interna 1x (`PSX_INTERNAL_RESOLUTION=1x`) | ~23 → 36 q/s (título A) | 0 | **sempre** numa CPU fraca |
| Máquina limpa: sem cluster `kind`/VLC, na tomada | +25–40% | 0 | **sempre** |
| Bateria em vez de tomada | **−40%** (CPU limitada a ~1,8 GHz) | — | medir só na tomada |
| Render thread (`PSX_RENDER_THREAD=1`) | +9% | 0 | **sempre** |
| Perfil `performance` (`powerprofilesctl`) | ~+3% | 0 | opcional |
| Release sem anéis de diagnóstico | +3–4% | build release | no build final |
| PGO (gcc, treino do framework) | +6% | ~30 min | no build final |
| PGO treinado com partida real | +1,9% sobre o PGO | +20 min | no build final |
| **LTO no runtime (`PSX_RUNTIME_IPO=ON`)** | **+10,5%** | ~0 a mais junto com o PGO | **o maior ganho de compilador** |
| `PSX_VSYNC=0` | evita travar a 1 q/s com a janela oculta; talvez acelere (não isolado) | 0 | usar no lançador e no bench |
| `-O3` no runtime | 0 | build | pular |
| `-O3 -march=native` no cache do jogo | +0,8% (ruído) | +49 min de gcc e 7,5 GB de RAM | **pular** |
| `-march=native` no runtime | não medido; o gcc recusa o perfil antigo | treinar de novo | opcional |
| Chamadas nativas diretas (`PSX_NATIVE_STATIC_CALLS`/`TAIL_CHAINS`) | 0 se o motor roda do cache AOT (os shards são excluídos por `!PSX_OVERLAY_DLL_BUILD`) | ~1 h | pular |
| `idle_skip` (`PSX_IDLE_SKIP=1`) | 0 | 0 | pular; a versão `EXT` exige sites auditados no `game.toml` (ajuste por jogo, só com aprovação) |
| Resolução 4x | 36 → 23 q/s (título A) | — | evitar |

**Por que o LTO rende e o `-O3` não:** o gargalo é o próprio motor de emulação. No perfil do título B, ciclos/timers ficaram em ~26%, despacho em ~14%, memória em ~11%, código do jogo em 13–35% e GPU em 1%. São muitas funções pequenas, espalhadas por arquivos diferentes do runtime, e só o LTO permite embuti-las entre arquivos. O código do jogo é dominado por acesso à memória emulada, sem laços vetorizáveis.

**No Windows com clang, sem PGO (título F, build `quick`):** no mesmo trecho da fase, de 55 a 57 para 59,6 a 59,9 vblanks/s. Uma comparação, sem as 3 rodadas alternadas; o teto é 60. Já ligado em `scripts/windows/build-quick.ps1`.

**99% nativo não garante velocidade.** São duas medidas diferentes; meça as duas.

## Agrupamento: só 3 compilações demoradas por projeto
1. **Todos os patches de núcleo antes do primeiro build** (`02-fluxo-de-construcao.md` §3).
2. **`quick`**: colocar o jogo de pé.
3. **Cache AOT `-O2`, uma vez**, quando o registro estiver maduro (motor, menu e uma partida). Depois, só copiar a pasta `cache/`.
4. **Build final de uma vez** (`scripts/build-final.sh`, ~40 min): release + sem anéis (`template/title-rel-norings.toml`: `release_tcp_debug=true`, `release_diag_rings=false`) + `-DPSX_RUNTIME_IPO=ON` + PGO `generate` → treino de partida real (`scripts/pgo_train_real.py`, 2×180 s) → PGO `use`.
5. Medir o final contra o `quick` na mesma rodada (`scripts/rodada.sh`). Só testar flags isoladas se o resultado ficar abaixo do esperado.

## Armadilhas do PGO com gcc (versão `a4243da5`)
- O treino do framework compilava com `PSX_DEBUG_TOOLS=ON` e a otimização com `OFF`, e o gcc recusa o perfil (`coverage-mismatch`). Corrigido em `patches/pgo-consistent-debug-tools.patch`.
- O runtime é multithread: sem `-fprofile-update=atomic`, aparece "corrupted value profile". Corrigido em `patches/pgo-atomic-counters.patch`.
- **Copiar o cache AOT para o build de PGO antes do treino**; sem ele, o perfil é do interpretador.
- Qualquer mudança de código ou de flags (até `-march=native`) invalida os `.gcda` daquele arquivo, e é preciso treinar de novo. Os nomes dos `.gcda` codificam o caminho do build: para reaproveitar perfis em outro diretório, renomear `#<build-antigo>#` → `#<build-novo>#`.
- O build instrumentado roda a ~10 q/s (o LTO instrumentado, um pouco menos): cada rodada de treino leva ~12–15 min.
- O treino do framework (`psxrecomp_cli.py rebuild --force-pgo`) roda sem controle e só vê intro e demonstração. O treino com partida real (bot pelo TCP) é melhor e é a base do LTO.
- O PGO otimiza o que o treino viu: com treino de partida, o jogo ganha e o boot perde ~4%.

## Regras de medição
- Medir **em partida**, nunca em menu, pausa, diálogo ou vídeo. Separar boot e jogo.
- **Mesma rodada, 3 execuções alternadas** (A, B, A, B, A, B). O ruído entre sessões chega a ±4 q/s, e entre execuções iguais a até ~15%.
- **Um cliente TCP por vez.** Monitor consultando o jogo durante o bench quebra as respostas.
- **Janela visível ou `PSX_VSYNC=0`.** Com a janela oculta e o vsync ligado, o XWayland completa o Present a ~1 Hz e o jogo cai para 1 q/s com a CPU parada. Uma execução com `perf` p50 ≈ 1.000.000 µs é inválida.
- Conferir antes de medir: `cat /sys/class/power_supply/ADP1/online` (1 = tomada), `pgrep vlc`, `kind get clusters`, load average.
- Processos abertos pelo agente podem herdar nice 5: medir com `systemd-run --user --wait --pipe --quiet -E PATH=… -E LD_LIBRARY_PATH=… <cmd>`.
- Pausa reversível para medir: `kill -STOP/-CONT` (VLC), `docker pause/unpause` (nós do kind), `powerprofilesctl`, com `trap restore EXIT`.
- **O perfil diagnostica, não estima ganho:** os anéis pareciam custar 7% no perfil e valeram 3% medidos.
- Critério de adoção: ≥ 2% em jogo e sem travamento.
- Descartar driver/GPU: `--renderer software` contra `opengl` na mesma cena; se derem igual, o gargalo é a CPU. O `quick` vem com `PSX_ENABLE_VULKAN=OFF` e `--renderer vulkan` cai para OpenGL em silêncio.

## Benchmark determinístico (`scripts/bench.py`)
- S1: boot sem entrada, do quadro 300 ao 2700 (o contador `frame` conta vblanks: quadros/s ÷ 60 = velocidade relativa).
- Navegação até a partida **guiada pela tela** (largura do `screenshot`: no título B, menu 640 e partida 384). Aborta se a tela não for a esperada. **Nunca segurar X numa tela desconhecida** (pode cair num SAVE); conferir o hash de `saves/card1.mcd`.
- Intro/FMV sincroniza pelo relógio real (áudio): esperas longas caem no **modo demonstração**, que precisa ser tratado (no título B: Start → PAUSE → 2× baixo → X em QUIT).
- S2: em jogo, 1.200 quadros com entrada fixa. Registra `perf`, frequência da CPU e `% nativo`.

## Perfil de CPU sem sudo (`perf_event_paranoid=4`, `ptrace_scope=1`)
- Primeiro, o amostrador embutido: comando TCP `host_profile` + `psxrecomp/tools/host_profile.py --port 4370 --exe <exe> --frames N` (precisa dos anéis).
- Alternativa: o jogo **dentro** do gdb (pai-filho é permitido) + `kill -USR2` + `handle SIGUSR2 stop print nopass` + `thread apply all bt` (`scripts/stall.gdb`). **No gdb, `noprint` implica `nostop`.**

## Medidor de fps (pedido fixo do usuário)
Canto superior esquerdo, fonte pequena, com o frametime ao lado: `patches/fps-osd-frametime.patch`, formato `Game NN FPS xx.x ms (max yy)  N.NNx`. Liga com a tecla F ou `PSX_FPS_TELEMETRY=1` (o `jogar.sh` do template já liga).
