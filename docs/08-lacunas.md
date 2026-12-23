# 08. Lacunas: o que este boilerplate ainda não sabe

Levantamento de 22/12/2026, depois de consolidar os títulos A, B e C e os `.md` de `recomp/`. Ordem: do que mais pode atrapalhar o próximo jogo ao que menos pode.

## Não verificado no próprio boilerplate
1. **Os scripts generalizados não foram rodados de ponta a ponta.** `bench.py`, `pgo_train_real.py`, `build-final.sh`, `rodada.sh`, `stall_capture.py`, `repro_hidden.py` e `novo-projeto.sh` são versões refatoradas de scripts que funcionaram no título B. Passaram só na checagem de sintaxe; as máscaras de botões conferem com as do título B. O primeiro uso num jogo novo é o teste real. Os 9 patches do psxrecomp e o do `recomp-ui` (`ca9e3028`) **foram** verificados, em sequência, em árvores limpas. Os modelos de `scripts/windows/` criaram os títulos E e F. Do patch 10, só o teste `test_openbios_read_selection` foi rodado.

## Casos de jogo nunca exercitados (três títulos são pouca amostra)
2. **Overlays comprimidos ou em endereço variável.** O caso simples (endereço fixo, sem compressão) foi resolvido no título C: `02-fluxo-de-construcao.md` §6b. Falta um fluxo para acumular registros jogando (gravar `generic.json` de várias fases) e recompilar o cache incrementalmente.
3. **Motor no próprio executável de boot.** Visto no título D: funciona, e o `medir_nativo.py` mostra 0% porque só conta módulos; usar `dispatch_stats` e `dirty_ram_stats`. Nesse caso as chamadas nativas diretas (`PSX_NATIVE_STATIC_CALLS`) **se aplicariam**; não medidas.
4. **Áudio CD-DA:** no título D as faixas pedidas estão certas e há som, sem falhas em 16 min (medido; falta ouvir). **Multidisco, PAL, vibração e multitap.** Nenhum foi testado de verdade. **Resolvido no título C:** memory card entre sessões (salvar, fechar, reabrir, carregar). O controle padrão Xbox é reconhecido junto com o teclado; botões não conferidos um a um.
5. **Jogos com timing sensível** (ritmo, luz de arma, entrada por quadro). O título E aceita pistola de luz, mas só foi testado com controle. O título B mostrou que a intro segue o relógio real; o efeito disso na jogabilidade não foi estudado.

## Patch `gpu-draw-pacing` (novo)
- Validado em **um** jogo, no Windows, com OpenBIOS. **Não testado:** títulos A e B, Linux/gcc e BIOS SCPH-1001, que reescreve pacotes logo após o envio.
- Os custos de pintura são aproximados e formam um limite inferior. Só o teste `test_dma_gpu_list_cpu_hold.py` foi rodado; a suíte completa do psxrecomp, não.
- Num projeto que já funcione com os 5 patches, medir antes e depois de acrescentar este.

## Desempenho
6. **O título A nunca recebeu o tratamento de desempenho** (release, PGO, LTO). Não se sabe se o ganho de ~+55% sobre o `quick` se repete num jogo 2D.
7. **O LTO foi medido numa só rodada** (+10,5%, consistente nas 3 execuções, mas um só dia).
8. **O efeito do `PSX_VSYNC=0` em jogo não foi isolado.** As rodadas de 21/12 deram ~51,7 contra 47,2 antes; pode ser ele ou a sessão.
9. **A estabilidade do frametime (pior quadro, engasgos) não é medida pelo bench**: ele mede só a média. Falta registrar `perf` p95/p99 e o `max` do medidor.
10. **`-march=native` no runtime** (exige treinar de novo) e **`idle_skip` com laço auditado** (ajuste por jogo, exige aprovação; falta o método para achar o laço de espera de VSync) não foram feitos.
11. **Treino do PGO sem bot:** se o jogo for difícil de dirigir por script, falta alternativa (por exemplo, treinar com um replay gravado jogando à mão).

## Framework e ambiente
12. **Nenhuma versão do psxrecomp mais nova que `a4243da5` foi avaliada**, e os patches não foram enviados ao upstream (eles ficam aplicados, sem commit, no submódulo de cada projeto).
13. **O modo `release` depende da BIOS retail SCPH-1001.** Sem ela, o melhor caminho é `quick` + LTO + PGO sem o release, que não foi medido.
14. **O build `debug` do título B nunca foi criado**, e os comandos `ramread_*` só existem nele: pouco exercitados.
15. **Bugs abertos que podem reaparecer:** replay não gravado com SIGTERM (B #2), sprites embaralhados (A #11), `screenshot` devolvendo quadro azul vazio.
16. **Duas máquinas até agora:** Linux (i5-8265U, Wayland/XWayland, títulos A e B) e Windows (AMD 4700S + RX 6600, título C). Outra GPU e Wayland nativo da SDL não foram testados.

## Fora do escopo até agora
17. **Fase de enhancements.** Widescreen: feito no título D (`09-widescreen-e-menu.md`), num jogo que já desenhava além do 4:3, e nos títulos E e F, que descartavam nas bordas. Faltam um jogo 2D, e no D o campeonato, 2 jogadores, as outras pistas e a pausa em 21:9. Resolução interna maior, outros mods e tradução: nada explorado.
18. **Launcher:** em uso no título D no Windows; não testado no Linux (o `jogar.sh` ainda entra direto) nem com controle físico. O teste `test_player_settings_composition.py` do psxrecomp não compila, por uma função do upstream que ele não simula. **Empacotamento** (ícone, atalho) e **fluxo de git** dos patches (fork do psxrecomp? commit no submódulo?): não decididos.
19. **Arcade e PS2:** há pesquisa em `recomp/arcade-recomp-*.md`, `prompt-arcade.md` e `prompt-ps2-preenchido.md`, sem projeto. Não consolidados aqui (este boilerplate é só de PS1).

## Ambiente em máquina nova (22/12/2026)
- `scripts/setup-ambiente.sh` testado nesta máquina numa pasta temporária: 49 s, 182 MB, 47 pacotes `-dev` extraídos, 46 symlinks religados, pkg-config ok para x11/xext/xrandr/xcursor/xi/xtst/wayland/xkbcommon/alsa/udev/dbus/egl/gl. **Não testado:** build `quick` completo com esse ambiente (o configure/compilação do SDL3 é o teste real) e máquina limpa / outra versão do Ubuntu.
- Windows: `quick`, os patches e o cache AOT com clang funcionam (`build-recipe-windows.md`). LTO em uso nos títulos E e F. Em aberto: PGO, portar `psxtcp.py` (e o `bench.py`, que depende dele) e os `.sh`.

## Títulos E e F (23/12/2026)
- Não testados: controle físico, pistola de luz, som de ouvido, progresso salvo no modo história do E, fase concluída com sucesso no F.
- As telas de carregamento do F caem para 33 a 45 vblanks/s por 10 a 16 s; causa não investigada.
- O roteiro de resistência não acerta alvos: no modo de tiro do E ele ficou na primeira cena.
