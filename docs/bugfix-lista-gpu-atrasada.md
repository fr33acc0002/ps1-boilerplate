# Bug: menu de pausa sem texto (item acrescentado à lista da GPU depois do envio)

**Situação:** **corrigido em 22/12/2026** e conferido no jogo.

## Sintoma
Na partida, Start abre a pausa: moldura e placar aparecem, mas as opções (continuar, regras, opções, trocar arena, sair) não.

## O que foi descartado (com medida)
| Hipótese | Verificação | Resultado |
|---|---|---|
| Código nativo dos overlays | pausa com `overlay_native_off` | mesmo defeito |
| Renderizador OpenGL | reabrir com `--renderer software` | mesmo defeito |
| Código ou textos corrompidos | RAM comparada com o disco | jogo e motor idênticos |
| Fonte ou paleta ausente na VRAM | `vram_peek` da textura e do CLUT | presentes |
| Letras não geradas | `fntrace` e pacotes na RAM | geradas, com cor e posição certas |
| Letras desenhadas e cobertas | busca nos dois framebuffers | nunca desenhadas |

## Causa
O jogo troca de quadro assim: `DrawOTag` (envia a lista) e **depois** a lógica da pausa encadeia as letras no **fim dessa mesma lista**. No console isso funciona: a GPU ainda está pintando a cena e o DMA só alcança o fim da lista mais tarde.

O núcleo (`runtime/src/dma.c`) percorria a lista inteira dentro da escrita que a inicia, com a CPU parada. As letras chegavam depois do fim.

## Correção (núcleo, sem nada específico do jogo)
- `runtime/include/gpu_draw_cost.h` (novo): tempo de pintura por comando. Os custos vêm do Beetle PSX, são aproximados e formam um limite inferior.
- `runtime/src/gpu.c`: soma o custo dos comandos executados.
- `runtime/src/dma.c`: o percurso espera a pintura de cada nó antes de ler o próximo. A CPU só fica presa enquanto há palavras trafegando.
- `cmake/psx_frame_submission.cmake`: opção `PSX_GPU_DRAW_PACING` (ligada). Ela substitui o envio nativo em bloco (`PSX_NATIVE_FRAME_SUBMISSION`).
- `runtime/tests/test_dma_gpu_draw_pacing.c` (novo): item encadeado depois do envio tem de ser desenhado.

## Risco conhecido
O núcleo segurava a CPU por causa da abertura da BIOS SCPH1001, que reescreve pacotes logo após o envio. Usamos OpenBIOS; **a SCPH1001 não foi testada com esta mudança**.

## Validação
- Pausa com todas as opções visíveis. O título RULES e a seta das instruções, que também faltavam, voltaram.
- Partida: 59,94 fps, p99 17,9 ms, máximo 21 ms, 99,25% nativo (antes: 59,94 fps, p99 19,2 ms, máximo 26 ms, 99,45%). Uma medição de cada, sem rodadas alternadas: serve para dizer que não piorou de forma visível, não que melhorou.
- Teste `test_dma_gpu_list_cpu_hold.py` (O0/O2), com o caso novo: passa.
- Conferir se a correção está ativa: `dma_hold_stats` tem de mostrar `native_lists: 0`. `dma.c` é compilado dentro de `dma_media_jobs.c`; por isso a definição é do alvo, não do arquivo.
- Patch: `patches/gpu-draw-pacing.patch`, aplicado depois dos outros cinco.
