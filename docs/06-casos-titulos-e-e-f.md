# 06. Casos: títulos E e F (`../ps1-title-e/`, `../ps1-title-f/`, 22 e 23/12/2026)

Feitos em sequência na mesma máquina Windows dos títulos C e D, com HD USB. Situação: jogam; **falta a conferência do usuário**.

| Item | Título E | Título F |
|---|---|---|
| Gênero | ação 3D com três motores: a pé, tiro, direção | entrega de bicicleta em cidade 3D |
| Estrutura | desenhista 3D no executável de boot; 6 módulos | boot carregador; motor em outro executável, 1 módulo, 1.753 funções |
| Framework | `a4243da5` + 9 patches, `recomp-ui` `ca9e3028` + 1, OpenBIOS | o mesmo, com 8 patches |
| Módulos nativos | 6 em 380 s, com 2 processos | 1 |
| 15 min seguidos, `PSX_VSYNC=0` | tiro: 59,6 a 60 vblanks/s | 59,5 a 60 vblanks/s |
| Falhas de som | 0 | 0 |
| Interpretado por quadro (de até 565 mil) | 1.700 a 3.400 instruções | cerca de 54 |
| Outros modos | a pé e direção, 5 min cada, 59,7 a 60 | não tem |
| Cartão | configurações: gravar, fechar, reabrir, certo | jogo salvo e carregado, certo |

## Lições do título E
1. **Tela preta ao entrar na partida, com menus bons:** a biblioteca de pistola de luz altera o kernel, e a OpenBIOS para quando não reconhece a variante. Ela compara um hash da rotina com uma lista; a correção acrescenta a entrada (patch 10), sem código novo.
2. **A imagem da OpenBIOS é fixada por SHA-256 em seis arquivos,** porque a leitura nativa do CD foi auditada sobre ela. Mudou a imagem, mudam os seis, depois de conferir que a rotina auditada ficou igual byte a byte.
3. **Um jogo, vários motores:** o descarte por vértice era comum, mas o cone de visão era de cada módulo. Conferir widescreen, desempenho e pausa em **cada** modo.
4. **O radar aparece só depois de um tempo de fase** e tinha peças que giram: passou despercebido até a captura de resistência.

## Lições do título F
1. **LTO no runtime:** no mesmo trecho, de 55 a 57 para 59,6 a 59,9 vblanks/s. O widescreen não era a causa: em 4:3 dava o mesmo.
2. **Detector de cena por vértices não serve** quando o menu tem placas 3D.
3. **Roteiro de resistência preso na parede não testa nada.** Incluir ré, curvas e reinício da fase, e olhar as capturas.
4. **A mensagem de fim de tempo** só foi vista porque o relógio acabou no teste; ela saía partida no widescreen.

Método completo de widescreen: `09-widescreen-e-menu.md`.
