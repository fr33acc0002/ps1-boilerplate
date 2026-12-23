# Lições de um projeto de recompilação estática (PS1, título A)

Balanço do projeto em `ps1-metal-slug1/title-a/` (17 a 19/12/2026), feito com o framework psxrecomp. Os detalhes estão em `ps1-metal-slug1/title-a/docs/` (`DEVLOG.md`, `ISSUES.md`, `PERFORMANCE_DIAGNOSIS.md`, `bugfix-*.md`, `crash-fix-summary.md`).

---

## 1. Dicas para o próximo recomp

### Antes de começar
- **Descubra qual executável é o jogo de verdade.** O executável de boot do disco pode ser só um carregador. Aqui o `SLPS_009.50` tinha 53 KB e 311 funções; o motor era o `MET.EXE`, carregado do disco para a RAM em tempo de execução (8.509 funções). O `title.py add` só recompila o executável de boot, então o motor rodava interpretado a ~9 fps.
  - Verifique logo: liste os arquivos do disco (`.EXE`, `.BIN` grandes) e rode `dispatch_stats` no servidor de debug. Se a fração nativa estiver baixa, há código fora da recompilação.
- **Monte o cache AOT do executável real cedo** (`compile_overlays.py`). Com o cache, o código ficou 99,9% nativo. Compilar o motor inteiro leva ~1 h de gcc com 6 jobs; deixe rodando em segundo plano.
- **Tenha a BIOS retail (dump próprio) à mão desde o início**, mesmo que o padrão seja o OpenBIOS. Ela é a referência para separar "bug do jogo/recompilador" de "diferença da BIOS livre". Aqui, uma única rodada com `--bios` confirmou a causa do crash em minutos.
- **Use o build `quick` com `RelWithDebInfo`.** Debug puro roda a ~9 fps e engana nas medições.
- **Use um build separado com ferramentas de debug** (`-DPSX_DEBUG_TOOLS=ON`, aqui `build/debug`) para investigar. O `quick` fica para jogar.

### Durante a investigação
- **Meça antes de levantar hipóteses.** Gastei tempo com a hipótese "recursão por tail calls", que levou a um build inteiro (`build/tail`, CPS + clang) que não era necessário. Medir a profundidade de chamadas por quadro mostrou a causa real em uma rodada.
- **Quando o código parecer "estranho", leia a RAM e compare com o arquivo do disco.** Se a RAM difere do arquivo, alguém escreveu em cima. Rastreie as escritas naquele endereço (`wtrace_range`) para achar quem.
- **Um bug pode esconder outro.** Depois de corrigir o primeiro crash, o jogo foi mais longe e encontrou um segundo, com outra causa. Não declare "resolvido" antes de jogar além do ponto antigo.
- **Grave replays das sessões de teste.** O replay leva o jogo rápido até o ponto do problema, mesmo que saia de sincronia num executável diferente.
- **Meça o fps com o jogo em fase**, nunca em menu, pausa ou diálogo.
- **Use resolução interna 1x** (`PSX_INTERNAL_RESOLUTION=1x`) em CPU fraca. Em 4x, o fps caía de ~36 para ~23.

### Higiene do projeto
- **Não renomeie pastas de projeto depois do primeiro build.** O `CMakeCache.txt` grava caminhos absolutos; depois de renomear, o `ninja` falha em `VerifyGlobs.cmake`. Se precisar renomear:
  1. faça backup do `CMakeCache.txt`;
  2. troque o caminho com `sed`;
  3. apague `build/<modo>/_deps/*-subbuild`;
  4. rode `cmake -S . -B build/<modo>`.
- **Nunca rode `--help` no executável do jogo.** Ele não tem essa opção e abre o jogo.
- **Uma instância do jogo por vez.** O servidor de debug usa uma porta fixa (4370).
- **Um `.md` por bug, desde o primeiro dia** (`docs/bugfix-<causa>.md` + linha no `ISSUES.md`). Isso salvou o contexto quando a conversa foi resumida.

---

## 2. Ferramentas que instalei e usei

