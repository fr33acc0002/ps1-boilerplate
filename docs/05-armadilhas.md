# 05. Armadilhas de ambiente e de processo

## Máquina e sistema
- **Disco externo NTFS (ntfs3):** symlinks e bit de execução podem falhar.
- **Sem sudo:** `perf_event_paranoid=4` e `ptrace_scope=1` impedem `perf` e `gdb -p`. Para perfilar ou capturar pilhas, o jogo precisa rodar **dentro** do gdb.
- **CPU fraca (i5-8265U, 15 W com a GPU):** builds com `-j2`; o cache AOT pode usar 6 jobs, mas com `-O3` o `cc1` chega a 7,5 GB de RAM.
- **Carga de fundo** (cluster kind, VLC, VS Code, navegador) custa 30–49% do fps. **Na bateria**, −40%.
- **Wayland/GNOME:** a SDL3 usa X11 via XWayland. Com vsync e a janela oculta, o jogo trava a 1 q/s (`04-depuracao-e-crashes.md`). Só o `screenshot` do servidor de debug captura a janela. O `xdotool` (no sysroot) minimiza e restaura com `LD_LIBRARY_PATH=$SYSROOT/usr/lib/x86_64-linux-gnu`.
- **zsh:** um glob sem correspondência (`rm -f arquivo*`) aborta o comando inteiro.
- **`pkill`** pode não achar o processo: guardar o PID em arquivo e parar **só os processos que você iniciou**.
- O `ce_profile` do framework só funciona no Windows.

## Projeto e framework
- **Nunca rodar `--help` no executável do jogo:** ele não tem a opção e abre o jogo.
- **Uma instância do jogo por vez** (a porta 4370 é fixa).
- **Não renomear a pasta depois do primeiro build.** Se for inevitável: backup do `CMakeCache.txt`; `sed` do caminho antigo nos arquivos de texto do build (sem mexer no cache AOT); apagar `build/<modo>/_deps/*-subbuild` e o cache do recompilador (`psxrecomp/recompiler/build`); `cmake -S . -B build/<modo>`.
- **`title.py add` clona o HEAD:** fixar o submódulo antes.
- **`python3 -I` quebra o `title.py`** (import).
- **Um script chamado `dis.py` sombreia o módulo `dis`** do Python e quebra o capstone.
- **Modo `release`:** exige a BIOS retail SCPH-1001 (`PSXRECOMP_BIOS_SCPH1001_IMAGE` ou `--bios`), remove o servidor TCP e os anéis (a menos que `title.toml [build] release_tcp_debug=true` / `release_diag_rings=true`) e exclui os mods `cd-speed`/`fast-loading`. O cache do `quick` funcionou no release só copiando a pasta.
- **Com `PSX_NO_DEBUG_TOOLS`**, o servidor TCP só abre com `PSX_DEBUG_SERVER=1`.
- **`_debug_quit` do `psxrecomp_cli.py`** usa `os.kill(pid, 0)`: processos zumbis fazem o CLI imprimir "unavailable". É só cosmético.
- **Perfil AOT com dois executáveis** dá `Expected 2 recipes, got 1`: colocar só o motor.
- **Start pula um vídeo por vez:** logos e intro são vídeos separados.
- **Controles (`keybinds.ini`)**: mudar só o `[player1]`. Os arquivos ficam em `build/<modo>/` e somem numa recompilação limpa; manter cópia em `docs/controles/`.

- **Definição de compilação por arquivo pode não chegar ao código:** `dma.c` é incluído por `dma_media_jobs.c`. Usar definição do alvo e **conferir no binário** com um contador.
- **`dma_gpu_ll.h` é copiado para a ferramenta dos overlays:** não mexer nele, para não invalidar o cache AOT.
- **Save state é ligado ao renderizador:** o gravado com OpenGL falhou ao carregar no renderizador por software. O memory card não passa por isso.
- **Modos trancados pelo jogo:** o teste automático só alcança o que está liberado; contar com um save de progresso.
- **Mudar `mod_instruction_sites` desliga os módulos nativos sem avisar:** a identidade do código gerado muda e eles deixam de carregar. Rodar `compilar_overlays.py` de novo e conferir os despachos nativos (título D).
- **Medir com vsync e o PC parado engana:** o Windows baixa a taxa de composição e o jogo dá 19 a 32 fps; com `PSX_VSYNC=0`, 60 (títulos D, E e F). Medido com `DwmFlush` e o jogo fechado: 26 Hz.
- **`PSX_VSYNC=0` vaza para as configurações:** entrar pelo PLAY com a variável definida grava `vsync = "immediate"` no `settings.toml`. Voltar para `on` antes de entregar.
- **O contador nativo/interpretado do `overlay_loader` engana.** Usar `dirty_ram_stats.insns_run` por quadro, de até 565 mil: os títulos E e F ficam em menos de 1%.
- **Comparar RAM acha falsos candidatos:** no título F, o "estado do jogo" era um contador de animação. Conferir no código quem escreve no endereço.
- **`Couldn't find C0 patch hash` com tela preta:** a OpenBIOS não conhece a variante da biblioteca que altera o kernel. Pistola de luz: patch 10, gerado por `scripts/openbios_initgun2.py`; outra variante segue o mesmo caminho.
- **"Travou" pode ser regra do jogo:** no título F o relógio parado era o fim do tempo, esperando o Start. Ver a tela antes de depurar.
- **No menu do jogo, voltar pode descartar:** no título E, triângulo é "Abort" e a opção mudada não é gravada. Testar o cartão saindo pela linha de confirmação e com um valor diferente do padrão.
- **O `title.py add` traz o `recomp-ui` mais novo,** e o patch 9 é do `ca9e3028`: fixar antes de aplicar.
- **Build novo apaga as escolhas do launcher** guardadas em `settings.toml`, porque os controles são copiados por cima.
- **Windows:** cuidados em `build-recipe-windows.md`.

## Regras do usuário (valem em todo projeto)
- Responder em português.
- **Nomes sem marca registrada** em arquivos e pastas novos (`ps1-title-c/`, `title-c`, `bugfix-<causa>.md`).
- Nada do disco nem da BIOS vai para repositório, docs ou serviço externo. Capturas de tela do jogo ficam em `docs/evidencias/`, no `.gitignore`.
- Não commitar nem dar push sem pedido explícito. Não usar `/ship` nem `/steward`.
- Instalar coisas no disco externo; nada de sudo nem `apt upgrade`.
- Não interromper a tarefa principal por pedidos laterais: anotar e seguir.
- **Processos longos em segundo plano: status a cada 3 minutos** com o Monitor (`sleep 180`; emitir também erro e saída inesperada). Os monitores expiram em 30 min: religar enquanto o processo durar.
- **Registrar tudo nos `.md` durante o trabalho.** O usuário pergunta "registrou no .md?" com frequência.
- **Medidor de fps** no canto superior esquerdo, fonte pequena, com o frametime ao lado.
- Volume inicial do jogo: 10% (`settings.toml [audio] volume = 10`).
