# Checklist do próximo recomp PS1

Marcar à medida que avança. Detalhes em `docs/02-fluxo-de-construcao.md` e `docs/03-desempenho.md`.

## Antes
- [ ] Dump próprio do disco (CUE/BIN). BIOS retail só local.
- [ ] Port já existe? (README do psxrecomp, PS1-Recomp-Ports, GitHub)
- [ ] Nome genérico da pasta escolhido (`ps1-title-c`); **não renomear depois**.
- [ ] Na tomada; VLC fechado; cluster `kind` parado.

## Etapa 1: planejamento (sem compilar)
- [ ] `isols.py`: SYSTEM.CNF, serial, boot, `t_addr`, entry, arquivos grandes.
- [ ] Carregador ou motor? Motor real identificado (arquivo, endereço, nº de funções).
- [ ] Overlays trocados por modo ou fase? Localizar a tabela e conferir os endereços (`docs/02-fluxo-de-construcao.md` §6b).
- [ ] Riscos: FMV, XA/CD-DA, modo de vídeo, streaming, memory card, controles.
- [ ] `PLANO.md`, `FEASIBILITY.md`, `DEVLOG.md`, `ISSUES.md` criados. **Esperar a aprovação do usuário.**

## Etapa 2: de pé
- [ ] `scripts/novo-projeto.sh <nome> <.cue>` (submódulo `a4243da5` + 9 patches). No Windows: `docs/build-recipe-windows.md`.
- [ ] `title.py add`, voltar o `recomp-ui` para `ca9e3028` e aplicar nele o patch 9, depois preencher `EXE`/`CUE` em `config.sh`.
- [ ] `title.py build --mode quick --jobs 2 --cmake-arg=-DCMAKE_BUILD_TYPE=RelWithDebInfo`.
- [ ] `./instalar-controles.sh quick` (teclas, volume +/- e volume inicial 10%). Testar com o teclado real; anotar a tecla de confirmação do menu.
- [ ] Boot até o menu (fase a). `dispatch_stats`: fração nativa.
- [ ] `aot/overlays.json` só com o motor (ou motor + overlays, §6b) → `extract` → `engine_record.json`.
- [ ] `compile_overlays.py` com `-O2` e 6 jobs, em segundo plano (status a cada 3 min).
- [ ] Validação: `overlay_loader_status`, `interp_ds_xfer`, `fmv_state`, `native=` ≈ 99,9%.
- [ ] `dma_hold_stats`: `native_lists: 0` (o patch 6 está no binário).
- [ ] Menu de **pausa** com todos os textos; salvar, fechar, reabrir e carregar.
- [ ] Fases b, c e d. Cada bug vira um `bugfix-<causa>.md`.
- [ ] `build-recipe-quick.md` escrito assim que o build ficar bom.

## Etapa 3: desempenho (uma vez só; pular se o `quick` já segura o fps do jogo na máquina-alvo)
- [ ] `nav.py` adaptado (larguras de tela, menu → partida, entrada do bench e do treino).
- [ ] `bench.py quick` funciona (S1, S2, % nativo).
- [ ] `build-final.sh` (release sem anéis + LTO + PGO de partida real), em segundo plano com status a cada 3 min.
- [ ] `rodada.sh quick rel-pgo-lto` (3 execuções alternadas). Resultado em `performance/README.md`.
- [ ] `jogar.sh` apontando para o final; o medidor (fps + frametime) aparece no canto superior esquerdo; controles reinstalados no build final.
- [ ] `repro_hidden.py` confirma que a janela oculta não trava.

## Etapa 4: widescreen (só se o usuário pedir, com o jogo estável; `docs/09-widescreen-e-menu.md`)
- [ ] `display_aspect` ao vivo numa partida: bordas sem buracos em curvas. Com buracos: descarte por vértice, cone de visão e oclusão (`09` §3).
- [ ] Menus com 3D continuam em 4:3 (`gte_game_mode = false` e a cena decidida pelo laço da fase).
- [ ] HUD nas bordas; pausa continua larga; mensagens do meio da tela inteiras (deixar o tempo acabar, perder, ganhar).
- [ ] Mudou `mod_instruction_sites`? Refazer os módulos nativos e conferir os despachos nativos.
- [ ] Todas as telas e modos em cada proporção, e com o mod desligado. Medir com `PSX_VSYNC=0`.

## Fechamento
- [ ] `settings.toml` com `vsync = "on"` (os testes com `PSX_VSYNC=0` podem ter gravado `immediate`).
- [ ] Lições novas em `ps1-boilerplate/docs/` e o essencial em `docs/referencia/ps1-licoes-recompilacao-estatica.md`.
- [ ] Lacunas de `docs/08-lacunas.md` resolvidas pelo projeto, atualizadas.
- [ ] Cópias de controles, manifestos e scripts em `backup-build/`. Commit só se o usuário pedir.
