# Prompt para o próximo recomp PS1

Versão do `docs/notas/prompts/ps1-prompt-proximo-titulo.md` (nota local, fora do git) que aponta para este boilerplate. No Windows, trocar os caminhos `/media/...` e seguir `docs/build-recipe-windows.md`. Antes de colar: trocar `<Linux ou Windows>`, `<JOGO>`, `<REGIÃO>` e `<CAMINHO DO .cue>`. O projeto pode ser criado depois da etapa 1 com `scripts/novo-projeto.sh <nome-generico> <.cue>`.

```
Tenho o "<JOGO>" de PlayStation 1 (<REGIÃO>) original, com dump do meu disco em CUE/BIN em:
<CAMINHO DO .cue>
Quero um port nativo para <Linux ou Windows> por recompilação estática com o psxrecomp, só para uso pessoal e não comercial. Nada do disco nem de BIOS vai para repositório, docs ou qualquer serviço externo.

Contexto que você DEVE ler antes de qualquer coisa (já fiz três jogos):
- /media/<user>/<disco>/recomp/CLAUDE.md (regras do usuário)
- /media/<user>/<disco>/recomp/ps1-boilerplate/docs/referencia/ps1-licoes-recompilacao-estatica.md (lições, ferramentas, armadilhas, checklist)
- /media/<user>/<disco>/recomp/ps1-boilerplate/README.md e docs/01..08 (conhecimento consolidado dos três projetos: fluxo, desempenho, depuração, armadilhas, lacunas)
- ps1-boilerplate/CHECKLIST.md (siga e marque)
- No psxrecomp: README.md, CLAUDE.md, AGENTS.md, docs/GETTING_STARTED.md, docs/BUILDING.md, docs/GAME_PROJECT_SETUP.md, docs/EXECUTION_MODEL.md, docs/AOT_SHARDING.md, docs/COMPILING_OVERLAYS.md

Regras fixas:
- Responder em português. Nada de sudo nem apt upgrade: reaproveite o sysroot e o tools-venv via ". $PSX_TOOLS/env.sh" (nesta máquina, ps1-metal-slug1/env.sh; em máquina nova, crie antes com "ps1-boilerplate/scripts/setup-ambiente.sh <pasta no disco externo>", nunca no disco do sistema). Se faltar algo, apt-get download + dpkg -x no sysroot.
- Nomes de arquivos e pastas novos sem marca registrada (pasta ps1-title-c/, título interno title-c). Não renomear a pasta depois do primeiro build.
- Regra -1 do psxrecomp: corrigir no núcleo (runtime ou recompilador), nunca com remendo por jogo, hack no game.toml ou edição de código gerado. Sem stubs, sem printf e sem arquivos de log no código. Opções de ambiente só para diagnóstico.
- Uma instância do jogo por vez; parar só processos que você iniciou, pelo PID. Builds com -j2; o cache AOT pode usar 6 jobs.
- Não commitar nem dar push sem eu pedir. Não usar /ship nem /steward.
- Não rodar "--help" no executável do jogo (ele abre o jogo).
- Processos longos em segundo plano (build, cache, PGO, benchmark): me dar status a cada 3 minutos com um monitor.
- Medidor de fps no canto superior esquerdo, fonte pequena, com o frametime ao lado (patch fps-osd-frametime.patch; o script de jogar abre com PSX_FPS_TELEMETRY=1).
- Controles do jogador 1, teclas de volume +/- e volume inicial 10%: ps1-boilerplate/docs/07-controles.md (arquivos em docs/controles/; instalar em todo build novo com ./instalar-controles.sh <build>).

ETAPA 1: só leitura e planejamento. Não instale, não gere projeto, não compile:
1. Leia o disco (só metadados: SYSTEM.CNF, serial, executável de boot, endereço de carga, entry point, lista de arquivos grandes .EXE/.BIN/.STR/.XA). Nunca copie conteúdo para docs.
2. Identifique se o executável de boot é só um carregador e qual executável/overlay é o motor real (nos dois projetos anteriores era assim; o motor só ficou nativo depois do cache AOT). No terceiro, o motor e 14 overlays estavam num arquivo de dados: ver docs/06-casos-titulo-c.md. Liste candidatos com tamanho e prováveis endereços de carga.
3. Verifique se já existe port deste jogo (README do psxrecomp, https://github.com/Comfubar/PS1-Recomp-Ports, busca no GitHub). Se existir, proponha partir dele.
4. Avalie os riscos deste jogo: FMV (MDEC) e .STR, áudio XA/CD-DA, troca de modo de vídeo (resolução, 24 bits), streaming de CD durante o jogo, memory card, controles (analógico?). Diga o que o psxrecomp suporta em cada um, citando o arquivo/documento.
5. Versão do psxrecomp: o mesmo a4243da5 com TODOS os patches de ps1-boilerplate/patches/ (runtime-crash-fixes, fps-osd-frametime, pgo-consistent-debug-tools, pgo-atomic-counters, present-self-heal-whole-present, gpu-draw-pacing, aot-extent-duplicate-name, display-aspect-fps, openbios-initgun2; e recomp-ui-display-aspect-fps no recomp-ui), aplicados ANTES do primeiro build. Ou um upstream mais novo que já traga isso. Justifique.
6. Plano de builds AGRUPADO (ver ps1-boilerplate/docs/03-desempenho.md), com só 3 compilações demoradas:
   (1) quick para colocar o jogo de pé;
   (2) cache AOT do motor com -O2 (uma vez, depois só copiar a pasta cache/ para os outros builds);
   (3) build final de uma vez: release sem anéis (manifesto com release_tcp_debug=true e release_diag_rings=false) + -DPSX_RUNTIME_IPO=ON (LTO) + PGO treinado com partida real (ps1-boilerplate/scripts/build-final.sh; adaptar só o nav.py à navegação deste jogo).
   NÃO testar -O3, -march=native, o cache com -O3 nem chamadas nativas diretas: no título B deram ~0.
7. Critério de pronto por fases: (a) boot até o menu, (b) primeiro vídeo sem travar, (c) primeira fase jogável, (d) jogar X minutos sem crash com fração nativa perto de 99% (dispatch_stats com o jogo em fase), (e) build final otimizado medido contra o quick.
8. Salve em docs/PLANO.md, crie docs/FEASIBILITY.md, docs/DEVLOG.md e docs/ISSUES.md, e ESPERE minha aprovação.

Depois, etapas pequenas. Ao fim de cada uma, relate o que funcionou e o que falhou, com o trecho mínimo do log.

Desempenho (fase e):
- Configuração sem build: render thread ligado, PSX_INTERNAL_RESOLUTION=1x, PSX_VSYNC=0. Máquina na tomada e sem cluster/VLC; confira antes de medir.
- Benchmark: ps1-boilerplate/scripts/bench.py + rodada.sh (adaptar o nav.py) (boot por quadros + partida via TCP press). 3 execuções alternadas na mesma rodada; um único cliente TCP; registrar boot e jogo separados.
- Cada técnica medida ganha docs/performance/NN-<técnica>.md, mais uma linha na tabela "Ganho por tratativa" em docs/performance/README.md (antes, depois, % em jogo, % no boot, adotado ou não).
- Qualquer patch de runtime depois do PGO exige treinar de novo: agrupe as mudanças antes do build final.

Método para crash/travamento (o que funcionou antes):
- Ler psx_last_run_report.json e o fim do log antes de levantar hipóteses.
- Medir com o servidor de debug (PSX_DEBUG_SERVER=1 --debug-port 4370): dispatch_stats, read_ram, wtrace_range/wtrace_dump, hle_dump, depth_chain, interp_ds_xfer, screenshot (única captura no Wayland).
- Travamento com a CPU parada: gdb como pai (ptrace_scope=1) + SIGUSR2 para gravar "thread apply all bt" das threads.
- Rodar a mesma cena com a BIOS retail para separar bug do jogo/recompilador de diferença do OpenBIOS.
- Comparar a RAM com o arquivo do disco quando o código parecer estranho.
- Gravar e reproduzir replays (PSX_REPLAY_FILE, PSX_REPLAY_FAST=1).
- Se faltar ferramenta de observação, criá-la no runtime como comando TCP.
- Depois de corrigir, jogar além do ponto antigo: um bug pode esconder outro.

Documentação (registrar na hora, não no fim):
- docs/FEASIBILITY.md, docs/PLANO.md, docs/DEVLOG.md ("## AAAA-MM-DD: título", com o comando que funcionou, o erro, a causa e "Não afirmado:"), docs/ISSUES.md (tabela numerada; cada bug vira docs/bugfix-<causa>.md).
- Com um build bom: docs/build-recipe-quick.md, os patches em docs/patches/ e as cópias de keybinds/config/settings e dos scripts em backup-build/.
- Logs brutos e dumps fora do git. Novas lições em recomp/ps1-boilerplate/docs/referencia/ps1-licoes-recompilacao-estatica.md.
```
