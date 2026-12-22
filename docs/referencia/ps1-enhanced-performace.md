# PS1: soluções para pouco fps e travadas (stutter) em recomps

Pesquisa de 22/12/2026. Complementa o `ps1-enhanced.md` (melhorias) e o `ps1-boilerplate/docs/03-desempenho.md` (o que já medimos).

Fontes:
1. **Docs e código do psxrecomp que já temos** (`ps1-police-chases/title-b/psxrecomp/`, versão fixada `a4243da5`). Conferi no código ou no `CMakeCache.txt` que as opções citadas existem nessa versão.
2. **Nossas medições** nos títulos A e B (`ps1-police-chases/docs/performance/`, `ps1-metal-slug1/docs/PERFORMANCE_DIAGNOSIS.md`).
3. **READMEs e notas de versão dos projetos publicados no GitHub**: Ape Escape, Mega Man X6, Bloody Roar II, Ridge Racer Type 4, Tekken 3, Spider-Man, MediEvil II, gt2-multiplayer, RecompOne e o README do próprio psxrecomp.
4. **Fóruns de emulação** (RetroPie, libretro). São casos vizinhos, não de recomp; usar só como lista de suspeitos.

Itens marcados **não testado** ainda não foram medidos por nós.

---

## 0. Primeiro passo: descobrir qual dos três problemas é

"Pouco fps" e "travada" são três problemas diferentes, e cada um tem outra solução. O medidor que já usamos (`Game NN FPS xx.x ms (max yy)  N.NNx`, tecla F) separa os três:

| Sintoma no medidor | Problema | Causa | Seção |
|---|---|---|---|
| `N.NNx` abaixo de 1,00 (por exemplo 0,62x) | **A. Máquina lenta**: a emulação não chega a 60 vblanks/s, e o jogo inteiro fica em câmera lenta | custo de CPU por quadro no computador | §1 |
| `1.00x`, mas o `FPS` do jogo cai em cenas cheias (30 → 20) | **B. Lentidão original**: o próprio PS1 perdia quadros ali | o código do jogo não cabia no tempo de um quadro no PS1 | §2 |
| média boa, mas `max` com picos (por exemplo 16,7 ms com picos de 80 ms) | **C. Travada (hitch)**: um quadro isolado demora muito | compilação, leitura de disco, apresentação, áudio, outro processo | §3 |

Regra de medição (já no `03-desempenho.md`): medir em fase, nunca em menu, pausa ou vídeo, com 3 execuções alternadas. Para travadas, o framework pede **janelas de 120 s** (`PERFORMANCE_CAMPAIGN.md`) e olhar o pior quadro e os percentis (p95/p99), não a média.

---

## 1. Problema A: a máquina não dá conta (velocidade abaixo de 1,00x)

É o caso do título B nesta máquina (i5-8265U de 15 W): começou a 25–29 q/s e chegou a ~57 q/s. O que já foi medido está no `03-desempenho.md`. Resumo, na ordem de ganho:

| Solução | Ganho medido por nós | Estado |
|---|---|---|
| **Cache AOT do motor** (código nativo de 25% para 99,9%) | ~9 → ~36 q/s (título A) | obrigatório |
| `RelWithDebInfo` em vez de Debug | 9 → 23 q/s | obrigatório |
| Resolução interna 1x | 23 → 36 q/s (título A) | sempre numa CPU fraca |
| Máquina limpa (sem cluster/VLC) e **na tomada** | +25–40% (a bateria tira 40%) | sempre |
| LTO no runtime (`PSX_RUNTIME_IPO=ON`) | +10,5% | adotado |
| Render thread (`PSX_RENDER_THREAD=1`) | +9% | adotado |
| PGO (com treino de partida real) | +6% e +1,9% | adotado |
| Release sem anéis de diagnóstico | +3–4% | adotado |
| `-O3`, `-march=native` no cache, chamadas nativas diretas, `idle_skip` simples | ~0 | descartado |

O que ainda dá para tentar, do mais barato ao mais caro:

