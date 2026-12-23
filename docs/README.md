# docs/: índice

Organizado em 22/12/2026. Há duas partes: o que serve para fazer um recomp (versionado) e as notas pessoais do usuário (locais, fora do git).

## 1. Processo de recomp (versionado)

### Guia, na ordem de uso
| Arquivo | Para quê |
|---|---|
| `01-estrategia-e-ferramentas.md` | por que psxrecomp, regras do framework, versão fixada |
| `02-fluxo-de-construcao.md` | do disco ao jogo nativo: leitura do disco, patches, `quick`, cache AOT, validação |
| `03-desempenho.md` | ganhos medidos, agrupamento das compilações, PGO/LTO, regras de medição |
| `04-depuracao-e-crashes.md` | método, comandos TCP, bugs de núcleo resolvidos |
| `05-armadilhas.md` | máquina, Wayland, NTFS, framework, regras do usuário |
| `06-casos-titulos-a-e-b.md`, `06-casos-titulo-c.md`, `06-casos-titulo-d.md`, `06-casos-titulos-e-e-f.md` | números e lições de cada projeto (para estimar prazo) |
| `07-controles.md` | mapa de teclas padrão do usuário, controle, volume e botões por script (**aplicar em todo recomp novo**) |
| `08-lacunas.md` | o que ainda não se sabe |
| `09-widescreen-e-menu.md` | widescreen real por mod do título e launcher antes do jogo |
| `build-recipe-windows.md` | receita completa no Windows |
| `bugfix-lista-gpu-atrasada.md` | bug de núcleo corrigido no título C |
| `ambiente/` | como montar o ambiente: esta máquina, Linux novo, Linux + Windows, Windows |

### `referencia/`: pesquisa que vale para todo recomp
| Arquivo | Conteúdo |
|---|---|
| `ps1-licoes-recompilacao-estatica.md` | lições e checklist do título A; ler antes de um recomp novo e acrescentar o que aprender |
| `ps1-estrategia.md` | pesquisa de 17/12/2026: frameworks, licenças, fases do recomp |
| `ps1-enhanced.md` | melhorias depois do jogo estável: widescreen, netplay, resolução, texturas HD, mods |
| `ps1-enhanced-performace.md` | soluções para pouco fps e travadas (stutter): como diagnosticar e o que aplicar |

## 2. Notas pessoais do usuário: `notas/` (local, fora do git)

O repositório é público. Por isso o `.gitignore` exclui `docs/notas/`, que tem caminhos locais, o perfil público de jogos, a lista de discos pessoais e conversas exportadas. A cópia de segurança é um artifact privado do claude.ai, sincronizado pelo Claude no push e no pull com `scripts/notas_sync.py` (instrução em `../CLAUDE.md`, seção "Notas pessoais").

| Arquivo | Conteúdo |
|---|---|
| `notas/ps1-discos.md` | discos do usuário (OCR das fotos), candidatos a recomp e estrutura do código de cada jogo |
| `notas/ps1-jogos-retro.md` | jogos do perfil de conquistas do usuário |
| `notas/ps1-controles-teclado.md` | pedido original do mapa de teclas (o conteúdo atual está em `07-controles.md`) |
| `notas/prompts/` | prompts usados nos títulos A e B e no próximo título (a versão atual está em `../PROMPT.md`) |
| `notas/historico/` | históricos de chat exportados (21 e 22/12/2026) |

## Regra para arquivos novos
- Serve para fazer outro recomp (método, medição, bug de núcleo, pesquisa técnica)? Vai para o guia numerado ou para `referencia/`.
- É do usuário (preferência, coleção, conversa, prompt com caminho local)? Vai para `notas/`.
- Nomes de arquivo sem marca registrada (`../CLAUDE.md`).
