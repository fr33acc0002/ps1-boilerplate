# 06. Caso: título C (`../ps1-title-c/`, 22/12/2026)

3D, até 4 jogadores, 14 overlays trocados por modo. **Primeiro projeto no Windows.** Situação: jogável; o usuário jogou e aceitou.

## Números
| Item | Valor |
|---|---|
| Máquina | Windows 11, AMD 4700S, 16 GB, RX 6600; clang 22.1.8 |
| Estrutura | boot `0x80010000` (núcleo) + motor `0x80078C90` e 14 overlays em `0x800B32B4`, todos dentro de um arquivo de dados |
| Framework | `a4243da5` + 6 patches, OpenBIOS |
| Build `quick` | cerca de 6 min do zero com 2 jobs; cerca de 110 s com ccache quente |
| Cache AOT | 15 imagens, 15 DLLs, 255 s com 6 processos |
| Nativo | 99,992% das instruções numa sessão de 15 min |
| Desempenho | 59,94 fps, p99 de 17,9 a 19 ms, 0 ou 1 engasgo por medição (medições únicas) |
| Tempo | do pedido do plano: 15 min até abrir, 20 min até o jogo nativo, 42 min até corrigir a pausa, 56 min até entregar |

O tempo não inclui a leitura do disco e do port existente, feita antes do plano.

## O que foi diferente dos títulos A e B
1. **O motor não era um executável.** Estava num arquivo de dados, sem cabeçalho, localizado por uma tabela `{setor, tamanho}` no executável de boot. Procurar só por `.EXE` não acharia.
2. **Vários overlays no mesmo endereço.** Todos foram compilados direto do disco, sem jogar cada modo antes (`02-fluxo-de-construcao.md` §6b).
3. **Desempenho não precisou de trabalho.** O `quick` já chega ao limite do jogo nesta máquina; PGO e LTO não foram feitos.
4. **Havia port pronto**, por decompilação e sem licença. Serviu só de referência; nenhum código foi copiado.

## Bug de núcleo encontrado
Menu de pausa sem texto. O jogo encadeia as letras numa lista que já mandou para a GPU, e o núcleo lia a lista inteira na hora do envio. Corrigido em `gpu-draw-pacing.patch`; investigação em `bugfix-lista-gpu-atrasada.md`.

## Lições
- **Abrir a pausa e os menus cedo.** O jogo parecia perfeito em partida, com 99% nativo e 60 fps; o defeito só aparecia com a pausa aberta.
- **Eliminar por medida.** Overlays nativos desligados, outro renderizador e RAM comparada com o disco descartaram três suspeitos em minutos.
- **Conferir se a correção entrou no binário.** O primeiro rebuild compilou sem erro e sem a correção, porque `dma.c` é incluído por `dma_media_jobs.c` e a definição por arquivo não chegava nele. O contador `native_lists` mostrou.
- **Conteúdo trancado limita o teste automático.** Os outros modos só abrem com progresso salvo. Prever isso no plano.
- **Conferir endereços contando chamadas.** Com a base certa, os `jal` internos caem em inícios de função; com a base deslocada em `0x1000`, quase nenhum cai (motor: 332 contra 3).

## Não testado
Oito dos 14 overlays (modos trancados e chefes), partida até a tela de vencedor, multitap e 2 a 4 jogadores, BIOS SCPH-1001 com o patch 6, PGO/LTO no Windows. O usuário aceitou o resultado de forma geral, sem detalhar som, teclas de volume e botões do controle.
