# CLAUDE.md (ps1-boilerplate)

Este arquivo orienta o Claude Code quando trabalha **dentro de `ps1-boilerplate/`**. Complementa `../CLAUDE.md` (regras do usuário). Responder em português.

## O que é esta pasta
Base de conhecimento e modelo para recompilação estática de jogos de PS1 com o psxrecomp. Consolida o título A (`../ps1-metal-slug1/`), o título B (`../ps1-police-chases/`), os títulos C, D, E e F (`../ps1-title-<letra>/`, Windows) e as notas da raiz (`docs/referencia/ps1-estrategia.md`, `../guia-recomp-com-claude.md`, `docs/referencia/ps1-licoes-recompilacao-estatica.md`, `docs/07-controles.md`, prompts). **Não é um projeto de jogo:** não há disco, build nem submódulo aqui.

- `README.md`: índice e resumo. `PROMPT.md`: prompt para um jogo novo. `CHECKLIST.md`: passo a passo.
- `docs/01..09`: estratégia, fluxo, desempenho, depuração, armadilhas, casos, controles, lacunas, e widescreen com menu. `docs/ambiente/`: preparar o ambiente (Linux original, Linux novo com `scripts/setup-ambiente.sh`, Linux + Windows, Windows em uso). **Nunca instalar no disco do sistema.**
- `patches/`: 9 patches para o psxrecomp `a4243da5` e 1 para o `recomp-ui` (ordem e descrição em `patches/README.md`).
- `scripts/`: scripts genéricos (`scripts/windows/`: modelos em PowerShell). Lidos por `config.sh`; `nav.py` é o único arquivo específico de jogo.
- `template/`: esqueleto copiado para um projeto novo pelo `scripts/novo-projeto.sh`.

## Controles, volume e medidor de fps (pedidos fixos do usuário; valem para todo jogo)
- **Controles do jogador 1** (`docs/07-controles.md`): direcional = setas; triângulo = W; quadrado = A; círculo = D; X = S; L1 = Q; R1 = E; L2 = Z; R2 = C; Start = Enter. Select, L3 e R3 ficam no padrão do framework (Right Shift, T, Y). Arquivo `keybinds.ini`: mudar **só** o `[player1]`.
- **Volume:** teclas `+` (Shift+=, `=`, `+` do teclado numérico) e `-` (`-`, `-` do teclado numérico) em `config.ini` `[KeyMap] VolumeUp/VolumeDown`, em passos de 5. **Volume inicial 10%** em `settings.toml` `[audio] volume = 10` (o mesmo arquivo liga `[video] render_thread = true`).
- **Medidor de fps:** **canto superior esquerdo, fonte pequena, com o frametime ao lado** (`patches/fps-osd-frametime.patch`; formato `Game NN FPS xx.x ms (max yy)  N.NNx`). Liga com a tecla **F** ou `PSX_FPS_TELEMETRY=1`; o `jogar.sh` do template já liga. No launcher: Settings > Display > Frame counter (`show_fps`, ligado no `settings.toml` do template).
- **Arquivos prontos:** `template/docs/controles/` (`keybinds.ini`, `config.ini`, `settings.toml` e `input.ini`, o do controle). Eles ficam na pasta do executável (`build/<modo>/`) e **somem numa recompilação limpa**: reinstalar com `scripts/instalar-controles.sh <build>` em todo build novo (o `build-final.sh` já copia). Fechar e reabrir o jogo para valer.
- Confirmar antes de entregar: o medidor aparece ao abrir pelo `jogar.sh`; as teclas e o volume funcionam com o teclado real (nos títulos A e B o volume não foi testado à mão); a tecla de confirmação do menu varia por jogo (no A, círculo; no B, X): anotar no `docs/07-controles.md` do projeto.

## Como usar num jogo novo
1. Ler `README.md`, `docs/02-fluxo-de-construcao.md`, `docs/03-desempenho.md` e `docs/08-lacunas.md`.
2. Seguir `PROMPT.md` / `CHECKLIST.md`. A etapa 1 é só leitura e planejamento; esperar a aprovação do usuário.
3. Criar o projeto com `scripts/novo-projeto.sh <nome-generico> <.cue>` **fora** desta pasta (gera `../ps1-<nome>/`). Trabalhar lá; o `CLAUDE.md` do projeto vem do `template/`.

