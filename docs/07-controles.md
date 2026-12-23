# 07. Controles do teclado e botões por script

Mapeamento padrão do usuário para o jogador 1. Pedido em 17/12/2026 (título A, `ps1-metal-slug1/`) e repetido em 21/12/2026 (título B, `ps1-police-chases/`). **Use este mapa em todo recomp novo.**

| Botão do PS1 | Tecla |
|---|---|
| Direcional | Setas do teclado |
| Triângulo | W |
| Quadrado | A |
| Círculo | D |
| X (Cross) | S |
| L1 | Q |
| R1 | E |
| L2 | Z |
| R2 | C |
| Start | Enter |
| Volume + | `+` (Shift+=), `=` ou `+` do teclado numérico |
| Volume − | `-` ou `-` do teclado numérico |

O que não foi informado fica no padrão do framework: Select = Right Shift, L3 = T, R3 = Y. Nada disso conflita com as teclas acima. O analógico esquerdo também responde às setas (padrão).

## Como aplicar num projeto
São dois arquivos na pasta do executável (`build/quick/`). O jogo lê os dois ao iniciar, então **feche e abra o jogo de novo para valer**.
1. `keybinds.ini`: troque só a seção `[player1]`. Os nomes das teclas são do SDL (`Return` = Enter, `Up` = seta para cima…). As seções `[player2..5]` ficam como estão.
2. `config.ini`:
   ```ini
   [KeyMap]
   VolumeUp = Shift+=, =, Keypad +
   VolumeDown = -, Keypad -
   ```
   Lido por `runtime/src/host_keymap.c` (nomes `VolumeUp`/`VolumeDown` conferidos na versão `a4243da5`).

3. Volume inicial (opcional) em `settings.toml`, na mesma pasta:
   ```toml
   [audio]
   volume = 10   # 0..100; no título B o usuário pediu 10%
   ```
   As teclas +/- mudam o volume em passos de 5 durante o jogo.

O `build/` some numa recompilação limpa; se isso acontecer, copie de volta os arquivos de `docs/controles/` do projeto. Também dá para trocar teclas no launcher, na página Controls.

## Onde está aplicado
| Projeto | Arquivos ativos | Cópia de segurança |
|---|---|---|
| Título A (`ps1-metal-slug1/`) | `title-a/build/quick/keybinds.ini`, `config.ini` | `ps1-metal-slug1/title-a/docs/controles/` e `ps1-metal-slug1/docs/controles/` |
| Título B (`ps1-police-chases/`) | `title-b/build/quick/keybinds.ini`, `config.ini`, `settings.toml` com volume 10% (21/12/2026) | `ps1-police-chases/docs/controles/` |
| Título C (`ps1-title-c/`) | `title-c/build/quick/`: os três e `input.ini` (22/12/2026) | `ps1-title-c/template/docs/controles/` |

Nos títulos A e B, o volume ainda não foi testado com o teclado real.

## Controle (gamepad) como alternativa ao teclado
Pedido em 22/12/2026. O teclado continua valendo junto; `keybinds.ini` não muda. O mapa do controle fica em outro arquivo, `input.ini`, na pasta do executável (cópia em `template/docs/controles/`, reinstalada pelo `build-quick.ps1`).

| Botão do PS1 | Controle padrão Xbox |
|---|---|
| Direcional | direcional ou analógico esquerdo |
| X / Círculo / Quadrado / Triângulo | A / B / X / Y |
| L1 / R1 | LB / RB |
| L2 / R2 | LT / RT |
| L3 / R3 | clique dos analógicos |
| Start / Select | Menu (Start) / View (Back) |

O núcleo entrega ao jogador 1 o primeiro controle conectado, ao abrir ou com o jogo aberto, e volta ao teclado se ele for desligado (`main.cpp`, "keyboard seat adopted controller"). Vale enquanto nenhum outro jogador tiver um controle atribuído e fora do jogo online.

Conferido: o registro do jogo mostra o controle adotado no jogador 1. Falta o usuário conferir os botões na mão.

## Observações por jogo
- **Título A:** no menu, a confirmação funcionou com Círculo (**D**). O Cross (**S**) não confirmou nos testes. Não foi verificado no manual.
- **Título B:** no menu, a confirmação é o Cross (**S**). Na partida, segurar o Cross (**S**) acelera; as setas esquerda e direita viram o carro. Testado por script em 19/12/2026, antes deste mapeamento.

- **Título C:** a confirmação no menu é o Cross (**S**) e o Triângulo (**W**) volta.

## Atalhos do runtime (padrão, não alterados)
F5 salva rápido, Shift+F5 carrega, F7 abre o menu de savestate, F8 rebobina, F3 alterna o analógico, F10 ou Ctrl+L abre o menu.

## Medidor de fps (todos os títulos psxrecomp)
- Tecla **F**: liga/desliga o medidor no **canto superior esquerdo**, em fonte bitmap pequena. No título B (com `docs/patches/fps-osd-frametime.patch`), o formato é `Game NN FPS xx.x ms (max yy)  N.NNx`: frametime médio e pior frametime do último segundo; sem o patch, é `Game NN FPS 1.00x`. Ele também aparece no título da janela. Para trocar a tecla: `config.ini` → `[KeyMap]` `DisplayPerf = <tecla>`.
- Para já abrir com o medidor ligado: `PSX_FPS_TELEMETRY=1` no ambiente ou, com o patch 8, `[video] show_fps = true` no `settings.toml` (Settings > Display > Frame counter no launcher). A variável tem prioridade. O título B tem o `ps1-police-chases/jogar.sh`, que já faz isso.


## Botões por script (TCP `press` com `buttons`; ativos em baixo)
Fórmula: `0xFFFF & ~(soma dos bits)`. Bits: Select 0, Start 3, cima 4, direita 5, baixo 6, esquerda 7, L2 8, R2 9, L1 10, R1 11, triângulo 12, círculo 13, X 14, quadrado 15.

| Botão | Valor |
|---|---|
| Start | `0xFFF7` (65527) |
| X | `0xBFFF` (49151) |
| baixo | `0xFFBF` (65471) |
| X+esquerda | `0xBF7F` (49023) |
| X+direita | `0xBFDF` (49119) |

Exemplo: `dbg.py '{"cmd":"press","buttons":65527,"frames":6}'`.

Arquivos prontos para copiar: `../template/docs/controles/` (`keybinds.ini`, `config.ini`, `settings.toml` com volume 10%).
