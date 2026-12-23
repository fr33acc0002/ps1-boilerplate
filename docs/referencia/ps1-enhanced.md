# PS1: melhorias em recomps (widescreen, online e outras)

Pesquisa de 22/12/2026 sobre **como** os recomps de PS1 publicados conseguem melhorias além do jogo original. Fontes:
1. **Docs do psxrecomp que já temos**: `ps1-police-chases/title-b/psxrecomp/docs/`, versão fixada `a4243da5`. É a fonte técnica principal, e tudo ali vale para os nossos projetos.
2. **Projetos publicados**: READMEs no GitHub, recomp.gg, allrecomps e heldgames (lista no rodapé).

Nada foi testado por nós ainda. Os títulos A e B rodam em 4:3, sem netplay.

> **Regra -1 do psxrecomp:** melhoria é a **última fase**, depois do jogo estável e fiel (`docs/ENHANCEMENTS.md`). Toda melhoria é **opcional e desligada por padrão**: com ela desligada, o jogo tem de ser byte a byte o original. Ajuste por jogo (endereços no `game.toml`, plugin do título) só é aceito nessa fase. Antes dela, vale a regra de corrigir no núcleo.

---

## 1. Widescreen (16:9 e mais largo)

### Por que é difícil no PS1
O PS1 não tem câmera em 3D com proporção de tela. O jogo projeta os vértices no **GTE**, o coprocessador de geometria, para coordenadas de tela de 320 pixels, e descarta por conta própria o que fica fora dos 4:3. Esticar a imagem só deforma tudo. Mostrar mais mundo exige três coisas:
1. projetar mais largo;
2. impedir que o jogo descarte o que agora fica visível;
3. corrigir o que não é 3D: HUD, sprites, fundos 2D e vídeos.

### Técnicas (do psxrecomp e dos projetos)
| Técnica | O que faz | Onde aparece |
|---|---|---|
| **Comprimir a projeção do GTE + esticar na apresentação** | Comprime o X projetado (fator 0,75 para 16:9) e estica a imagem final na proporção larga, o que dá campo de visão maior. É o mesmo "widescreen hack" do DuckStation, mas feito na biblioteca de GTE do runtime, então vale para o código gerado, o interpretador e os overlays | `docs/WIDESCREEN.md`; Ape Escape, Bloody Roar II |
| **Native-wide** (desenhar numa superfície larga de verdade) | O renderizador usa uma superfície mais larga e desenha o mundo ali, em vez de comprimir e esticar. É o modo entregue hoje pelo framework, por mod do título (no título D, com OpenGL) | `docs/WIDESCREEN.md` §"Native-wide 16:9 (shipped)"; `NATIVE-WIDE-PROJECTION.md` |
| **Alargar o descarte (culling) de tela** | O recompilador acha a checagem de "fora da tela" do jogo (`sltiu …,0x140` para a largura e `sltiu …,0xE0` para a altura) e alarga a margem com `psx_ws_x_margin()`. É o `[widescreen.cull] auto_screen_x`, que é **automático**. Há variantes manuais para casos que ele não pega (`[[widescreen.cull.sxy]]`, `window`, `angle`, `aspect_cone`) | `config_schema.md`; Bloody Roar II (`sltiu 0x200/0x1E0` alargado na geração do código) |
| **Ativar objetos fora dos 4:3** | Inimigos e objetos que o jogo só "acorda" dentro da tela original passam a acordar na borda larga. Mexe na lógica do jogo, por título | Mega Man X6 (ativação de inimigos protegida), SotN |
| **Correção de proporção por primitiva** | O recompilador insere `psx_ws_sprite_tag()` nas funções de desenho de personagens e sprites (`sprite_tag_funcs`), para que sprites e HUD não fiquem esticados. A descoberta das funções é **manual, por jogo** | `WIDESCREEN.md` |
| **HUD ancorado nas bordas** | Marca os pacotes de HUD e os reposiciona nos cantos largos sem mudar os bytes do jogo | `ADAPTIVE_SCREEN_MASKS.md`; Ape Escape, MMX6, Spider-Man |
| **3D largo, 2D em 4:3** | Um detector de atividade do GTE só alarga cenas 3D; menus e telas 2D ficam em 4:3. Vídeos (MDEC) ficam em 4:3 com barras pretas | Bloody Roar II; `WIDESCREEN.md` (pillarbox de FMV, boot do BIOS em 4:3) |
| **Fundo 2D finito volta para 4:3** | Se a arte de fundo não cobre a largura extra, o quadro volta para 4:3 sozinho, para não aparecer faixa preta | `WIDESCREEN.md` (2026-10-07) |
| **Correção de vértices saturados** | O PS1 limita o X projetado a ±1024. Na visão larga, isso dobra polígonos nas bordas, e o plugin do título pode recuperar a coordenada original pelo PGXP | `NATIVE-WIDE-PROJECTION.md` |
| **Proporção adaptativa** | Usa a proporção real da janela (16:9, 21:9, 32:9), mantendo o campo de visão vertical | MMX6 ("Fit"), Ape Escape ("Adaptive"), Tekken 3 (port nativo) |
| **Ancorar a câmera em cenários 2D** | Lê os limites da câmera do jogo e distribui a largura extra para dentro da sala | `WIDESCREEN.md` (MMX6) |
| **Persiana animada** | Faz a transição suave entre 16:9 e 4:3 (`psx_mod_set_widescreen_shutter`) | `WIDESCREEN.md` (2026-12-07) |

