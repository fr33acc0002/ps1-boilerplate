# 01. Estratégia e escolha de ferramentas (PS1)

Fontes: `recomp/ps1-boilerplate/docs/referencia/ps1-estrategia.md` (pesquisa de 17/12/2026), `recomp/guia-recomp-com-claude.md` e os dois projetos (`ps1-metal-slug1/`, título A; `ps1-police-chases/`, título B).

## Decisão: psxrecomp
| | psxrecomp (RetroPortingToolKit) | RecompOne | PS1Recomp |
|---|---|---|---|
| Saída | C | C# (.NET 10) | C++ |
| Maturidade | beta, dezenas de ports | WIP, vários ports | pouco testado |
| BIOS | OpenBIOS incluído; retail opcional (oráculo) | não precisa | HLE |
| Licença | **PolyForm Noncommercial** (só uso pessoal/não comercial) | MIT | não identificada |
| IA | nasceu com Claude Code; `CLAUDE.md`/`AGENTS.md` no repo | **rejeita IA** | não verificado |

Os dois títulos usaram o **psxrecomp** no Linux, sem sudo, e ambos ficaram jogáveis com ~99,9% de código nativo.

## Antes de começar um jogo
1. **Procurar port existente:** a seção Games do README do psxrecomp, https://github.com/Comfubar/PS1-Recomp-Ports e a busca do GitHub por `<jogo> recomp`. Se existir, partir dele.
2. **Dump próprio** do disco em CUE/BIN (o `.cue` junto dos `.bin`), fora do repositório. BIOS retail só de dump próprio, como referência local.
3. **Primeiro jogo:** de preferência 2D e com pouca FMV. Jogos 3D com vídeo exercitam MDEC/XA/DMA, onde os bugs tendem a aparecer.

## Regras do framework que moldam todo o trabalho (`psxrecomp/CLAUDE.md`, `AGENTS.md`)
- **Regra -1:** corrigir no núcleo fiel (recompilador/runtime), nunca com remendo por jogo, por sintoma, editando o C gerado ou com hack em `game.toml`. Ajustes por título só na fase de enhancements (`docs/ENHANCEMENTS.md`).
- Sem stubs (`return 0;`, `TODO`): implementar de verdade ou abortar com erro fatal.
- Opções de ambiente (`PSX_*`) servem para diagnóstico, não como correção.
- Se faltar ferramenta de observação, criá-la no runtime como comando TCP (regra 15).
- `AGENTS.md`: serializar builds e execuções, 2 jobs de compilação, **uma instância do jogo por vez**, preservar saves. O Beads e os caminhos `F:/...` citados nele são do autor e não existem aqui.

## Versão do framework
- **Fixar o submódulo antes do `title.py add`**: o `add` clona o HEAD do upstream.
- Versão testada nos dois projetos: **`a4243da5`** (upstream de 19/12/2026) + os patches de `../patches/`.
- Para testar uma versão nova sem risco: `git worktree add /tmp/x <commit>` + `git apply --check <patch>`.

## Recomp em geral (outros consoles), para referência
- Xbox 360 → ReXGlue; PS2 → PS2Recomp; PS4 → abordagem do `ps4_core` (x86 nativo + recriar o sistema). REA (rea.tools) liga Ghidra/IDA a agentes.
- A regra de ouro dos casos estudados: dizer o jogo e a versão, passar repositórios que deram certo e **pedir para planejar antes de codar**.
- Arcade: ver `recomp/arcade-recomp-*.md` e `prompt-arcade.md`.
