# 04. Depuração: método, ferramentas e crashes já resolvidos

Base: `ps1-metal-slug1/title-a/docs/crash-fix-summary.md`, `bugfix-*.md` dos dois projetos e `referencia/ps1-licoes-recompilacao-estatica.md` §1, §3 e §4.

## Método (o que funcionou)
1. **Ler antes de supor:** `psx_last_run_report.json` (motivo, PC, instrução, bloco) e o fim do log.
2. **Medir com uma ferramenta de observação.** Se ela não existir, criá-la no runtime como comando TCP (regra 15). Cada avanço real veio de uma ferramenta; os palpites custaram builds inteiros (`build/tail` no título A).
3. **BIOS retail como oráculo:** rodar a mesma cena com `--bios <dump próprio>` separa bug do jogo/recompilador de diferença do OpenBIOS. Uma rodada confirmou o crash 1 em minutos.
4. **Código "estranho"? Comparar a RAM com o arquivo do disco.** Se diferir, alguém escreveu em cima: `wtrace_range` / `wtrace_dump` mostram quem (CPU ou DMA) e em que quadro.
5. **Corrigir na causa, no núcleo.** Aumentar o limite de recursão só esconderia o problema (e fere a regra -1).
6. **Jogar além do ponto antigo:** um bug pode esconder outro (o título A tinha dois em sequência).
7. **Bot de teste por TCP** (`press`, `set_input`) para repetir o cenário sem jogar à mão; **replays** (`saves/replays/*.psxrpl`, `PSX_REPLAY_FILE`, `PSX_REPLAY_FAST=1`, `PSX_REPLAY_VERDICT`) para voltar rápido ao ponto. Fechar o jogo pela janela: com SIGTERM o replay não foi gravado (título B, issue #2).
8. **Travamento com a CPU parada:** o jogo dentro do gdb (pai) + `SIGUSR2` → `thread apply all bt` em todas as threads (`scripts/stall.gdb`, `scripts/stall_capture.py`).
9. **Documentar na hora:** um `bugfix-<causa>.md` por bug + uma linha no `ISSUES.md`. A conversa é resumida várias vezes; os docs mantêm o fio.

## Servidor de debug TCP
`PSX_DEBUG_SERVER=1 … --debug-port 4370` (JSON por linha em 127.0.0.1). Na `a4243da5`: **uma conexão por comando** (reusar a conexão dá `BrokenPipe`) e **um cliente por vez**. Cliente: `scripts/dbg.py '{"cmd":"frame"}'`.

| Comando | Para quê |
|---|---|
| `frame`, `perf`, `vblank_rate` | quadro atual, fps e percentis, NTSC/PAL |
| `screenshot` | única forma de capturar a janela no Wayland (a largura identifica a tela). Às vezes devolve um quadro azul vazio |
| `dispatch_stats`, `overlay_loader_status`, `dirty_ram_stats` | fração nativa, cache carregado, instruções interpretadas |
| `read_ram`, `get_registers` | estado |
| `wtrace_range` / `wtrace_dump` | quem escreveu num endereço |
| `hle_dump` | chamadas à BIOS (HLE ou LLE) |
| `depth_chain` *(patch)* | profundidade de chamadas por quadro e cadeia aberta |
| `interp_ds_xfer` *(patch)* | contador de desvios no delay slot; prova que o patch está no binário |
| `fmv_state` | MDEC/XA ativos |
| `host_profile` | amostrador de CPU embutido |
| `press`, `set_input`, `clear_input` | controle por script (botões ativos em baixo, `07-controles.md`) |
| `quit` | fecha de forma limpa (grava os `.gcda` do PGO). Pode responder `emu busy or frozen` e fechar mesmo assim |
| `dma_hold_stats` | listas enviadas à GPU; `native_lists` tem de ser 0 com o patch 6 |
| `vram_peek` | confere textura e paleta na VRAM |
| `fntrace_arm` | rastreia uma função; o parâmetro é `target`, não `addr` |
| `overlay_native_off` | desliga o código nativo dos overlays, para separar bug do AOT de bug do núcleo |

## Crashes resolvidos (patch `runtime-crash-fixes.patch`; valem para qualquer jogo)
### `FATAL: dispatch recursion guard tripped` (título A, ~1 min de jogo)
- **Medição:** `depth_chain` mostrou cada entidade deixando um nível aberto até passar de 256. O `jal 0x80061CC8` caía numa função cujo prólogo tinha virado dados.
- **Causa:** `wtrace_range` apontou o `InitHeap` do OpenBIOS. O jogo chama `InitHeap(0x80061CC4)` colado no código. A BIOS retail só grava um zero e formata no primeiro `malloc` (que o jogo nunca chama); o OpenBIOS formatava na hora, gravando 8 bytes em cima do código.
- **Correção:** `bios_hle.c`, só para o OpenBIOS: adiar a formatação para o primeiro `malloc`, com o estado no savestate.
- **Lição:** a BIOS livre não equivale à retail nos efeitos colaterais de memória.

### `execution completed, PC=0` (título A, mais adiante)
- **Causa:** um `blez` no delay slot de um `beqz` (válido no R3000A). O interpretador tratava o caso como inválido e zerava o PC.
- **Correção:** `dirty_ram_interp.c` segue a ordem do hardware: executa A, avalia B (que está no slot de A), executa a instrução no destino de A (o slot de B) e segue para o alvo de B, se tomado, ou para o destino de A + 4.
- **Lição:** código carregado em runtime ou alterado na RAM cai no interpretador, e é ali que aparecem os casos raros de CPU.

### Travamento a 1 q/s com a janela oculta (título B, issue #4)
- **Sintoma:** jogo a ~1 q/s com a CPU parada; aparecia em benchmarks com a janela coberta ou minimizada.
- **Causa:** XWayland + Mesa DRI3 com vsync. O Present da janela oculta completa a ~1 Hz, e o bloqueio acontece no **primeiro desenho no back buffer** (`loader_dri3_get_buffers`), não na troca. O self-heal do framework só cronometrava o `SDL_GL_SwapWindow`.
- **Reprodução:** `scripts/repro_hidden.py` (minimiza com `xdotool`).
- **Correção:** `present-self-heal-whole-present.patch`. O self-heal mede da entrada da apresentação até o fim da troca; com três apresentações acima de 250 ms, desliga o vsync do driver. Resultado: 1,0 → ~36 q/s com a janela oculta. Contorno sem o patch: `PSX_VSYNC=0`.
- **Lição:** o primeiro ponto cronometrado (a pilha capturada) não bastou. O bloqueio muda de lugar conforme o tipo de quadro (vídeo × jogo); a medida tem de cobrir o trecho inteiro.

### Texto que some em menus (título C, patch `gpu-draw-pacing.patch`)
- **Sintoma:** pausa com moldura e sem as opções; outros textos e setas também faltavam.
- **Causa:** o jogo encadeia pacotes no fim de uma lista que já enviou à GPU. No console dá tempo, porque a GPU ainda está pintando. O núcleo lia a lista inteira no envio.
- **Correção:** a leitura da lista espera o tempo de pintura de cada nó, e a CPU continua rodando.
- **Como reconhecer:** os pacotes existem na RAM, com cor e posição certas, a textura está na VRAM, e nada aparece em nenhum dos dois framebuffers. Detalhes em `bugfix-lista-gpu-atrasada.md`.
- **Lição:** 99% nativo e 60 fps não provam que a imagem está completa.

### PGO recusado pelo gcc (título B, issue #3)
Ver `03-desempenho.md`, "Armadilhas do PGO".

## Em aberto nos projetos (pode reaparecer)
- Título A: sprites de soldados embaralhados (#11).
- Título B: replay não gravado ao encerrar com SIGTERM (#2).
- O `screenshot` às vezes devolve um quadro azul vazio.