### Como ligar num projeto nosso
- **Corrigido em 22/12/2026, com o título D:** no `a4243da5`, `aspect_ratio = "16:9"` no `game.toml` não liga nada. O formato largo só vem de um mod do título, e funciona no OpenGL. Método testado: `../09-widescreen-e-menu.md`.
- No `game.toml`, um bloco `[widescreen]` opcional recebe os endereços por jogo (`sprite_tag_funcs`, `[widescreen.cull] ...`).
- Depois de mudar a lista de endereços de descarte, é preciso **gerar o código e recompilar o cache AOT de novo**. Os endereços ficam no código gerado.
- Diagnóstico pelo servidor TCP: `ws_aspect 16 9`, `ws_margin`, `ws_census` (lista as primitivas desenhadas) e o `gpu_state` (`ws.*`).

### Limites conhecidos
- Fundos pré-renderizados e salas estáticas não têm arte além dos 4:3: aparecem faixas pretas, ou o quadro volta para 4:3.
- Objetos que aparecem de repente na borda (*pop-in*), polígonos estranhos na beira e efeitos de tela cheia que ficam em 4:3.
- 21:9 só funciona se o jogo gerar fundo suficiente. No caso estudado pelo framework, o limite prático é 16:9.
- Desempenho: um bug antigo de widescreen derrubou um jogo de 60 para 12 fps, e já foi corrigido. Nesta máquina, que já está no limite da CPU, medir antes e depois (`bench.py`).

### Para os nossos títulos
- **Título B** (corrida e perseguição 3D): bom candidato. É 3D, então `auto_screen_x` + compressão da projeção deve cobrir a maior parte. Faltaria ancorar o HUD.
- **Título D** (corrida e arena 3D): feito em 16:9 e 21:9, sem mudar o descarte.
- **Título A / Metal Slug X** (2D de sprites): difícil. O widescreen de jogo 2D depende de arte de fundo além dos 4:3 e de ativar inimigos na borda, como no SotN e no MMX6. É trabalho de lógica por jogo.

