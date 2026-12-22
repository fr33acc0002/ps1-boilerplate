# ps1-boilerplate: conhecimento e modelo para recompilação estática de PS1 (psxrecomp)

Consolida, em 22/12/2026, o que foi aprendido em:
- **título A** (`../ps1-metal-slug1/`, 2D): dois crashes de núcleo corrigidos, motor de 25% para 99,9% nativo;
- **título B** (`../ps1-police-chases/`, 3D com FMV): jogável em ~2 h, de 25–29 para **~57 q/s** em jogo;
- **pesquisa e notas** de `../` (`ps1-estrategia.md`, `guia-recomp-com-claude.md`, `ps1-licoes-recompilacao-estatica.md`, `ps1-controles-teclado.md` e os prompts).

Nada aqui contém conteúdo do disco ou da BIOS. Uso pessoal e não comercial (licença PolyForm Noncommercial do psxrecomp).

## Por onde começar
0. **`CLAUDE.md`**: regras para trabalhar nesta pasta e como usá-la.
1. **`PROMPT.md`**: colar no Claude Code para um jogo novo (trocar `<JOGO>`, `<REGIÃO>`, `<CAMINHO>`).
2. **`CHECKLIST.md`**: o passo a passo marcável.
3. **`scripts/novo-projeto.sh <nome-generico> <.cue>`**: cria `../ps1-<nome>/` com o template, os scripts, o psxrecomp fixado e os 5 patches.

## Estrutura
| Pasta / arquivo | Conteúdo |
|---|---|
| `docs/01-estrategia-e-ferramentas.md` | por que psxrecomp; regras do framework; versão fixada; outros consoles |
| `docs/02-fluxo-de-construcao.md` | ambiente sem sudo, leitura do disco, carregador × motor, patches, `quick`, registro e cache AOT, validação, tipos de build |
| `docs/03-desempenho.md` | tabela de ganhos medidos, **agrupamento em 3 compilações**, armadilhas do PGO, regras de medição, perfil sem sudo |
| `docs/04-depuracao-e-crashes.md` | método, comandos TCP, os 4 bugs de núcleo resolvidos e como |
| `docs/05-armadilhas.md` | máquina, Wayland/XWayland, NTFS, framework e regras do usuário |
| `docs/06-casos-titulos-a-e-b.md` | números e linha do tempo dos dois projetos |
| `docs/07-controles.md` | mapa de teclas padrão, volume e máscaras de botões por script |
| `docs/08-lacunas.md` | o que ainda não se sabe (ler antes de prometer prazo) |
| `patches/` | os 5 patches de núcleo para `a4243da5` (verificados em sequência) + `README.md` |
| `scripts/` | `config.sh`, `psxtcp.py`, `nav.py` (**único a adaptar por jogo**), `bench.py`, `rodada.sh`, `pgo_train_real.py`, `build-final.sh`, `instalar-controles.sh`, `dbg.py`, `isols.py`, `repro_hidden.py`, `stall_capture.py` + `stall.gdb`, `novo-projeto.sh` |
| `docs/ambiente/` | Estratégias de ambiente: `1-maquina-atual.md`, `2-nova-maquina-linux.md` (com `scripts/setup-ambiente.sh`, sem sudo, fora do disco do sistema), `3-nova-maquina-linux-e-windows.md` |
| `template/` | `CLAUDE.md` do projeto (com as notas fixas do usuário), `STATUS.md`, `env.sh`, `jogar.sh`, manifestos release, `.gitignore`, `docs/` (PLANO, FEASIBILITY, DEVLOG, ISSUES, bugfix-MODELO, build-recipe, performance, controles) |

## Em uma frase por área
- **Fluxo:** ler o disco → fixar o psxrecomp e aplicar os patches → `quick` → cache AOT só do motor → validar 99,9% nativo.
- **Desempenho:** máquina limpa e render thread de graça; depois **um** build final release + LTO + PGO de partida real (+~55% sobre o `quick` no título B). Não perder tempo com `-O3`/`-march`.
- **Bugs:** medir com ferramenta (TCP, wtrace, gdb como pai), usar a BIOS retail como oráculo, corrigir no núcleo, jogar além do ponto antigo e documentar na hora.

## Manutenção
Ao terminar um projeto novo: mover as lições gerais para `docs/`, atualizar `08-lacunas.md`, trocar os patches se o upstream mudar e registrar o caso em `06-casos-*.md`.