1. **Present thread** (`PSX_PRESENT_THREAD=1`, opcional, só com o render thread ligado; `RENDER_THREAD.md`). Tira o `SwapWindow` da thread de renderização: ela só deixa uma "cerca" e entrega a imagem a uma terceira thread. No macOS, o swap custava 6–9 ms por quadro. No nosso caso (Mesa/XWayland), o swap já causou a issue #4. **Não testado.** Custa um teste de minutos, sem recompilar.
2. **Resolução dinâmica** (`[video] dynamic_resolution`, opção "Auto" do launcher; `config_schema.md`). Baixa a escala interna quando falta tempo de GPU. Na nossa máquina o gargalo é a CPU (software ≈ OpenGL), então o ganho esperado é pequeno. Serve para quem quiser 2x ou 4x sem cair de velocidade. **Não testado.**
3. **Frente 5c: `-march=native` no runtime.** Exige treinar o PGO de novo (~40 min). Expectativa de 0–3%.
4. **Frente 8b: `idle_skip` com laços auditados.** Pula o laço em que o jogo espera o vblank sem fazer nada. Em outro jogo deu ~25%. É ajuste por jogo (fase de enhancements) e **precisa da sua aprovação** antes de mexer no `game.toml`.
5. **Pacing nativo** (`PSX_NATIVE_HOST_PACING`). Troca os `sleep` de 1 ms com até 2 ms de espera ativa por uma espera de microssegundos. Reduziu 18–25% do uso de CPU por vblank no Ape Escape e no Tomba (`docs/performance/native-host-pacing/README.md`). **Já vem ligado** nos nossos builds (`PSX_NATIVE_HOST_PACING:BOOL=ON`, perfil `ENHANCED`); só vale conferir em todo build novo.

O que **não** resolve o problema A:
- Pacotes HD, PGXP, supersampling e widescreen. Só pioram: medir antes de ligar cada um.
- "Turbo" (vblank a 75/120 Hz do Bloody Roar II). Acelera o jogo inteiro, inclusive a jogabilidade, e exige ainda mais CPU.

---

## 2. Problema B: o jogo já era lento no PS1 (velocidade 1,00x, fps do jogo cai)

Muitos jogos de PS1 perdiam quadros no aparelho original em cenas cheias: o código não cabia entre dois vblanks. Um recomp fiel reproduz isso. Não é defeito, mas dá para melhorar.

### A solução do framework: `[timing] guest_cycle_scale` (o "overclock" fiel)
- **Como funciona** (`config_schema.md` §Timing): o recompilador não emula ciclos da CPU de verdade. Cada instrução MIPS soma um custo fixo ao relógio do PS1, e o vblank, os timers, o CD, a SPU e o DMA seguem esse relógio. Com `guest_cycle_scale = N`, cada instrução custa 1/N, mas os dispositivos ficam no tempo real do hardware. Resultado: cabe N vezes mais código do jogo em cada quadro, e o áudio e o CD não aceleram.
- **Caso publicado: Ape Escape v0.5.1.** Com a escala 2 (a menor que resolveu), Crabby Beach foi de **29,06 fps com 18 quadros atrasados em 8 s para 30,06 fps** com todos os quadros exatos. Sete áreas cheias pararam de perder quadros, e saves, troca de área, cartão de memória e áudio continuaram corretos.
- **Efeito colateral e como contornar (v0.5.2):** a escala também fez menus e cenas que se medem pela própria carga de trabalho virarem quadro cedo demais. Na briefing, foram 417 trocas de quadro em vez de 64. A correção foi o **gate**: `guest_cycle_scale_gate = [{ addr = …, value = … }]` liga a escala só quando um byte da RAM indica "em fase". O Ape Escape usa o byte de fase de tela do próprio jogo.
- **Variante mais leve:** `guest_cycle_scale_batch = true` agrupa as cobranças de ciclo e deu o mesmo resultado quadro a quadro em 9.000 quadros de Ridge Racer 4.
- **Para testar sem mexer no `game.toml`:** `PSX_GUEST_CYCLE_SCALE=2` (só para teste).
- **Custo no computador:** com mais código do jogo por quadro, a CPU do computador trabalha mais. Nesta máquina, que já está no limite, isso pode transformar o problema B no problema A. Medir.
- **Regra -1:** é ajuste por jogo (`game.toml`) e só vale na fase de enhancements, desligado por padrão.

