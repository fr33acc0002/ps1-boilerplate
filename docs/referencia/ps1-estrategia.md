# Estratégia de recomp para PS1 (PlayStation 1)

Pesquisa feita em 2026-12-17. Estrelas, datas e licenças vêm do GitHub nessa data e mudam rápido.

**Resumo:** diferente do PS2, o PS1 já tem um ecossistema ativo de recompiladores estáticos com várias dezenas de ports reais. A melhor estratégia é **(1) verificar se o seu jogo já tem port**, e só depois **(2) criar um projeto novo em cima do psxrecomp**, que é o mais maduro e o único que já nasceu com Claude Code.

---

## 1. Ferramentas e repositórios encontrados

### 1.1 psxrecomp (RetroPortingToolKit) — recomendado

- **Repositório:** https://github.com/RetroPortingToolKit/psxrecomp (463 estrelas, último push em 2026-12-17). Mantido por mstan e pela equipe do [RetroPortingToolkit](https://retroportingtoolkit.com/). Há forks de vários autores.
- **O que é:** framework em beta que traduz código MIPS R3000A para **C** e compila como aplicação nativa em volta de um runtime de hardware PS1 compartilhado. Overlays carregados do disco são capturados, compilados e guardados em cache. Código não resolvido cai num interpretador de segurança.
- **BIOS:** usa o OpenBIOS (código aberto, já incluído). Uma BIOS retail compatível é opcional. Nada do disco nem da BIOS comercial vem no projeto: cada jogo verifica o disco do próprio jogador.
- **Ports prontos que usam o framework** (lista do README, verificada pelo próprio projeto em 2026-10-21): Mega Man X4, X5 e X6, Tomba! 1 e 2, Ape Escape, Tsumu Light, Jersey Devil, Um Jammer Lammy, Battle Arena Toshinden, Dragon Ball GT: Final Bout, Wipeout 3 Special Edition, entre outros. A maioria é "preview". O X4 tem co-op local e online em alpha.
- **Documentação:** [GETTING_STARTED.md](https://github.com/RetroPortingToolKit/psxrecomp/blob/HEAD/docs/GETTING_STARTED.md), BUILDING.md, EXECUTION_MODEL.md, AOT_SHARDING.md (overlays) e `psxmod.md` (mods).
- **Fluxo para um projeto novo** (do GETTING_STARTED):
  1. Criar uma pasta de trabalho e instalar Git e Python 3.
  2. Baixar o toolchain (CMake, Ninja, Clang) do [RetroPorting-Toolchains](https://github.com/RetroPortingToolKit/RetroPorting-Toolchains/releases/latest).
  3. `git clone --recurse-submodules https://github.com/RetroPortingToolKit/psxrecomp.git`
  4. Rodar o `setup_project.ps1` apontando para o `.cue` do seu disco. Ele identifica o disco, cria o projeto, gera o código do jogo e do OpenBIOS e compila.
  5. Meta inicial: boot → menu do título → primeira cena jogável. Compare com um emulador confiável.
  6. Só depois de uma base estável, adicione widescreen, multiplayer, tradução ou mods.
- **Detalhes importantes:**
  - O guia oficial é para **Windows x64**. Para outras plataformas ele manda ver o `BUILDING.md`, que **não li**, então não sei dizer quão bem o fluxo funciona no Linux.
  - O disco precisa estar em **CUE/BIN**, com o `.cue` junto de todos os `.bin` referenciados, fora do repositório.
  - O repositório tem um `CLAUDE.md` e um `AGENTS.md` com regras de trabalho. O `CLAUDE.md` exige corrigir o núcleo fiel (hardware-accurate) em vez de aplicar remendos por jogo na fase de fundação. O Claude Code lê isso ao abrir o repositório, então vale ler antes.
  - O README cita um artigo do autor, ["I Built a PS1 Static Recompiler With No Prior Experience (and Claude Code)"](https://1379.tech/i-built-a-ps1-static-recompiler-with-no-prior-experience-and-claude-code/), que mostra o framework nascendo com ajuda de IA. Não li o artigo, só vi o título.
  - **Licença:** PolyForm Noncommercial 1.0.0, com permissões extras (doações e publicidade são permitidas desde que o software e os jogos fiquem gratuitos). Uso pessoal e não comercial é o caso seguro.

### 1.2 RecompOne (BlackLabelHQ) — alternativa em C#

- **Repositório:** https://github.com/BlackLabelHQ/RecompOne (647 estrelas, MIT, último push em 2026-12-07). Existe também a [wiki "How to recompile a game?"](https://github.com/BlackLabelHQ/RecompOne/wiki/How-to-recompile-a-game%3F).
- **O que é:** recompila executáveis PS1 para **C#** e fornece uma camada de runtime (BIOS, MMIO, GPU, CD-ROM). Não precisa de BIOS nem de arquivos proprietários. Exige o .NET SDK 10.
- **Ports feitos com ele:** MediEvil (reportado por veículos de imprensa), Know Your Role, Spider-Man (Neversoft, sem atualizações), Vigilante 8 (suporte encerrado), Wild 9 e catálogos como [PS1-Recomp-Ports](https://github.com/Comfubar/PS1-Recomp-Ports).
- **Atenção à política de IA:** o README diz que o projeto é feito por humanos, **rejeita PRs com IA** e que **não dá suporte nem divulga ports feitos com vibe-coding**. A matéria da Time Extension sobre o lançamento ("This Project Is Not Vibe-Coded") trata do mesmo tema. Você pode usar o código (MIT), mas não conte com ajuda da comunidade deles para um port feito por agente.

### 1.3 PS1Recomp (PS1Recomp/ps1-recomp) — C++ com interface gráfica

- **Repositório:** https://github.com/PS1Recomp/ps1-recomp (33 estrelas, último push em 2026-12-01, licença sem identificação clara no GitHub).
- **O que é:** pipeline ISO/BIN → `ps1Analyzer` (TOML com limites de função e assinaturas do PsyQ SDK) → `ps1Recomp` (MIPS → C++, cerca de 150 mil linhas por jogo) → `ps1Runtime` (SDL2 + OpenGL, rasterizador por software). Tem um estúdio gráfico (ImGui) e testes com GoogleTest.
- **Quando considerar:** se você quiser o fluxo em C++ parecido com o do PS2Recomp. É bem menos testado em jogos reais que as duas opções acima.

### 1.4 Outros

- **[plaught-armor/ps-recomp](https://github.com/plaught-armor/ps-recomp):** framework para PS1 e PS2 escrito em Odin, que também gera código x86-64/arm64. Não aprofundei.
- **[PSXRecompStudio](https://mao2009.github.io/PSXRecompStudio/):** kit de pesquisa para análise e validação, não é um port completo.
- **Decompilações com match de bytes** (não são recompiladores, mas servem de referência se o seu jogo estiver na lista): Ridge Racer (`kazuyette/rr-decomp`, que também traz uma recompilação estática), Vandal Hearts (`HalmyLyseas/VandalHearts-PcPort`, GPL-2.0), Legend of Mana, Brave Fencer Musashi, Serial Experiments Lain, Need for Speed High Stakes, e `gage-marshall/psx-bios-decomp` (BIOS do PS1).
- **[PCSX-Redux](https://github.com/grumpycoders/pcsx-redux):** emulador com ferramentas de depuração, útil para comparar o comportamento do port com o original.

### Comparativo

| | psxrecomp | RecompOne | PS1Recomp |
|---|---|---|---|
| Saída | C | C# (.NET 10) | C++ |
| Maturidade | Beta, muitos ports | WIP, vários ports | Pouco testado |
| BIOS | OpenBIOS incluído | Não precisa | HLE da BIOS |
| Licença | PolyForm Noncommercial | MIT | Não identificada |
| Política de IA | `CLAUDE.md` no repo, nasceu com Claude Code | Rejeita IA | Não verifiquei |
| Fluxo documentado | Windows x64 (Linux no BUILDING.md) | Wiki | README |

---

## 2. Estratégia recomendada

### Fase 0: decidir o jogo e checar se já existe port
1. Escolha **um** jogo com disco em **CUE/BIN** que você possui. Para o primeiro, prefira um jogo 2D ou simples e sem FMV pesado.
2. **Procure antes de começar:** a lista de games do README do psxrecomp, o catálogo [PS1-Recomp-Ports](https://github.com/Comfubar/PS1-Recomp-Ports) e a busca do GitHub por `<nome do jogo> recomp`. Se já existe port, **contribuir ou ajustar o existente** é melhor que começar do zero (o próprio guia do psxrecomp recomenda isso).

### Fase 1: ambiente
1. **Verificado nesta máquina:** Linux, `g++` presente, `cmake`, `clang` e Ghidra **não** encontrados.
2. O guia oficial é para Windows. Se você for no Linux, **peça ao Claude para ler `docs/BUILDING.md` antes** e dizer o que muda. Se tiver uma máquina Windows, o caminho do GETTING_STARTED é o mais testado.
3. Instale Git, Python 3, CMake, Ninja e Clang (ou use o toolchain do RetroPorting-Toolchains no Windows).

### Fase 2: base fiel
1. Clone o psxrecomp com submódulos e rode a geração do projeto a partir do seu `.cue`.
2. Objetivo único: **boot → menu → primeira cena**. Compare com um emulador confiável e anote a menor sequência que reproduz cada falha.
3. Corrija a **análise/configuração** (`game.toml`) ou o **runtime**, e não edite à mão as funções geradas para forçar resultado (regra do próprio guia).

### Fase 3: cobertura de overlays
- Muitos jogos carregam código do disco em tempo de execução. Chegar ao título **não prova** que o resto do jogo funciona. Leia `EXECUTION_MODEL.md` e `AOT_SHARDING.md` quando uma cena nova falhar por falta de cobertura.

### Fase 4: melhorias (só depois da base estável)
- Widescreen, resolução maior, tradução, multiplayer e mods, cada um com seu teste. Uma revisão de disco por vez.

### Riscos e lacunas
- **Beta:** "beta" descreve o framework; ports individuais ainda podem ser previews. Espere falhas de áudio, FMV e timing.
- **Licença:** psxrecomp é não comercial. RecompOne é MIT, mas hostil a ports feitos com IA.
- **Distribuição:** não distribua nada do disco nem da BIOS retail. O jogo só roda com o disco do próprio jogador.
- **Não verificado por mim:** se o psxrecomp compila e roda no Linux ponta a ponta, quanto tempo leva um primeiro boot de um jogo novo e quais jogos estão mais próximos de funcionar sem trabalho manual.

---

## 3. Prompt pronto para colar no Claude Code

Troque os itens entre `[colchetes]`. Abra o Claude Code numa pasta de trabalho vazia.

```
Tenho uma cópia original do jogo [NOME DO JOGO] de PlayStation 1 ([REGIÃO/CÓDIGO, ex: SLUS-00000]) e fiz o dump do meu próprio disco em CUE/BIN, que está em [CAMINHO DO .CUE]. Quero fazer um port nativo para o meu PC ([Linux ou Windows]) por static recompilation, só para uso pessoal e não comercial. Nada do disco nem de BIOS retail vai para repositório.

Ferramentas e referências:
- Framework principal: psxrecomp. https://github.com/RetroPortingToolKit/psxrecomp (leia README.md, CLAUDE.md, AGENTS.md, docs/GETTING_STARTED.md, docs/BUILDING.md, docs/EXECUTION_MODEL.md e docs/AOT_SHARDING.md)
- Lista de ports existentes e catálogo para checar se o jogo já tem port: README do psxrecomp (seção Games) e https://github.com/Comfubar/PS1-Recomp-Ports
- Alternativas, só para consulta: RecompOne (https://github.com/BlackLabelHQ/RecompOne) e PS1Recomp (https://github.com/PS1Recomp/ps1-recomp)
- Estado desta máquina (verifique de novo antes de agir): [Linux, g++ presente, cmake e clang não encontrados no PATH. Ghidra não instalado]

Etapa 1, só planejamento. Não instale nada, não rode a geração do projeto e não escreva código:
1. Pesquise se [NOME DO JOGO] já tem port ou projeto de recomp (lista do psxrecomp, catálogo de ports e busca no GitHub). Se existir, me diga e proponha partir dele.
2. Clone o psxrecomp com submódulos e leia os documentos acima. Resuma as regras do CLAUDE.md que se aplicam ao nosso trabalho.
3. Diga se o fluxo do GETTING_STARTED funciona no meu sistema operacional e o que muda segundo o BUILDING.md. Liste os requisitos que faltam nesta máquina e os comandos de instalação, sem executá-los.
4. Descreva o fluxo para um projeto novo: setup do projeto a partir do .cue, geração, build e o critério "boot → menu → primeira cena".
5. Liste os riscos específicos deste jogo: overlays carregados do disco, FMV (MDEC), áudio (SPU), uso de periféricos e de memory card.
6. Salve o plano em PLANO.md e espere minha aprovação.

Depois de eu aprovar, vamos por etapas pequenas. Em cada etapa, diga o que fez, o que funcionou e o que falhou (com o trecho relevante do log). Não edite à mão funções geradas para forçar resultado: corrija a análise, o game.toml ou o runtime. Mantenha um DIARIO.md com os comandos que deram certo e os erros resolvidos.
```

---

## 4. Links

- psxrecomp: https://github.com/RetroPortingToolKit/psxrecomp
- Guia de início: https://github.com/RetroPortingToolKit/psxrecomp/blob/HEAD/docs/GETTING_STARTED.md
- Toolchain: https://github.com/RetroPortingToolKit/RetroPorting-Toolchains/releases/latest
- RetroPortingToolkit: https://retroportingtoolkit.com/
- Artigo do autor do psxrecomp: https://1379.tech/i-built-a-ps1-static-recompiler-with-no-prior-experience-and-claude-code/
- RecompOne e wiki: https://github.com/BlackLabelHQ/RecompOne
- Time Extension sobre o RecompOne: https://www.timeextension.com/news/2026/07/this-project-is-not-vibe-coded-ps1-recompilation-tool-recompone-goes-live
- PS1Recomp: https://github.com/PS1Recomp/ps1-recomp
- ps-recomp (Odin): https://github.com/plaught-armor/ps-recomp
- PSXRecompStudio: https://mao2009.github.io/PSXRecompStudio/
- Catálogo de ports: https://github.com/Comfubar/PS1-Recomp-Ports
- PCSX-Redux: https://github.com/grumpycoders/pcsx-redux
- Guia geral e prompts anteriores: `guia-recomp-com-claude.md`, `prompt-ps2-preenchido.md`
