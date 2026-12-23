# 09. Widescreen real e menu antes do jogo

Método usado nos títulos D, E e F em 22 e 23/12/2026 (psxrecomp `a4243da5`, OpenGL, Windows). Vale para jogos 3D. Teoria e outras técnicas: `referencia/ps1-enhanced.md` §1. Exemplos completos: `hooks/widescreen.c` de cada título. O D já desenhava além do 4:3; o E e o F descartavam nas bordas (§3).

Fazer só com o jogo já estável em 4:3.

## 1. O que o framework aceita
- **O formato largo só vem de um mod do título.** `aspect_ratio` no `game.toml` ou no `settings.toml` volta para 4:3 ("widescreen is mod-owned on PSX"), e `[widescreen] offer` não tem efeito.
- **O mod** é um arquivo C com `psx_mod_set_fixed_display_aspect(16, 9)` na ativação e um `manifest.toml` em `mods/preloaded/packages/<id>/1.0.0/`.
- **Ligações:**
  ```toml
  # title.toml
  [build]
  hook_sources = ["hooks/widescreen.c"]
  widescreen_mod = "<id do mod>"

  # game.toml
  [widescreen]
  gte_game_mode = true
  ```
- **`gte_game_mode = true`** deixa largas só as cenas 3D. Menus, vídeos e telas de carregamento ficam em 4:3, no centro.
- **O detector conta vértices e erra em menus com 3D** (placas, dados, modelos sobre imagem 4:3): abre a tela e deixa restos nas laterais. Nesse caso, `gte_game_mode = false` e o mod decide com `psx_mod_set_world_scene_predicate`. Sinais que funcionaram: o laço da fase rodou há até 12 vblanks (F); o módulo carregado é o de partida, pelo nome no início da área de overlays, e o desenhista 3D rodou há até 12 vblanks (E).

## 2. Passo a passo
1. **Testar ao vivo antes de escrever código.** Com `gte_game_mode` ligado e o jogo numa partida, pelo servidor de debug:
   ```powershell
   python scripts\dbgw.py "display_aspect num=16 den=9" "window_size w=1280 h=720" "screenshot path=D:/pasta/tela.png"
   ```
2. **Olhar as bordas em curvas, por uns 25 s.** Sem buracos, o jogo já envia geometria além do 4:3 e o descarte não precisa mudar (caso do título D). Com buracos, seguir o §3.
3. **Achar o HUD.** `ws_census` lista as primitivas desenhadas. Se os pacotes ficam sempre nos mesmos endereços, o HUD é um vetor fixo.
4. **Prender o HUD às bordas.** Se os pacotes mudam de lugar a cada quadro, usar o gancho do §4. Se são fixos, usar `psx_mod_tag_hud_primitive(endereço, -1 ou 1)` a cada vblank. O que não é marcado fica no centro.
   - **Usar uma tabela exata de elementos, não a posição na tela.** A regra por posição errou nos cronômetros do modo contra o relógio.
   - **Conferir o tipo do pacote antes de marcar:** fora da partida, outro módulo pode usar a mesma memória.
5. **Conferir a pausa.** Sem 3D novo, o detector volta para 4:3 e corta o HUD. Correção:
   - achar a função da tela de pausa por quem usa o texto dela (no título D não havia variável de pausa confiável);
   - pôr um gancho no início do laço dela (`[recompiler] mod_instruction_sites` e `psx_mod_register_instruction_plugin`);
   - responder `PSX_MOD_SCENE_HOLD` em `psx_mod_set_retained_scene_predicate` enquanto o gancho tiver rodado há poucos vblanks. No título D, 4.
   - limpar esse estado no reinício da sessão.
6. **Refazer os módulos nativos.** Mudar `mod_instruction_sites` muda a identidade do código gerado, e os módulos antigos deixam de carregar **sem erro**: só o contador de despachos nativos cai a 0. Rodar `scripts/compilar_overlays.py` de novo (72 s para 5 módulos).
7. **Passar por todas as telas:** partida, pausa e volta, carregamento, resultado, replay, cada modo de jogo, cada proporção e o mod desligado.

## 3. Jogo que descarta nas bordas (títulos E e F)
Há até três filtros, e cada um deixa um tipo de buraco. Conferir os três.

1. **Por vértice:** polígonos somem inteiros nas laterais. O código compara X com 0 e 320 (ou -256 e 256, se X for centrado).
   - `python scripts\sitios_descarte.py <bin> <ARQUIVO.EXE> [largura]` acha as comparações e imprime o bloco `[widescreen.cull]`. Ver à mão os endereços que ele lista como fora do padrão; no F faltaram cinco.
   - Limite guardado em registrador não tem comparação com constante: usar um gancho logo depois da carga e somar `psx_mod_widescreen_x_margin()` (sete pontos no E).
2. **Cone de visão do mapa:** blocos inteiros do cenário somem nas laterais. No E, uma árvore de quadrantes só desenhava nós com |x| < z × 5/8. O gancho multiplica esse limite por (256 + margem)/256. Cada motor do jogo tinha o seu.
3. **Oclusão:** objetos somem só perto das bordas. No F, a silhueta dos prédios cobria apenas X de 0 a 320; o que está fora dela passa a ser sempre mantido.

**Preto pode ser do original.** No E, a câmera atravessa paredes e mostra vazio também na área 4:3. Forçar tudo visível não mudou nada: esse é o teste para parar de procurar.

