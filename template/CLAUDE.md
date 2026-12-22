# CLAUDE.md (projeto PS1: TITULO-X)

> **Nota do usuário (acompanhamento):** ao rodar build ou qualquer processo demorado em segundo plano (compilação, cache AOT, PGO, benchmark, treino), **atualizar o usuário a cada 3 minutos** com o status: etapa atual, progresso e parciais (outro intervalo só se o usuário pedir). Usar o Monitor com um laço `sleep 180` que leia o log e emita uma linha por intervalo, cobrindo também falhas (erro, saída inesperada). O Monitor expira em 30 min: religar enquanto o processo durar. Ao terminar, registrar o resultado nos `.md`.

> **Nota do usuário (medidor de fps):** o jogo mostra o medidor de fps no **canto superior esquerdo, em fonte pequena**, com o **frametime ao lado** (`docs/patches/fps-osd-frametime.patch`; tecla F ou `PSX_FPS_TELEMETRY=1`; o `jogar.sh` já liga).

> **Nota do usuário (controles e volume):** mapa padrão do jogador 1 (setas; triângulo W, quadrado A, círculo D, X S; L1 Q, R1 E, L2 Z, R2 C; Start Enter), volume com `+`/`-` e **volume inicial 10%**. Arquivos em `docs/controles/`; reinstalar em todo build novo com `./instalar-controles.sh <build>` (somem numa recompilação limpa). Detalhes: `../ps1-boilerplate-v2/docs/07-controles.md`.

Complementa `../CLAUDE.md` (regras do usuário). Responder em português. Conhecimento consolidado: `../ps1-boilerplate-v2/docs/` (ler `README.md` de lá primeiro).

## Layout
- `title-x/`: repositório git do título (submódulo `psxrecomp` fixado em `a4243da5` + os 6 patches de `docs/patches/`, aplicados e não commitados no submódulo), `game.toml`, `title.toml`, `title-rel-norings.toml`, `aot/overlays.json`, `disc/` e `saves/` (gitignored).
- `docs` → `title-x/docs` (`PLANO.md`, `FEASIBILITY.md`, `DEVLOG.md`, `ISSUES.md`, `bugfix-*.md`, `build-recipe-quick.md`, `performance/`, `patches/`, `controles/`, `evidencias/` não versionada).
- `config.sh`: variáveis do projeto (EXE, CUE, BIOS) + `env.sh` compartilhado. Rodar `. ./config.sh` antes de tudo.
- Scripts: `instalar-controles.sh`, `bench.py`, `rodada.sh`, `pgo_train_real.py`, `build-final.sh`, `nav.py` (**adaptar ao jogo**), `dbg.py`, `isols.py`, `repro_hidden.py`, `stall_capture.py` + `stall.gdb`.
- `jogar.sh`: abre o melhor build com o medidor e `PSX_VSYNC=0`.
- `STATUS.md`: onde parou.

## Regras fixas
- Regra -1: corrigir no núcleo, nunca remendo por jogo, hack no `game.toml` ou edição de código gerado. Sem stubs nem printf; opções de ambiente só para diagnóstico.
- Uma instância do jogo por vez; parar só processos que você iniciou, pelo PID. Builds com `-j2`; o cache AOT pode usar 6 jobs.
- Nada do disco nem da BIOS em repositório, docs ou serviço externo. Nomes sem marca registrada.
- Não commitar nem dar push sem pedido. Não usar `/ship` nem `/steward`. Não rodar `--help` no executável.
- Registrar na hora: `DEVLOG.md`, `ISSUES.md`, `bugfix-<causa>.md`, `performance/NN-*.md`.