### Instaladas (tudo no disco externo, sem sudo)
| Ferramenta | Como | Para quê |
|---|---|---|
| `tools-venv/` (venv Python) | `python3 -m venv` | isolar as ferramentas Python |
| cmake 4.5.1, ninja 1.13.2 | `pip install` no venv | build do framework |
| capstone | `pip install` no venv | desmontar código MIPS da RAM e do executável |
| 45 pacotes `-dev` (X11, Wayland, ALSA, udev, dbus, pkgconf, `libxtst-dev`, `libxinerama-dev`...) | `apt-get download` + `dpkg -x` em `sysroot/root/` | compilar o SDL3 sem tocar no sistema |
| clang 18 | extraído no sysroot (`sysroot/root/usr/lib/llvm-18`) | build experimental `tail` (cauda garantida) |
| `env.sh` | escrito à mão | exporta `PATH`, `PKG_CONFIG_PATH`, `CMAKE_PREFIX_PATH`, includes, `LIBRARY_PATH` e `LD_LIBRARY_PATH` para o sysroot |

**Truques do sysroot sem sudo:**
- Reescrever os `.pc` (`=/usr` → caminho do sysroot).
- Religar os symlinks `.so` de desenvolvimento para as bibliotecas que o sistema já tem.
- Criar `sysroot/toollib/` com a `libpkgconf.so.3`, no `LD_LIBRARY_PATH`.
- Colocar os includes do dbus à mão no `C_INCLUDE_PATH`.
- Não extrair o `ccache` (ele quebra por falta de `libhiredis`).
- Citar nomes de `.deb` com `%3a` no `dpkg -x`.

### Do próprio framework
- `title.py add|generate|build`: cria e compila o projeto do título.
- `compile_overlays.py`: cache AOT (shards `.so` + `.ranges`).
- **Servidor de debug TCP** (`PSX_DEBUG_SERVER=1 --debug-port 4370`, JSON por linha). É a principal ferramenta. Comandos usados:
  - `frame`, `screenshot` (no Wayland, é a única forma de capturar a janela);
  - `read_ram`, `get_registers`, `dispatch_stats`;
  - `wtrace_range` e `wtrace_dump`: quem escreveu num endereço, CPU ou DMA;
  - `hle_dump`: chamadas à BIOS e se foram por HLE ou LLE;
  - `press`, `set_input`, `clear_input`: controle por script.
- **Relatório de crash** `psx_last_run_report.json` (motivo, PC, instrução, bloco).
- **Replays:**
  - gravação automática em `saves/replays/*.psxrpl`;
  - reprodução com `PSX_REPLAY_FILE`, `PSX_REPLAY_FAST=1` e `PSX_REPLAY_VERDICT`.

### Criadas por mim neste projeto
- No runtime:
  - `depth_chain`: profundidade de chamadas por quadro e cadeia de chamadas abertas. Também vai para o relatório de crash.
  - `interp_ds_xfer`: contador de desvios no delay slot.
- Scripts de apoio (scratchpad, temporários):
  - cliente TCP `dbg.py`;
  - controle `pad.py`;
  - bot de jogo `play2.py` (passa menus, anda, pula, atira, continua e para se o jogo travar);
  - desmontador `mipsdump.py` (capstone);
  - extrator de arquivo do ISO9660 `isoget.py`.

  **Atenção:** um script chamado `dis.py` sombreia o módulo `dis` do Python e quebra o capstone.

---

## 3. Como solucionei o encerramento inesperado (crash)

O jogo fechava sozinho por **dois defeitos em sequência**. Explicação completa em `ps1-metal-slug1/title-a/docs/crash-fix-summary.md`.

### Crash 1: `FATAL: dispatch recursion guard tripped` (~1 min de jogo)
1. **Medir:** criei o `depth_chain`. A profundidade era 1–2 até o quadro ~3325; depois, cada entidade do jogo deixava um nível aberto, até passar de 256.
2. **Olhar o código chamado:** o handler fazia `jal 0x80061CC8`, mas o começo dessa função na RAM tinha sido trocado por dados (`0x653C`, `0x196338`). Sem o prólogo, a função retornava para o lugar errado.
3. **Achar quem escreveu:** com `wtrace_range`, a escrita apareceu no quadro 1311, feita pelo `InitHeap` do OpenBIOS. O jogo chama `InitHeap(0x80061CC4)`, colado no próprio código.
4. **Comparar com a BIOS real:**
   - a retail só grava um zero ali e formata o heap no primeiro `malloc`, que o jogo nunca chama;
   - o OpenBIOS formata na hora e grava 8 bytes em cima do código.

   Com `--bios` retail, nenhum crash por mais de 16.000 quadros. Confirmado.
