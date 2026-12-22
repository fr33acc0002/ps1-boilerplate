# Desempenho

Conhecimento acumulado e plano agrupado: `../../ps1-boilerplate-v2/docs/03-desempenho.md`. Uma frente por `NN-<frente>.md` (estado, plano, resultado). Medir em partida, na mesma rodada, com 3 execuções alternadas (`rodada.sh`), na tomada, sem cluster/VLC, com `PSX_VSYNC=0` e um único cliente TCP.

## Ganho por tratativa
| Frente | O quê | Antes → depois (mesma rodada) | Em jogo | Boot | Estado |
|---|---|---|---|---|---|
| 01 | máquina limpa + render thread + 1x | | | | |
| 02 | build final: release sem anéis + LTO + PGO de partida real | | | | |

**Acumulado:**