### Outras saídas para o problema B
- **60 fps por interpolação de geometria** (`FRAME_GENERATION.md`): apresenta câmera e modelos a 60 sem mudar a lógica. Está em reconstrução no nosso pin; a versão antiga foi removida (`FRAME_RATE.md`).
- **Turbo** (vblank mais rápido): acelera o jogo inteiro. Não serve para corrigir lentidão, só para quem quer o jogo mais rápido.

---

## 3. Problema C: travadas (picos isolados de frametime)

### Causas conhecidas e a solução de cada uma
| Causa | Como aparece | Solução no framework | Onde |
|---|---|---|---|
| **Código de overlay ainda interpretado** (área nova do jogo) | trecho inteiro mais lento até o código virar nativo | cache AOT completo antes de jogar; os releases já trazem a pasta `cache/` pronta ("ganha velocidade jogando", MMX6) | `AOT_SHARDING.md`, README do MMX6 |
| **Compilação síncrona na primeira passagem** (sljit na thread do jogo) | um pico no momento em que a área nova aparece | compilação **assíncrona**: o interpretador segue, uma thread compila e entrega o arquivo pronto, e na próxima chamada o código já é nativo | `ASYNC_OVERLAY_COMPILE.md` |
| **Trabalho do cache na thread principal** (serializar captura, `dlopen`, reescanear o cache, CRC32 a cada despacho) | picos curtos e repetidos | Overlay Cache V2: identidade por função, trabalho fora da thread do jogo, publicação atômica | `OVERLAY_CACHE_V2.md` |
| **Shard compilado durante o jogo e carregado pela thread principal** | pico no primeiro uso | correção `PSX_SHARD_PUBLISHED` (o compilador anuncia o shard) e recusa de toolchain divergente; achado no Legend of Dragoon | `HOST_WALL_TIME_RINGS.md` |
| **Leitura de disco** (CD emulado a 1x) | telas de carga longas e, em jogos que leem durante a fase, picos | "Seamless Loading": prepara os recursos do disco num cache verificado e serve da memória pelo próprio carregador do jogo (MMX6); "CD Speed" acelera só o drive, sem acelerar o jogo (Bloody Roar II) | README do MMX6 e do BR2; `LOAD_TIME_ZERO.md`, `disc-speed.md` |
| **Apresentação/vsync** (swap bloqueando) | quadros de 1 s com a janela oculta (nossa issue #4) ou espera de 6–9 ms por quadro | já corrigido por nós no núcleo (`present-self-heal-whole-present.patch`); present thread (§1); `PSX_VSYNC=0` como alternativa | `bugfix-release-stall-1s-per-frame.md`, `RENDER_THREAD.md` |
| **Espera grossa do pacer** (`sleep` de 1 ms) | frametime irregular, CPU gasta em espera ativa | pacing nativo de microssegundos (já ligado, §1) | `native-host-pacing/README.md` |
| **Buffer de áudio curto** | estalos e engasgos de som em quadros sem áudio | `[audio] buffer_ms` (30–500, padrão 180); o jogador pode mudar em General Settings | `config_schema.md` §Audio |
| **Outro processo** (cluster, VLC, indexador) ou CPU no modo bateria | picos aleatórios | máquina limpa, na tomada, perfil `performance` (medido: +25–40%) | `03-desempenho.md` |

Fóruns de emulação apontam mais suspeitos. São de outros emuladores, mas vale descartá-los:
- vibração do controle ligada causava travadas curtas em alguns casos;
- disco lento (cartão SD) também;
- taxa de atualização do monitor diferente de 60 Hz.

### Como achar a causa de uma travada (sem adivinhar)
O framework grava continuamente o tempo de cada quadro e de cada operação que pode bloquear. Para investigar, consulta-se uma janela que já aconteceu, sem preparar nada antes (`HOST_WALL_TIME_RINGS.md`):
- `frame_wall_ring`: guarda, por quadro, o tempo real, as instruções interpretadas, as falhas de página e os KiB lidos. Cobre os últimos ~36 min.
- `host_span_ring`: guarda toda operação de 50 µs ou mais, com o tipo (`lazy_load`, `dll_register`, `loader_rescan`, `disc_read`, `frame_present`, `ac_child` etc.).
- `host_profile`: amostra a CPU a 1 kHz. Só existe no build com ferramentas de debug (o nosso `build/debug`/`quick`).
- **Leitura:** pegar o quadro longo, descontar o tempo coberto pelos spans e ver o que sobra. O que nenhum span explica é código do jogo ou da emulação; aí se olha o `host_profile` daquela janela. O Legend of Dragoon tem um script pronto que junta os dois (`lod_hitch_report.py`); para nós, seria um script genérico em `ps1-boilerplate/scripts/`.
- **Atenção:** o build final (`rel-pgo-lto`, sem anéis) pode não ter tudo isso. Investigar travadas no `quick` e confirmar no final.

---

## 4. Para os nossos títulos

### Título B (~57 q/s em jogo, 0,96x)
- **Problema A**, quase resolvido. Faltam ~4%. Próximos testes, do mais barato ao mais caro: present thread (minutos), depois 5c (`-march=native`), depois 8b (`idle_skip` auditado, com sua aprovação).
- **Problema C**: nunca medido. Pendente no `STATUS.md`: "estabilidade do frametime (p95/p99, `max`)". Proposta: janela de 120 s em partida no `quick`, lendo `frame_wall_ring` e `host_span_ring`, e depois o mesmo trecho no `rel-pgo-lto` só pelo medidor (`max`).
- **Problema B**: não sabemos se o jogo perde quadros no PS1. Se o medidor mostrar 1,00x e o fps do jogo cair em perseguições cheias, testar `PSX_GUEST_CYCLE_SCALE=2`. Mas a CPU está no limite, então é provável que piore o A.

### Título A (Metal Slug; ~36 q/s medido antes do cache completo)
- Primeiro o bug do `dispatch recursion guard`, que fecha o jogo. Depois, medir em fase com o cache do `MET.EXE` completo.
- A série tem fama de ficar lenta em cenas cheias de inimigos e explosões (conhecimento geral, não verificado aqui; confirmar com o medidor em 1,00x). Se for o caso, é o **problema B**, e é exatamente o caso do `guest_cycle_scale` com gate de "em fase". É candidato forte na fase de enhancements.
- O `MET.EXE` tem 8.509 funções e partes ainda interpretadas causam travadas (problema C). O cache AOT completo, ou a compilação assíncrona, resolve.

---

## 5. Ordem sugerida
1. **Diagnosticar** com o medidor: a velocidade está abaixo de 1,00x? O fps cai com 1,00x? Há picos no `max`?
2. **Problema A**: aplicar o que já está validado (`03-desempenho.md`: cache AOT, 1x, tomada, render thread, LTO + PGO). Testar o present thread.
3. **Problema C**: janela de 120 s com os anéis, para achar a causa. Corrigir no núcleo (cache AOT completo, compilação assíncrona, `buffer_ms`).
4. **Problema B** (fase de enhancements, desligado por padrão): `guest_cycle_scale` com gate de "em fase", medindo também o problema A.

Cada teste vira um `docs/performance/NN-<frente>.md` do projeto, com fps, `max` e p95/p99 antes e depois.

---

## Fontes (consultadas em 22/12/2026)
**Docs locais do psxrecomp (`a4243da5`)**, em `ps1-police-chases/title-b/psxrecomp/docs/`:
- `config_schema.md` (§Timing `guest_cycle_scale`, §Audio `buffer_ms`, `dynamic_resolution`)
- `RENDER_THREAD.md` (render e present thread), `performance/native-host-pacing/README.md`
- `HOST_WALL_TIME_RINGS.md`, `FRAME_TRACE.md`, `PERFORMANCE_CAMPAIGN.md`, `HOST_OPTIMIZATION_CONTRACT.md`
- `ASYNC_OVERLAY_COMPILE.md`, `OVERLAY_CACHE_V2.md`, `AOT_SHARDING.md`
- `LOAD_TIME_ZERO.md`, `disc-speed.md`, `FRAME_RATE.md`, `FRAME_GENERATION.md`
- Na web: [config_schema.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/config_schema.md), [RENDER_THREAD.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/RENDER_THREAD.md), [HOST_WALL_TIME_RINGS.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/HOST_WALL_TIME_RINGS.md), [ASYNC_OVERLAY_COMPILE.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/ASYNC_OVERLAY_COMPILE.md), [OVERLAY_CACHE_V2.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/OVERLAY_CACHE_V2.md), [PERFORMANCE_CAMPAIGN.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/a4243da598516bf9db6447cab104d4cf5555e95e/docs/PERFORMANCE_CAMPAIGN.md)

**Nossos docs:** `ps1-boilerplate/docs/03-desempenho.md`, `ps1-police-chases/docs/performance/` (frentes 01–11, `ordem-restantes.md`), `ps1-police-chases/STATUS.md`, `ps1-metal-slug1/docs/PERFORMANCE_DIAGNOSIS.md`.

**Projetos no GitHub:**
- [Ape Escape Recomp: README](https://raw.githubusercontent.com/mstan/ApeEscapeRecomp/HEAD/README.md) e [RELEASE_NOTES](https://raw.githubusercontent.com/mstan/ApeEscapeRecomp/HEAD/RELEASE_NOTES.md) (v0.5.1/v0.5.2: escala de ciclos e gate)
- [Mega Man X6 Recomp](https://raw.githubusercontent.com/mstan/MegaManX6Recomp/HEAD/README.md) (Seamless Loading, cache que cresce jogando)
- [Bloody Roar II Recomp](https://raw.githubusercontent.com/novapowers0/BloodyRoar2Recomp/HEAD/README.md) (CD Speed, Fast Loading, Turbo)
- [psxrecomp: README](https://raw.githubusercontent.com/RetroPortingToolKit/psxrecomp/HEAD/README.md) (interpretador como rede de segurança, compilado em segundo plano)
- [gt2-multiplayer](https://raw.githubusercontent.com/ianitsky/gt2-multiplayer/HEAD/README.md) (carga lenta conhecida na largada; RecompOne, C#)
- Lidos sem informação de desempenho: [Ridge Racer Type 4](https://raw.githubusercontent.com/tetrisgm/RidgeRacerType4Recomp/HEAD/README.md), [Tekken 3](https://raw.githubusercontent.com/FishB0nes98/Tekken3Recompiled/HEAD/README.md), [Spider-Man](https://raw.githubusercontent.com/GTTeancum/SpideyPS1recomp/HEAD/README.md), [MediEvil II](https://raw.githubusercontent.com/alexbeavs-ps1-ports/medievil-ii-recomp/HEAD/README.md), [RecompOne](https://raw.githubusercontent.com/BlackLabelHQ/RecompOne/HEAD/README.md)

**Fóruns (emulação, não recomp):**
- [RetroPie: PSX stuttering in some 3D games](https://retropie.org.uk/forum/post/68661)
- [RetroPie: Slowdown on PS1 games](https://retropie.org.uk/forum/post/234216)
- [libretro: brief pauses with PSX core](https://forums.libretro.com/t/best-workaround-for-brief-pauses-when-using-psx-core-possibly-solved/11203)

A busca na web por "psxrecomp stutter" não achou nada específico. As soluções práticas estão nos docs do framework e nas notas de versão dos projetos.
