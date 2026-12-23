# Patches de núcleo do psxrecomp (base `a4243da5`)

Genéricos (valem para qualquer jogo) e escritos nos projetos A a E. Não contêm nada do disco nem da BIOS retail (o 10 altera a OpenBIOS, que é livre, licença MIT). **Verificado em 23/12/2026:** aplicam-se limpos, nesta ordem, sobre um `a4243da5` limpo; o patch 9, sobre um `recomp-ui` `ca9e30287f74ba1dd6da580dfe318e1f58284e2b` limpo.

Aplicar **todos antes do primeiro build** (de `title-X/`):
```sh
for p in runtime-crash-fixes fps-osd-frametime pgo-consistent-debug-tools pgo-atomic-counters present-self-heal-whole-present gpu-draw-pacing aot-extent-duplicate-name display-aspect-fps openbios-initgun2; do
  git -C psxrecomp apply --check "$PWD/../docs/patches/$p.patch" && git -C psxrecomp apply "$PWD/../docs/patches/$p.patch"; done
git -C recomp-ui apply "$PWD/../docs/patches/recomp-ui-display-aspect-fps.patch"   # depois do title.py add
```
Conferir: `git -C psxrecomp apply --check -R <patch>` não deve dar erro.

| Ordem | Patch | Arquivos | O que faz | Origem |
|---|---|---|---|---|
| 1 | `runtime-crash-fixes.patch` | 9 no `runtime/` | `InitHeap` do OpenBIOS como na retail (não grava em cima do código); desvio no delay slot na ordem do R3000A; comandos `depth_chain` e `interp_ds_xfer` | título A, crashes 1 e 2 |
| 2 | `fps-osd-frametime.patch` | `runtime/src/main.cpp` | medidor `Game NN FPS xx.x ms (max yy)  N.NNx`, no canto superior esquerdo | pedido do usuário |
| 3 | `pgo-consistent-debug-tools.patch` | `psxrecomp_cli.py` | o treino PGO compila com `PSX_DEBUG_TOOLS=OFF`, como a otimização; o treino liga `PSX_DEBUG_SERVER=1` | título B, issue #3 |
| 4 | `pgo-atomic-counters.patch` | `runtime/runtime.cmake` | `-fprofile-update=atomic` no PGO `generate` do gcc (runtime multithread) | título B, issue #3 |
| 5 | `present-self-heal-whole-present.patch` | `runtime/src/gpu_gl_renderer.c` | o self-heal de vsync mede a apresentação inteira; com a janela oculta no XWayland, desliga o vsync em vez de travar a 1 q/s | título B, issue #4 |
| 6 | `gpu-draw-pacing.patch` | `runtime/src/dma.c`, `gpu.c`, `runtime/include/gpu_draw_cost.h`, `cmake/psx_frame_submission.cmake`, testes | a lista da GPU espera o tempo de pintura e a CPU continua; itens encadeados depois do envio são desenhados. SHA-256 `da46f95bf20f8231a9280e6874bb567c26bb05ae9c6b6c0be047450ff0504f9c`. SCPH1001 não testada | título C, `docs/bugfix-lista-gpu-atrasada.md` |
| 7 | `aot-extent-duplicate-name.patch` | `tools/aot_overlay_pipeline.py` | dois trechos do mesmo arquivo com o mesmo endereço e tamanho deixam de parar o `extract` com `Duplicate configured source`. SHA-256 `c7b4c58293966e5a…` | título D |
| 8 | `display-aspect-fps.patch` | configurações do jogador em `runtime/` e `recompiler/`, `cmake/PsxTitle.cmake`, teste | linhas "Aspect ratio" (edita o mod do `widescreen_mod`; sem ele, não aparece) e "Frame counter" (`[video] show_fps`) em Settings > Display. SHA-256 `70967f172aedc274…` | título D, pedido do usuário |
| 10 | `openbios-initgun2.patch` | `bios/openbios.bin`, `bios/OpenBIOS.toml`, `cmake/psx_openbios_read_job.cmake`, doc e 3 testes | a OpenBIOS reconhece mais uma variante da biblioteca de pistola de luz (hash `75677f04`); sem isso, para com `Couldn't find C0 patch hash`. Gerado por `scripts/openbios_initgun2.py`. Aplicar antes do 9, no `psxrecomp`. SHA-256 `fe05337c05347bb9…` | título E |
| 9 | `recomp-ui-display-aspect-fps.patch` | **no `recomp-ui`**: `launcher_psx_settings.inc` | põe as duas linhas no topo do cartão Display. SHA-256 `2a490e0259a1b5a4…` | título D |

SHA-256 (16 primeiros dígitos): crash-fixes `efa7f5804834a837`, fps `8cd7bd015b36d29b`, pgo-debug `819c84c775fa0bd0`, pgo-atomic `a4449b7dce273bf4`, present `a740a22630476733`.

Opção de diagnóstico **sem patch publicado** (título B, frente 11): `PSX_OVERLAY_GCC_OPT` no `tools/compile_overlays.py` troca o `-O2` dos shards. Não rendeu; não reaplicar.

Se o upstream mudar: testar com `git worktree add /tmp/x <commit novo>` + `git apply --check`. Se algum patch já vier no upstream, o `--check` falha e o `--check -R` passa: nesse caso, pular esse patch.