### Caso: Gran Turismo 2 e os polígonos defeituosos (pesquisa de 22/12/2026)
- **Por que o widescreen de emulador quebra polígonos:** o hack do DuckStation/ePSXe só muda a projeção no GTE. O jogo continua achando que a tela tem 4:3 e **descarta e recorta pelas bordas antigas**. Resultado: polígonos que somem ou são cortados na beira, objetos que aparecem tarde e quadriláteros dobrados quando o X passa do limite de ±1024 do PS1 (`NATIVE-WIDE-PROJECTION.md`). O hack também comprime o que não devia: menus e o retrovisor ficavam achatados.
- **Como a comunidade resolveu no GT2:** o código "Widescreen fix 2.0" do Silent (para DuckStation, baseado no código de HugoPocked) **muda os dados de viewport do próprio jogo** (o tamanho da tela de cada modo: corrida, menus, retrovisor), em vez de mexer no GTE. Assim o jogo projeta **e descarta** para a tela larga de forma coerente, e não corta os objetos nas bordas. Ele gera valores para qualquer proporção: 16:9, 21:9 e um script Python para outras. Não cobre a versão NTSC-U 1.0.
- **Nos recomps do GT2:** o GT2Recomp anuncia widescreen, 4K e 60 fps, e o gt2-multiplayer (RecompOne, em C#) e o gt2-android também existem. **Nenhum README lido explica a técnica.** O OpenGTPS1 está fora do ar (404). Para saber, seria preciso ler o código.
- **Lição para nós:** o caminho que não quebra polígonos é **ensinar o jogo** a usar a tela larga: viewport, descarte e recorte. Comprimir a projeção por fora não basta. No psxrecomp isso corresponde a `[widescreen.cull]` (alargar os testes de descarte), à correção de vértices saturados e, por jogo, a mudar as variáveis de viewport pelo plugin do título.
- Fontes: https://silentsblog.com/2021/09/06/gran-turismo-2-codes-pack/ · https://silentsblog.com/mods/gran-turismo-2/ · https://www.generationamiga.com/2026/09/03/gran-turismo-2-gets-an-unofficial-pc-port-with-4k-widescreen-and-60fps/ · https://github.com/ianitsky/gt2-multiplayer · https://recomp.gg/g/gran-turismo-2 · https://allrecomps.com/titles/gran-turismo-2-playstation-9cfcfc4f/

**Fontes deste bloco:**
- psxrecomp `a4243da5` (cópia local em `ps1-police-chases/title-b/psxrecomp/docs/`): [WIDESCREEN.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/WIDESCREEN.md), [NATIVE-WIDE-PROJECTION.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/NATIVE-WIDE-PROJECTION.md), [ADAPTIVE_SCREEN_MASKS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/ADAPTIVE_SCREEN_MASKS.md), [config_schema.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/config_schema.md)
- https://raw.githubusercontent.com/mstan/ApeEscapeRecomp/HEAD/README.md
- https://raw.githubusercontent.com/novapowers0/BloodyRoar2Recomp/HEAD/README.md
- https://raw.githubusercontent.com/mstan/MegaManX6Recomp/HEAD/README.md
- https://raw.githubusercontent.com/FishB0nes98/Tekken3Recompiled/HEAD/README.md
- https://raw.githubusercontent.com/GTTeancum/SpideyPS1recomp/HEAD/README.md
- https://www.generationamiga.com/2026/07/11/castlevania-symphony-of-the-night-ps1-recomp-adds-native-169-widescreen/
- https://www.generationamiga.com/2026/08/09/crash-bandicoot-ps1-recomp-is-now-fully-playable-on-linux-and-windows/
- https://emulation.gametechwiki.com/index.php/Widescreen_hacks

---

## 2. Jogar online (netplay)

### Como o psxrecomp faz
- **Biblioteca `recomp-net`**, em `lib/recomp-net` (já está no nosso pin), mais um **servidor de lobby** por WebSocket (`recomp-net-server`). O lobby público citado pelos projetos é `netplay.retcomm.net`.
- **Opt-in na compilação:** `-DPSX_NETPLAY=ON` (`cmake/PsxTitle.cmake`, `GAME_PROJECT_SETUP.md`). O botão NETPLAY do launcher só aparece se o título declarar suporte.
- **Topologia** (`NETPLAY_TOPOLOGY.md`):
  - online, cada jogador manda os comandos por UDP ao lobby, que repassa aos outros; não há conexão direta entre jogadores;
  - em LAN ou IP direto, 2 jogadores conectam direto, e com 3 ou mais o host repassa;
  - até 8 jogadores (dois multitaps); o jogador 1 é o host e manda na simulação.
- **Dois modos de sincronia:**
  - **delay-sync** (padrão em muitos títulos): todos esperam os comandos de todos. É simples e robusto, mas acrescenta atraso;
  - **rollback** (experimental): prevê o comando que falta, volta a um snapshot e refaz os quadros quando erra. Exige snapshots exatos e estado idêntico entre os jogadores. `PSX_NET_MODE=delay|rollback`, e o host pode desligar o rollback. Referência: `ROLLBACK_MOTK_HOOKUP.md`, com 5.000 linhas, sobre o jogo usado de teste.
- **Disco idêntico:** a seção `[netplay]` do `game.toml` exige o mesmo disco (impressão digital da tabela de faixas e número de faixas). Regiões diferentes não se conectam.
- **Mesma versão:** os jogadores precisam do mesmo build. PGO diferente entre eles é aceito; árvores de código diferentes, não.
- **Mods e o resto:** em netplay os mods ficam desligados, ou o plano de mods do host vale para todos. Rewind, save states e `idle_skip` ficam desligados.

### O que os projetos publicados fazem
| Projeto | Online | Detalhes |
|---|---|---|
| Bloody Roar II | 2 jogadores versus | recomp-net; delay-sync por padrão, rollback quando a sessão permite; lobby público + LAN/IP direto; exige o mesmo disco |
| Mega Man X6 | cooperativo X + Zero (experimental) | delay-sync; o host escolhe a proporção e a carga; sem rollback nem save states |
| Ridge Racer Type 4 | online com tela cheia por jogador; 2–4 locais em tela dividida | arquitetura não descrita; sem rewind em multiplayer |
| Gran Turismo 2 (`gt2-multiplayer`) | o nome indica multiplayer | não li o README |
| Ape Escape | netplay existe, mas desligado nas versões públicas | |
| Pepsiman (navegador) | placar online, não multiplayer | |

### Para os nossos títulos
- Os dois são de **1 jogador**. Online só faz sentido em jogos que já tinham multiplayer local (2 controles ou cabo link). Nesses, o netplay transforma o modo local em online.
- O título A tem modo de 2 jogadores (Metal Slug); o título B não. Antes de pensar em online, conferir o modo de 2 jogadores local.
- O pré-requisito é a simulação **determinística**: mesmo comando, mesmo resultado, nos dois computadores. Nosso `PLAYER_REPLAYS`/replay já testa isso para 1 jogador.

**Fontes deste bloco:**
- psxrecomp `a4243da5`: [NETPLAY.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/NETPLAY.md), [NETPLAY_TOPOLOGY.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/NETPLAY_TOPOLOGY.md), [ROLLBACK_MOTK_HOOKUP.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/ROLLBACK_MOTK_HOOKUP.md), [GAME_PROJECT_SETUP.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/GAME_PROJECT_SETUP.md), [config_schema.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/config_schema.md) e `lib/recomp-net/README.md`
- https://raw.githubusercontent.com/novapowers0/BloodyRoar2Recomp/HEAD/README.md
- https://raw.githubusercontent.com/mstan/MegaManX6Recomp/HEAD/README.md
- https://raw.githubusercontent.com/tetrisgm/RidgeRacerType4Recomp/HEAD/README.md
- https://recomp.gg/g/gran-turismo-2 (gt2-multiplayer: https://github.com/ianitsky/gt2-multiplayer, README não lido)
- https://raw.githubusercontent.com/mstan/ApeEscapeRecomp/HEAD/README.md
- https://heldgames.com/guides/ps1-recompilation-explained (Pepsiman)

---

## 3. Outras melhorias do psxrecomp (já no nosso pin)
| Melhoria | Como funciona | Doc |
|---|---|---|
| **Resolução interna** de 1x a 32x (padrão 4x), automática e supersampling | O renderizador OpenGL/Vulkan desenha a VRAM em escala maior | `PLAYER_SETTINGS.md`, `ENHANCEMENTS.md` IR1/IR2 |
| **PGXP**: vértices com precisão de subpixel e textura com perspectiva correta | Acompanha a precisão real dos vértices além dos inteiros do PS1. Tira o tremido dos polígonos e a deformação das texturas. A textura com perspectiva funciona; a correção de geometria trinca malhas em alguns jogos | `ENHANCEMENTS.md` G1 |
| **Filtro de textura estável** | Reduz o cintilar de texturas distantes | `STABLE_TEXTURE_FILTERING.md` |
| **Pacotes de textura HD** | Carrega PNGs no formato do DuckStation; despeja as texturas originais para criar o pacote. Só no OpenGL | `HD_TEXTURE_PACKS.md` |
| **Vídeo em HD** | Troca os quadros do vídeo original por um pacote HD sincronizado | `FMV_HD_TIMELINE.md` |
| **60 fps por interpolação de geometria** | Apresenta câmera e modelos a 60 fps sem mudar a lógica. Em reconstrução no nosso pin: a versão antiga foi retirada | `FRAME_GENERATION.md`, `FRAME_RATE.md` |
| **Turbo** (taxa maior de VBlank) | Acelera o jogo inteiro (75/120 Hz) | Bloody Roar II |
| **Carga instantânea / sem espera de CD** | Serve o disco da memória ou de um cache verificado, sem mudar o tempo de jogo | `LOAD_TIME_ZERO.md`, MMX6 ("Seamless Loading") |
| **Rewind e save states** | Voltar no tempo e salvar a qualquer momento (desligados em netplay) | `PLAYER_SETTINGS.md` |
| **Distância de desenho** | Limites opcionais do plano de recorte | `ENHANCEMENTS.md` DD1 |
| **Campo de visão** (`[video] fov_scale`) | Escala a distância de projeção do GTE | `PROJECTION_SCALE.md` |
| **Pós-efeitos** (CRT, nitidez etc.) | Cadeia de shaders sobre a imagem final, desligada por padrão | `POST_EFFECTS.md` |
| **Cor e áudio "sombra"** | Correção de cor e uma renderização paralela do áudio em ponto flutuante, que se autoverifica | `SHADOW_ENHANCEMENTS.md` |
| **Mods** (`.psxmod`) | Pacotes versionados com funções; troca de funções do jogo por código nativo; leitura e escrita de RAM | `MOD_PACKAGES.md`, `MOD_FUNCTION_REPLACEMENTS.md`, `psxmod.md` |
| **Tradução** | Troca textos e fontes em tempo real | `STRING_TRANSLATION.md`, `NATIVE_LOCALIZATION.md` |
| **Periféricos** | Mouse, GunCon (pistola de luz) e neGcon | `NATIVE_PERIPHERALS.md` |
| **Replays jogáveis e speedrun** | `.psxrpl`; edição de speedrun; checkpoints | `PLAYER_REPLAYS.md`, `SPEEDRUN.md`, `TAS_CHECKPOINTS.md` |
| **Steam Deck / gamescope** | Abre direto em tela cheia | `GAME_MODE.md` |
| **VR / estéreo** (experimental, Windows) | OpenXR, renderização estéreo | `OPENXR_RENDERING.md`, `STEREO_RENDERING.md` |
| **Navegador (WebAssembly)** | O Pepsiman roda numa aba do navegador | heldgames |

Também aparecem nos projetos:
- HUD em HD (Ridge Racer 4, Destruction Derby 2);
- acelerador e freio analógicos (Destruction Derby 2);
- esquemas de controle modernos e Steam Input (Ridge Racer 4);
- skins e modelos novos (Spider-Man);
- volume separado de música e efeitos (Tekken 3);
- pular vídeos e desbloquear tudo (vários).

**Fontes deste bloco:**
- psxrecomp `a4243da5`: [PLAYER_SETTINGS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/PLAYER_SETTINGS.md), [ENHANCEMENTS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/ENHANCEMENTS.md), [STABLE_TEXTURE_FILTERING.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/STABLE_TEXTURE_FILTERING.md), [HD_TEXTURE_PACKS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/HD_TEXTURE_PACKS.md), [FMV_HD_TIMELINE.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/FMV_HD_TIMELINE.md), [FRAME_GENERATION.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/FRAME_GENERATION.md), [FRAME_RATE.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/FRAME_RATE.md), [LOAD_TIME_ZERO.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/LOAD_TIME_ZERO.md), [PROJECTION_SCALE.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/PROJECTION_SCALE.md), [POST_EFFECTS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/POST_EFFECTS.md), [SHADOW_ENHANCEMENTS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/SHADOW_ENHANCEMENTS.md), [MOD_PACKAGES.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/MOD_PACKAGES.md), [MOD_FUNCTION_REPLACEMENTS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/MOD_FUNCTION_REPLACEMENTS.md), [STRING_TRANSLATION.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/STRING_TRANSLATION.md), [NATIVE_LOCALIZATION.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/NATIVE_LOCALIZATION.md), [NATIVE_PERIPHERALS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/NATIVE_PERIPHERALS.md), [PLAYER_REPLAYS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/PLAYER_REPLAYS.md), [SPEEDRUN.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/SPEEDRUN.md), [TAS_CHECKPOINTS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/TAS_CHECKPOINTS.md), [GAME_MODE.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/GAME_MODE.md), [OPENXR_RENDERING.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/OPENXR_RENDERING.md), [STEREO_RENDERING.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/STEREO_RENDERING.md)
- https://raw.githubusercontent.com/novapowers0/BloodyRoar2Recomp/HEAD/README.md (Turbo)
- https://raw.githubusercontent.com/mstan/MegaManX6Recomp/HEAD/README.md (Seamless Loading)
- https://raw.githubusercontent.com/tetrisgm/RidgeRacerType4Recomp/HEAD/README.md (HUD HD, controles)
- https://raw.githubusercontent.com/GTTeancum/SpideyPS1recomp/HEAD/README.md (skins, modelos)
- https://raw.githubusercontent.com/FishB0nes98/Tekken3Recompiled/HEAD/README.md (volume separado)
- https://heldgames.com/guides/ps1-recompilation-explained (Pepsiman no navegador, Destruction Derby 2)

---

## 4. Ordem sugerida para aplicar num título nosso
Só depois do jogo estável, nativo e otimizado:
1. **Sem código novo** (o jogador escolhe no launcher): resolução interna, textura com perspectiva (PGXP), filtro estável, pós-efeitos, rewind. Medir o fps com cada um.
2. **Widescreen 16:9:** `aspect_ratio` + `auto_screen_x`; depois sprites e HUD por jogo. Medir. Mais fácil no título B (3D).
3. **Carga sem espera de CD** e pular vídeos.
4. **Netplay:** só em jogo com multiplayer local; delay-sync primeiro, rollback depois.
5. Pacotes HD (textura e vídeo) e mods, se houver interesse.

Cada passo vira um `.md` em `docs/performance/` ou `docs/enhancements/` do projeto, com fps antes e depois. Com a melhoria desligada, o jogo continua idêntico ao original.

**Fontes deste bloco:** a ordem é recomendação nossa, a partir da regra de fases de [ENHANCEMENTS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/ENHANCEMENTS.md) e dos blocos 1–3.

---

## Fontes (consultadas em 22/12/2026)
**Docs locais do psxrecomp (`a4243da5`)**, em `ps1-police-chases/title-b/psxrecomp/docs/`:
- `WIDESCREEN.md`, `NATIVE-WIDE-PROJECTION.md`, `ADAPTIVE_SCREEN_MASKS.md`, `config_schema.md` (`[widescreen]`, `[netplay]`)
- `NETPLAY.md`, `NETPLAY_TOPOLOGY.md`, `ROLLBACK_MOTK_HOOKUP.md`, `GAME_PROJECT_SETUP.md`
- `ENHANCEMENTS.md`, `PLAYER_SETTINGS.md`, `HD_TEXTURE_PACKS.md`, `FMV_HD_TIMELINE.md`, `FRAME_GENERATION.md`, `LOAD_TIME_ZERO.md`, `POST_EFFECTS.md`, `SHADOW_ENHANCEMENTS.md`, `MOD_PACKAGES.md`, `STRING_TRANSLATION.md`, `NATIVE_PERIPHERALS.md`, `OPENXR_RENDERING.md`

**Projetos e páginas lidos:**
- [Ape Escape Recomp](https://raw.githubusercontent.com/mstan/ApeEscapeRecomp/HEAD/README.md)
- [Ridge Racer Type 4 Recomp](https://raw.githubusercontent.com/tetrisgm/RidgeRacerType4Recomp/HEAD/README.md)
- [Bloody Roar II Recomp](https://raw.githubusercontent.com/novapowers0/BloodyRoar2Recomp/HEAD/README.md)
- [Mega Man X6 Recomp](https://raw.githubusercontent.com/mstan/MegaManX6Recomp/HEAD/README.md)
- [Tekken 3 Recompiled](https://raw.githubusercontent.com/FishB0nes98/Tekken3Recompiled/HEAD/README.md)
- [OpenSpideyPS1 (Spider-Man)](https://raw.githubusercontent.com/GTTeancum/SpideyPS1recomp/HEAD/README.md)
- [MediEvil II Recomp](https://raw.githubusercontent.com/alexbeavs-ps1-ports/medievil-ii-recomp/HEAD/README.md)
- [RecompOne (outro framework, C#)](https://raw.githubusercontent.com/BlackLabelHQ/RecompOne/HEAD/README.md)
- [SotN com 16:9 nativo (generationamiga)](https://www.generationamiga.com/2026/07/11/castlevania-symphony-of-the-night-ps1-recomp-adds-native-169-widescreen/)
- [Crash Bandicoot recomp (generationamiga)](https://www.generationamiga.com/2026/08/09/crash-bandicoot-ps1-recomp-is-now-fully-playable-on-linux-and-windows/)
- [recomp.gg: Dino Crisis](https://recomp.gg/g/dino-crisis), [recomp.gg: Gran Turismo 2](https://recomp.gg/g/gran-turismo-2), [recomp.gg: PS1](https://recomp.gg/c/ps1)
- [allrecomps: PlayStation](https://allrecomps.com/consoles/playstation/)
- [heldgames: recompilação de PS1 explicada](https://heldgames.com/guides/ps1-recompilation-explained) (o autor diz que não rodou os ports)
- [Wiki de widescreen hacks em emuladores](https://emulation.gametechwiki.com/index.php/Widescreen_hacks)
- Não abriu: README do OpenGTPS1 (404).