## 4. HUD em lista de desenho que muda a cada quadro
Gancho na entrada de `DrawOTag` (a0 = início da lista pronta). Percorrer os pacotes, separar os do HUD e chamar `psx_mod_anchor_hud_primitive(pacote, -1 ou 1)`.

- **Reconhecer o HUD pela ordem:** ele fecha a lista. No F é o último nível de profundidade, e só quando a bússola está presente; no E são os triângulos retos com textura depois do último polígono inclinado.
- **Texto do meio da tela não se move.** No F, as letras das pontas da mensagem de fim de tempo iam para as bordas com a bússola. Separar pela paleta da fonte (CLUT).
- **Peças que giram** (radar, ponteiro) saem da regra "reto". No E, a peça girada vai junto com o fundo reto que a precede, com folga de 8 pontos: girando, os cantos passam do fundo.
- **Película da pausa:** se for um retângulo de 4:3, alargar os vértices no mesmo gancho.
- **Ver em jogo as telas raras:** fim do tempo, morte, elemento que só aparece minutos depois. As duas falhas acima só surgiram assim. Um vigia que joga e procura a paleta do elemento na lista achou o radar em 30 s a 2 min.

## 5. Medidas (título D, `PSX_VSYNC=0`, 20 s cada)
| Proporção | vblanks/s | p99 | Falhas de som |
|---|---|---|---|
| 16:9 | 59,93 | 17,1 ms | 0 |
| 21:9 | 60,03 | 17,1 ms | 0 |

Uma rodada de cada, não as 3 alternadas da regra. Não testado: campeonato, 2 jogadores, outras pistas e pausa em 21:9.

**Vsync com o PC parado engana.** Com vsync e ninguém usando o PC, o jogo deu 19 a 32 fps, também em 4:3, porque o Windows entregava só 21,6 quadros/s à tela. Depois, com vsync, a corrida deu 60. Medir com `PSX_VSYNC=0` e repetir com vsync e o PC em uso.

Títulos E e F: `06-casos-titulos-e-e-f.md`.

## 6. Menu antes do jogo (launcher)
- O executável já traz o launcher: controle, mods e configurações. `--launcher` abre, `--no-launcher` pula. O `scripts/windows/jogar.ps1` abre o menu; `-Direto` e `-Debug4370` pulam.
- **Patches 8 e 9** põem duas linhas em Settings > Display:
  - **Aspect ratio** (4:3, 16:9, 21:9): edita o mod indicado em `widescreen_mod`. 4:3 desliga o mod. Só aparece se o mod tiver uma opção de escolha chamada `aspect`.
  - **Frame counter:** grava `[video] show_fps` no `settings.toml`. A variável `PSX_FPS_TELEMETRY` tem prioridade; por isso o `jogar.ps1` não a define quando abre o menu.
- **O PLAY regrava o `settings.toml`,** e o `build-quick.ps1` copia por cima dele o de `template\docs\controles`: um build novo apaga as escolhas do menu guardadas ali. A proporção fica em `mods\state.toml` e não é afetada.
- Os botões Faithful e Best não mudam a proporção.

### Testar o launcher por script
A variável `LNG_SCRIPT` clica e captura a tela sem ninguém no PC:
```powershell
$env:LNG_SCRIPT = 'wait:90;view:settings;wait:20;click:154,138;wait:10;click:154,138;wait:20;shot:D:/pasta/menu.png;quit'
```
- As coordenadas valeram nos títulos D, E e F. Lista de proporção em 352,316; depois 264,366 (4:3), 264,392 (16:9) ou 264,418 (21:9). Contador em 254,358; PLAY em 970,818.
- A dica de tela que aparece sob o ponteiro pode engolir o clique seguinte: conferir o arquivo salvo, não o roteiro. A aba Display precisou de dois cliques; uma lista abre com um só, e o segundo fecha.
- Trocar `quit` por `play` para entrar no jogo e conferir se a escolha valeu.
- `PrintWindow` devolve imagem preta nessa janela (OpenGL).
- Com o menu aberto **dentro** do jogo (F10), a emulação para e o `screenshot` do servidor de debug trava.

## 7. Modelo do mod
```c
#include "mod_plugins.h"
#include <string.h>
#define PLUGIN "<id do mod>"

static void activate(void) {
    char aspect[8];
    int ultra = psx_mod_current_option_value("aspect", aspect, sizeof aspect) &&
                strcmp(aspect, "21:9") == 0;
    (void)psx_mod_set_fixed_display_aspect(ultra ? 21u : 16u, 9u);
}
PSX_MOD_CONSTRUCTOR(register_widescreen) {
    (void)psx_mod_register_activation_plugin(PLUGIN, activate);
}
```
O HUD entra com `psx_mod_register_vblank_plugin`; a pausa, com `psx_mod_register_instruction_plugin` e `psx_mod_register_session_reset_plugin`.
```toml
format_version = 11
id = "<id do mod>"
version = "1.0.0"
name = "Widescreen"
resolver = "declarative"
save_compatibility = "shared"

[[target]]
game_id = "<serial>"

[[feature]]
id = "widescreen"
name = "Widescreen"
description = "Shows more at the sides. Menus and videos stay 4:3."
group = "Display"
default_enabled = true

[[option]]
feature = "widescreen"
id = "aspect"
label = "Aspect ratio"
type = "choice"
default = "16:9"

[[option.choice]]
value = "16:9"
label = "16:9"

[[option.choice]]
value = "21:9"
label = "21:9"

[[plugin]]
feature = "widescreen"
id = "<id do mod>"
```