5. **Corrigir no núcleo** (`runtime/src/bios_hle.c`), só para o OpenBIOS: o `InitHeap` faz o mesmo que a retail e adia a formatação para o primeiro `malloc`. O estado vai no savestate.

### Crash 2: `execution completed, PC=0` (mais adiante na fase)
1. O relatório de crash apontou `interp_unsupported` em `0x800F2B50`: um `blez` dentro do delay slot de um `beqz`.
2. No R3000A isso é válido: o hardware executa numa ordem definida, e o jogo depende dela. O interpretador do runtime tratava o caso como inválido e zerava o PC.
3. **Corrigir no núcleo** (`runtime/src/dirty_ram_interp.c`): o interpretador agora segue a ordem do hardware.
   1. Executa o desvio A.
   2. Avalia o desvio B, que está no slot de A.
   3. Executa a instrução no destino de A, que é o slot de B.
   4. Segue para o alvo de B se ele foi tomado; senão, para o destino de A + 4.
4. **Verificar:** o replay levou o jogo à área do rio e o bot jogou dali. O trecho rodou 45 vezes sem crash.

### O que funcionou como método
- Corrigir na **causa**, no runtime, e não no sintoma. Aumentar o limite de recursão só esconderia o problema e iria contra a regra -1 do framework.
- Usar a **BIOS retail como oráculo**.
- Usar um **bot de teste** com controle por TCP para repetir o cenário sem depender de jogar manualmente.

---

## 4. Aprendizado com esse projeto

- **Os "bugs do jogo" quase sempre eram diferenças da plataforma emulada.** Os dois crashes vinham de pontos em que o ambiente não se comportava como o hardware ou a BIOS original: um efeito colateral da BIOS livre e um caso de CPU não implementado. O jogo estava certo.
- **A BIOS livre não é equivalente à retail em tudo.** Os efeitos colaterais na memória também importam, não só o valor que a função retorna. Jogos dos anos 90 contam com detalhes do tipo "essa chamada só grava um zero".
- **Na recompilação estática, nem todo código é estático.** Código carregado do disco em tempo de execução, overlays e trechos alterados na RAM caem no interpretador. É lá que aparecem os casos raros de CPU.
- **Os sintomas enganam.** "Recursão infinita" parecia problema de tail calls no código gerado. Era um retorno selvagem causado por código sobrescrito: a pilha crescia por outro motivo.
- **Ferramentas de observação valem mais que palpites.** Cada avanço real veio de uma ferramenta que mostrava o estado: `depth_chain`, `wtrace`, `hle_dump` e o relatório de crash. Quando a ferramenta não existia, criá-la (regra 15 do framework) foi mais rápido que continuar adivinhando.
- **Documentar durante, não depois.** A conversa foi resumida várias vezes; os `bugfix-*.md`, o `DEVLOG.md` e o `ISSUES.md` permitiram continuar sem perder o fio.
- **Restrições do ambiente moldam tudo.** Sem sudo, num disco NTFS (sem symlink nem bit de execução confiáveis) e com CPU fraca (i5-8265U), foi preciso montar um sysroot, usar resolução 1x e compilar com 2 jobs.

---

## 5. Armadilhas de ambiente (extra)
- O disco externo é NTFS (ntfs3): symlinks e permissão de execução podem falhar.
- No Wayland, só o comando `screenshot` do servidor de debug captura a janela. Ele às vezes devolve um quadro vazio azul-claro (defeito da ferramenta, ainda aberto).
- No zsh, um glob sem correspondência (`rm -f arquivo*`) aborta o comando inteiro.
- `pkill` por padrão pode não achar o processo; prefira o PID salvo num arquivo.
- O `ce_profile` do framework só funciona no Windows.
- O modo `release` do `title.py` exige a BIOS retail SCPH-1001 e remove o servidor de debug.

