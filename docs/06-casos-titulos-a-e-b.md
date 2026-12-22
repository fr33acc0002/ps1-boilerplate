# 06. Casos: títulos A e B

Resumo dos dois projetos, para estimar prazo e saber onde procurar detalhes.

## Título A (`ps1-metal-slug1/`, 17–19/12/2026): 2D, sprites
| Item | Valor |
|---|---|
| Disco | região JP, SLPS-00950 |
| Estrutura | boot `SLPS_009.50` (carregador, 53 KB, 311 funções) → motor `MET.EXE` (0x80021200, 900 KB, 8.509 funções) |
| Framework | 62a57fd4 (depois a4243da5) + `runtime-crash-fixes.patch` |
| Cache AOT | 276 shards, ~65 min de gcc, 99,9% nativo |
| Desempenho | Debug 9 → RelWithDebInfo 23 → 1x 36 q/s → ~60 com o cache (telemetria de 16 ms) |
| Crashes | dois, em sequência (InitHeap do OpenBIOS; desvio no delay slot), corrigidos no núcleo |
| Tentativa que não ajudou | `build/tail` (clang 18, `PSX_NATIVE_TAIL_CHAINS` + cache `--cps`), baseada na hipótese errada de recursão por tail calls |
| Em aberto | sprites de soldados embaralhados (#11) |
| Docs | `ps1-metal-slug1/title-a/docs/` (`crash-fix-summary.md`, `bugfix-*.md`, `PERFORMANCE_DIAGNOSIS.md`, `optimize.md`, `fix-tail-chains-cps.md`) |

## Título B (`ps1-police-chases/`, 19–21/12/2026): 3D, FMV e áudio XA
| Item | Valor |
|---|---|
| Disco | região USA, SLUS-01165, um `.bin` de 417 MB |
| Estrutura | boot `SLUS_011.65` (carregador em 0x80180000, 79 funções) → motor `POLICEA.EXE` (0x80010000, 3.197 funções) |
| Framework | **a4243da5** + 5 patches (`../patches/`) |
| Do zero ao jogável | ~2 h (a maior parte esperando o cache de 45 min); 99,991% nativo |
| Cache AOT | 19 shards, 336 MB, 45 min com 6 jobs; 164 fragmentos pulados com segurança |
| Desempenho | 25–29 q/s (máquina carregada) → ~36 (máquina limpa) → 40 (render thread) → 42,7 (PGO) → 47 (release sem anéis) → 52 (PGO de partida real) → **57,4 (LTO)** |
| Bugs de núcleo | PGO com gcc (#3), travamento com a janela oculta (#4) |
| Em aberto | replay não gravado com SIGTERM (#2) |
| Docs | `ps1-police-chases/docs/` (`performance/01..11`, `bugfix-*.md`, `build-recipe-quick.md`) |

## O que mudou do A para o B
- Ambiente reaproveitado: nada instalado, só `. env.sh`.
- Ler o disco **antes** de criar o projeto mostrou o motor em 5 min (no A, isso levou horas de diagnóstico de fps).
- Patches de núcleo aplicados desde o início: nenhum dos crashes do A se repetiu.
- Desempenho virou trabalho sistemático (uma frente por `.md`, medida na mesma rodada) e quase dobrou o fps.

## Lições gerais
- **Os "bugs do jogo" eram diferenças da plataforma emulada** (BIOS livre, caso raro de CPU, driver de vídeo). O jogo estava certo.
- **Os sintomas enganam:** "recursão infinita" era código sobrescrito; "travamento do release" era a janela oculta com vsync.
- **Ferramentas de observação valem mais que palpites.**
- **Documentar durante, não depois.**
