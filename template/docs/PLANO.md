# PLANO

## Identidade (só metadados do disco)
- Serial / região / executável de boot / endereço de carga / entry point:
- Carregador ou motor? Motor real (arquivo, endereço, nº de funções estimado):

## Port existente?
- psxrecomp README / PS1-Recomp-Ports / GitHub:

## Riscos deste jogo
| Área | Uso no jogo | Suporte no psxrecomp (arquivo/doc) |
|---|---|---|
| FMV (MDEC, .STR) | | |
| Áudio XA / CD-DA | | |
| Troca de modo de vídeo / 24 bits | | |
| Streaming de CD em jogo | | |
| Memory card | | |
| Controles (analógico?) | | |

## Builds (agrupados; ver ../ps1-boilerplate/docs/03-desempenho.md)
1. `quick` (com todos os patches já aplicados)
2. cache AOT `-O2` do motor (estimativa: ___ funções → ___ min)
3. final: release sem anéis + LTO + PGO de partida real (`build-final.sh`)

## Fases e critério de pronto
| Fase | Critério | Estado |
|---|---|---|
| a | boot até o menu | |
| b | primeiro vídeo sem travar | |
| c | primeira fase jogável | |
| d | ___ min sem crash, `native=` ≈ 99% | |
| e | build final medido contra o quick | |