## 6. Checklist rápido para o próximo título (extra)
1. Dump próprio do disco e da BIOS. Nunca distribuir nem commitar.
2. `env.sh` + sysroot copiados deste projeto; testar `cmake` e `pkg-config`.
3. `title.py add/generate/build --mode quick` com `RelWithDebInfo`.
4. Rodar com o servidor de debug; `dispatch_stats` para medir a fração nativa.
5. Identificar executáveis e overlays carregados em runtime; gerar o cache AOT.
6. Build `debug` separado para investigação.
7. Abrir `docs/ISSUES.md` e `docs/DEVLOG.md` no primeiro dia.
8. No primeiro crash: relatório de crash, comparação com a BIOS retail, ferramenta de observação, correção no núcleo, documentação.

## 7. Estado em 19/12/2026 (extra)
- Os dois crashes estão corrigidos nos builds `debug` e `quick`. Falta teste humano além da área do rio da primeira fase.
- Em aberto:
  - sprites de soldados embaralhados (#11): pode ter a mesma causa do crash 1;
  - fps abaixo de 60 em CPU fraca;
  - o `build/tail` aponta para um caminho antigo.
- Nada commitado. As alterações estão no submódulo `psxrecomp` do título, no runtime.

---

## 8. Lições do título B (`ps1-police-chases/`, 19/12/2026)

Do zero ao jogo jogável com 99,99% nativo em ~2 h, a maior parte esperando o cache. Detalhes em `ps1-police-chases/docs/` (`DEVLOG.md`, `build-recipe-quick.md`, `PERFORMANCE_DIAGNOSIS.md`).

### O que acelerou
- **Ler o disco antes de tudo** com um leitor ISO9660 de ~100 linhas (SYSTEM.CNF, cabeçalho `PS-X EXE`, strings dos executáveis). Em 5 min ficou claro que o boot era só carregador (único arquivo referenciado: o motor; `t_addr` em memória alta, `0x80180000`) e qual era o motor. Isso vale como regra: **boot pequeno em endereço alto + `LoadImage` nas strings = carregador.**
- **Reaproveitar ambiente:** `. ps1-metal-slug1/env.sh` serve para qualquer projeto. Nada foi instalado.
- **Testar o patch de núcleo no upstream novo** com `git worktree add` numa pasta temporária + `git apply --check`. Escolher a versão fica sem risco.

### Armadilhas novas
- **`title.py add` clona o HEAD do upstream.** Para fixar a versão: `git init`, `git submodule add …psxrecomp`, `git -C psxrecomp checkout <commit>`, `git add psxrecomp`, e **só então** o `add`, que pula submódulo já presente.
- **Perfil AOT (`aot_overlay_pipeline.py extract`): coloque só o executável do motor**, não o de boot. Com os dois, deu `Expected 2 recipes, got 1`; o boot já é estático e não vira receita. Com o motor sozinho e `expected_records: 1`, passou em 10 s. No título A, o caminho oficial falhava por conflito de endereço; aqui funcionou.
- **Servidor de debug (versão `a4243da5`): uma conexão TCP por comando.** O servidor fecha depois de cada resposta; um cliente que manda vários comandos na mesma conexão dá `BrokenPipe`.
- **`perf` e `gdb -p` não funcionam nesta máquina sem sudo** (`perf_event_paranoid=4`, `ptrace_scope=1`). Para perfilar: iniciar o jogo **dentro** do `gdb` (pai-filho é permitido) ou usar os comandos do próprio servidor de debug.
- **Encerrar com SIGTERM não deixou o replay no disco** (bug #2 do título B, não investigado). Para ter replay, fechar a janela normalmente.
- **Start pula um vídeo por vez**: logos e intro são vídeos separados; mande Start algumas vezes, com screenshot entre elas.
- **99% nativo não garante velocidade.** O título B tem 99,991% nativo e roda a ~50% (thread principal saturada, interpretador ocioso). Fração nativa e velocidade são medidas diferentes; meça as duas.

### Comandos do servidor de debug que valeram ouro
| Comando | Para quê |
|---|---|
| `overlay_loader_status` | confirma que o cache carregou (`registered`, `last_msg … .so`) e dá `dispatch_native` × `dispatch_interp_fallback` **sem fechar o jogo** |
| `fmv_state` | prova que MDEC e XA estão ativos (`mdec_decode_count`, `xa_stream_active`) |
| `perf` | fps real apresentado e percentis de tempo de quadro |
| `vblank_rate` | confirma NTSC/PAL; `frame` conta vblanks, então quadros/s ÷ 60 = velocidade relativa |
| `dirty_ram_stats` | quantas instruções o interpretador executou (descarta ou culpa o interpretador) |
| `interp_ds_xfer` | confirma em 1 s que o patch de núcleo está no binário |

### Estimativa de tempo do cache AOT (i5-8265U, `--jobs 6`)
| Motor | Funções | Tempo |
|---|---|---|
| título A | 8.509 | ~1 h |
| título B | 3.197 | 45 min |

O número de funções sai no `extract` (`seeds=`) antes de compilar. Use para prever o tempo.

### Botões por script (ativos em baixo, `press` com `buttons`)
Start `0xFFF7` (65527) · X `0xBFFF` (49151) · X+esquerda `0xBF7F` (49023) · X+direita `0xBFDF` (49119). Fórmula: `0xFFFF & ~(soma dos bits)`; bits: Select 0, Start 3, cima 4, direita 5, baixo 6, esquerda 7, L2 8, R2 9, L1 10, R1 11, triângulo 12, círculo 13, X 14, quadrado 15.

### Checklist (acréscimos ao §6)
- Passo 0: ler o disco e identificar carregador e motor **antes** de criar o projeto.
- Passo 2.5: fixar o submódulo no commit escolhido antes do `title.py add`.
- Passo 5: perfil AOT só com o motor → `extract` → `compile_overlays` em segundo plano enquanto testa o boot interpretado.
- Ao validar: `overlay_loader_status` + `fmv_state` + `perf` + linha `native=` ao fechar.
- Abrir `build-recipe-quick.md` assim que o primeiro build bom existir, não no fim.

### Desempenho: medir a máquina antes de culpar o runtime (título B, 21/12/2026)
- **Esta máquina tem carga de fundo permanente:** cluster kind (3 nós Docker), aplicação compose, VLC, VS Code e navegador, com load ~4. No i5-8265U (15 W compartilhados entre CPU e GPU), isso custou **30–49% do fps em jogo**. Medição: 25–29 q/s na máquina normal contra 37,5 com VLC pausado, cluster pausado, perfil `performance` e nice 0.
- **Processos abertos pelo Claude em segundo plano podem herdar nice 5.** Para medir de forma justa, abra o jogo com `systemd-run --user --wait --pipe -E PATH=… -E LD_LIBRARY_PATH=… <cmd>`, que roda com nice 0 e enxerga o Wayland.
- **Pausa reversível para medir:** `kill -STOP/-CONT <pid>` (VLC), `docker pause/unpause <nós do kind>`, `powerprofilesctl set performance/balanced`. Coloque tudo num script com `trap restore EXIT` para garantir que volte.
- **Para descartar driver ou GPU:** compare `--renderer software` com `--renderer opengl` na mesma cena. Se derem quase o mesmo, o gargalo é a CPU da emulação. O build `quick` vem com `PSX_ENABLE_VULKAN=OFF`: `--renderer vulkan` cai em silêncio para OpenGL (só o log avisa).
- **Benchmark determinístico:** contar quadros do jogo (`frame`) contra o relógio, em trechos fixos (boot sem entrada; N quadros em jogo). Rode duas vezes: a variação entre execuções iguais aqui foi ~15%.
- **Navegação por script deve ser guiada pela tela** (largura do `screenshot`: menu 640, partida 384 neste jogo) e abortar se a tela não for a esperada. **Nunca segure X numa tela desconhecida:** pode cair num SAVE e gravar no memory card. Confira o hash de `saves/card1.mcd` antes e depois.
- **`perf` e `gdb -p` não funcionam aqui sem sudo.** O perfil precisa iniciar o jogo dentro do `gdb`.
- **Resultado no título B:** só remover o cluster kind e fechar o VLC levou o jogo de 25–29 para ~35,7 q/s (+25–40%). O perfil `performance` acrescentou pouco (37,5). **Antes de medir ou jogar, desligue o cluster e o player de vídeo.**
- **A intro/FMV é sincronizada pelo relógio real (áudio), não por quadros do jogo.** Um benchmark que espera "até o quadro N" chega a telas diferentes quando a máquina fica mais rápida ou mais lenta. Neste jogo, uma espera longa cai no **modo demonstração**. Navegue sempre pela tela (largura da captura) e trate a demonstração (aqui: Start → PAUSE → 2× baixo → X em QUIT).
- **Se o usuário começar a jogar numa janela aberta por um script**, congele o script (`kill -STOP <pid do script>`) em vez de matar o jogo, e meça só lendo (`frame`, `perf`).
- **Na bateria, esta máquina limita a CPU a ~1,8–1,9 GHz e o jogo perde ~40%** (título B: ~36–40 → ~21 q/s). Antes de medir, confira `cat /sys/class/power_supply/ADP1/online` (1 = tomada) e registre isso junto com cada medição. Uma queda súbita num benchmark sem aumento do contador `thermal_throttle` indica energia, não temperatura.
- **Render thread (`PSX_RENDER_THREAD=1`) no título B:** +~9% na tomada (uma amostra) e neutro na bateria. Ajuda pouco quando o gargalo não é o desenho, mas não atrapalha.
- **Perfil de CPU sem sudo:** use primeiro o amostrador embutido do runtime (`host_sampler.c`, sempre ligado nos builds com anéis de diagnóstico): comando TCP `host_profile` + `psxrecomp/tools/host_profile.py --port 4370 --exe <exe> --frames N`. Alternativa: gdb como **pai** do jogo, amostrando com `kill -USR2` e `handle SIGUSR2 stop print nopass`. **No gdb, `noprint` implica `nostop`.** Com `stop noprint`, o jogo nunca para.
- **Perfil do título B na partida:** o custo é do motor de emulação (ciclos/timers ~26%, despacho ~14%, memória ~11%), não do jogo (~13–35%) nem do desenho (GPU 1%). Os anéis de diagnóstico do build de desenvolvimento custam ~7%.
- **Organize as frentes de desempenho em `docs/performance/NN-<frente>.md`** (estado, plano, resultados), com um README de índice. O usuário pediu esse formato.
- **Anéis de diagnóstico** (`PSX_DIAGNOSTIC_RINGS`): só saem no modo `release` (`title.toml` `[build] release_diag_rings = false`, `release_tcp_debug = true` para manter o bench). No título B valeram só **+3%**, contra até 7% estimados pelo perfil por amostragem. **Meça; não confie no perfil como estimativa de ganho.**
- **`idle_skip`:** teste com `PSX_IDLE_SKIP=1` antes de qualquer coisa. O `PSX_IDLE_SKIP_EXT=1` sozinho não faz nada: exige sites auditados no `game.toml` (o log avisa "0 audited site(s)"). No título B, nenhum dos dois ajudou.
- **PGO do psxrecomp com gcc** (`psxrecomp_cli.py rebuild --force-pgo`): na `a4243da5`, o treino compila com `PSX_DEBUG_TOOLS=ON` e a otimização com `OFF`, e o gcc recusa o perfil (coverage mismatch). Aplicar `ps1-police-chases/docs/patches/pgo-consistent-debug-tools.patch` e `pgo-atomic-counters.patch` (`-fprofile-update=atomic`: o runtime é multithread e os contadores comuns corrompem o perfil). Copie o cache AOT para o build de PGO **antes** do treino (sem ele, o perfil é do interpretador). Use `--train-secs` longo o bastante para o jogo passar da intro (o treino roda sem controle). No título B, o PGO deu **+6% em jogo**, o melhor ganho de build.
- **Benchmark no Wayland: a janela do jogo precisa ficar visível.** Escondida (minimizada, coberta por outra em tela cheia, outra área de trabalho), a troca com vsync espera o frame callback que não vem e o jogo cai para ~1–2 q/s com CPU ~0% (TCP `perf`: p50 ≈ 1.000.000 us). Se uma execução der esse padrão, é inválida; não é desempenho. **Causa confirmada no título B (issue #4):** a SDL3 usa X11 via **XWayland** neste GNOME. Com vsync, o Mesa (`loader_dri3_get_buffers`) espera o Present, que o XWayland completa a ~1 Hz com a janela oculta. Reproduz-se minimizando com `xdotool` (pacote no sysroot). Afeta qualquer build (a impressão de "só release" foi coincidência). **Contorno: `PSX_VSYNC=0`** (mesma velocidade com a janela visível; não trava com ela oculta). Use em benchmarks e no lançador. Para capturar um travamento: gdb como pai + `SIGUSR2` + `thread apply all bt`.

### Desempenho: LTO no runtime é o ajuste de compilador que mais rende (21/12/2026, título B)
- `-DPSX_RUNTIME_IPO=ON` (LTO, opção experimental do framework) + PGO treinado em partida real deu **+10,5% em jogo** sobre o mesmo PGO sem LTO. O boot caiu 4%, porque o PGO otimiza o que o treino viu. Já o `-O3` no runtime e o `-O3 -march=native` no cache do jogo deram ~0.
- Motivo: o runtime tem muitas funções pequenas em arquivos diferentes (memória emulada, despacho, GPU); só o LTO deixa o gcc embuti-las entre arquivos.
- **PGO e mudanças:** qualquer mudança de código (até um patch de núcleo) ou de flags (`-march=native`) invalida os `.gcda` daquele arquivo. O gcc falha com `coverage-mismatch`, e é preciso treinar de novo. Os nomes dos `.gcda` codificam o caminho do build: para reaproveitar perfis em outro diretório, renomear `#<build-antigo>#` → `#<build-novo>#`.
- **Treino com partida real:** um script que navega até a partida pelo TCP (`press`) e dirige por 2×180 s deu +1,9% sobre o treino do modo demonstração. O build instrumentado (`-fprofile-update=atomic`) roda a ~10 q/s; cada rodada leva ~12 min.
- **Chamadas nativas diretas** (`PSX_NATIVE_STATIC_CALLS`/`TAIL_CHAINS`) não agem nos shards do cache AOT (`!PSX_OVERLAY_DLL_BUILD`). Se o motor roda do cache, a opção não ajuda.
- **Self-heal de vsync:** o bloqueio do XWayland com a janela oculta ocorre no primeiro desenho no back buffer, não na troca. A correção mede a apresentação inteira (`present-self-heal-whole-present.patch`).

## 9. Lições do título D (22/12/2026): widescreen e menu
- **Testar ao vivo antes de programar:** `display_aspect` pelo servidor de debug mostra em minutos se o jogo desenha além do 4:3.
- **No psxrecomp, widescreen é um mod do título.** O `game.toml` não liga.
- **HUD por tabela exata de elementos,** não por posição na tela.
- **Conferir a pausa:** sem 3D novo, a imagem volta para 4:3.
- **Mudou `mod_instruction_sites`? Recompilar os módulos nativos.** Eles param de carregar sem erro.
- **Não medir com vsync e o PC parado.**
- Detalhes: `../09-widescreen-e-menu.md`.

## 10. Lições dos títulos E e F (23/12/2026)
- **Buraco na lateral tem três causas:** descarte por vértice, cone de visão do mapa e oclusão. Conferir as três.
- **Quem decide a tela larga é o laço da fase,** não a contagem de vértices, se o menu tiver 3D.
- **HUD pela lista de desenho pronta** (`DrawOTag`); texto do meio não se move; peça que gira segue o fundo.
- **Telas raras escondem defeitos:** deixar o tempo acabar, morrer, esperar elementos tardios.
- **Tela preta na partida com OpenBIOS:** procurar `Couldn't find C0 patch hash` no log.
- **LTO no runtime** vale também no Windows com clang.
- **Teste do cartão com valor diferente do padrão,** senão não prova nada.
- Casos e números: `../06-casos-titulos-e-e-f.md`.