## Regras para mexer aqui
- **Nada do disco nem da BIOS** (bytes, capturas, registros `engine_record.json`/`generic.json`, saves, replays, caches `.so`). Só metadados e texto nosso.
- **Nomes sem marca registrada** em arquivos e pastas novos. Os casos se chamam "título A", "título B" e "título C"; os caminhos `../ps1-metal-slug1/` e `../ps1-police-chases/` só aparecem como referência, porque já existem.
- **Genérico por padrão:** o que é de um jogo só vai em `nav.py` (como exemplo marcado `ADAPTAR`) ou em `docs/06-casos-*.md`.
- **Toda afirmação de desempenho precisa de número medido** (mesma rodada, 3 execuções alternadas) e da origem (projeto/arquivo). Sem estimativa no lugar de medida.
- **Patches:** ao trocar ou acrescentar, verificar a aplicação em sequência num commit limpo (`git worktree add` + `git apply`) e atualizar a ordem, os SHA-256 e a tabela em `patches/README.md`, `novo-projeto.sh` e `docs/02-fluxo-de-construcao.md` §3.
- **Scripts:** manter `config.sh` como fonte das variáveis (`TITLE_DIR`, `EXE`, `CUE`, `BIOS_RETAIL`, `SCRATCH`, `PSX_PORT`). Checar a sintaxe (`python3 -m py_compile`, `bash -n`) e apagar `__pycache__`. Quando um script for testado de ponta a ponta num jogo, registrar em `docs/08-lacunas.md` (item 1).
- **Ao fim de cada projeto novo:** levar as lições gerais para `docs/`, o caso para `06-casos-*.md`, riscar/acrescentar itens em `08-lacunas.md` e espelhar o essencial em `docs/referencia/ps1-licoes-recompilacao-estatica.md`.
- Não commitar nem dar push sem pedido. Esta pasta é um repositório git **público** (`github.com/fr33acc0002/ps1-boilerplate`): nada pessoal entra nele (ver a seção abaixo). Não usar `/ship` nem `/steward`.
- **Processos longos em segundo plano (builds, cache AOT, PGO, benchmark, testes de scripts): status ao usuário a cada 3 minutos**, com o Monitor (`sleep 180`, cobrindo erros também; religar ao expirar em 30 min), e o resultado registrado nos `.md` ao terminar.

## Notas pessoais (`docs/notas/`): sincronizar com um artifact privado
`docs/notas/` fica fora do git (`.gitignore`), porque o repositório é público. A cópia de segurança é o artifact privado **"Notas pessoais de recomp"**, slug `4f40e80d-d1a1-43e2-baaa-d227d66f67aa`. Ele guarda `notas.md`, um pacote com todas as notas (cada uma começa com `---`, `# arquivo: <caminho>`, `---`), e um `index.html` para leitura. O pacote é gerado e separado por `scripts/notas_sync.py`.

- **No push (só quando o usuário pedir o push):** antes do `git push`:
  1. `python3 -I scripts/notas_sync.py check` (a ida e volta tem de dar idêntica);
  2. `python3 -I scripts/notas_sync.py pack` (gera `docs/notas/.artifact/notas.md` e `index.html`);
  3. `get_artifact` do slug para obter a versão atual, depois `list_files` e comparar o sha256 do `notas.md` remoto com o do último pack. Se for diferente do que este computador enviou por último, alguém mudou as notas em outro lugar: fazer o pull antes e não sobrescrever;
  4. `publish_files` com o slug, `base_version` = versão lida, arquivos `index.html` e `notas.md` de `docs/notas/.artifact/`. Em conflito de versão, parar e perguntar.
  5. Conferir pelo `list_files` que o sha256 remoto do `notas.md` é igual ao local.
- **No pull:** depois do `git pull`, baixar o pacote (`read_file` com `paths: ["notas.md"]`, que salva o arquivo localmente), separar numa pasta temporária (`notas_sync.py unpack <arquivo> --dest <tmp>`) e comparar com `docs/notas/` (`diff -r --exclude=.artifact`):
  - arquivo só no artifact → copiar para `docs/notas/`;
  - arquivo diferente nos dois → mostrar a diferença ao usuário e perguntar qual vale;
  - arquivo só no local → manter (vai no próximo push). **Nunca apagar uma nota local sem confirmação.**
- Nunca compartilhar o artifact nem torná-lo público, e nunca colocar nada de `docs/notas/` em arquivo versionado.
- A sincronização só acontece quando o Claude faz o push ou o pull. Um `git push` manual no terminal não atualiza o artifact.
