# 08. Lacunas: o que este boilerplate ainda não sabe

Levantamento de 22/12/2026, depois de consolidar os títulos A e B e os `.md` de `recomp/`. Ordem: do que mais pode atrapalhar o próximo jogo ao que menos pode.

## Não verificado no próprio boilerplate
1. **Os scripts generalizados não foram rodados de ponta a ponta.** `bench.py`, `pgo_train_real.py`, `build-final.sh`, `rodada.sh`, `stall_capture.py`, `repro_hidden.py` e `novo-projeto.sh` são versões refatoradas de scripts que funcionaram no título B. Passaram só na checagem de sintaxe; as máscaras de botões conferem com as do título B. O primeiro uso num jogo novo é o teste real. Os 5 patches **foram** verificados num `a4243da5` limpo.

## Casos de jogo nunca exercitados (dois títulos são pouca amostra)
2. **Motor com vários overlays por fase** (cada fase ou modo carrega outro `.EXE`/`.BIN` de código). Nos dois títulos havia um só motor. Falta um fluxo para acumular registros jogando (gravar `generic.json` de várias fases) e recompilar o cache incrementalmente.
3. **Motor no próprio executável de boot.** Nesse caso as chamadas nativas diretas (`PSX_NATIVE_STATIC_CALLS`) **se aplicariam**; não medidas.
4. **Áudio CD-DA (faixas de áudio), multidisco, PAL, controle analógico/DualShock (vibração), memory card entre sessões e compatibilidade de saves.** Nenhum foi testado de verdade.
5. **Jogos com timing sensível** (ritmo, luz de arma, entrada por quadro). O título B mostrou que a intro segue o relógio real; o efeito disso na jogabilidade não foi estudado.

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
16. **Tudo só nesta máquina** (Linux, i5-8265U, Wayland/XWayland). Windows, outra GPU ou Wayland nativo da SDL não foram testados.

## Fora do escopo até agora
17. **Fase de enhancements** (widescreen, resolução interna maior, mods, tradução, `docs/ENHANCEMENTS.md` do framework): nada explorado.
18. **Empacotamento/launcher** (`recomp-ui`, ícone, atalho) e **fluxo de git** dos patches (fork do psxrecomp? commit no submódulo?): não decididos.
19. **Arcade e PS2:** há pesquisa em `recomp/arcade-recomp-*.md`, `prompt-arcade.md` e `prompt-ps2-preenchido.md`, sem projeto. Não consolidados aqui (este boilerplate é só de PS1).

## Ambiente em máquina nova (22/12/2026)
- `scripts/setup-ambiente.sh` testado nesta máquina numa pasta temporária: 49 s, 182 MB, 47 pacotes `-dev` extraídos, 46 symlinks religados, pkg-config ok para x11/xext/xrandr/xcursor/xi/xtst/wayland/xkbcommon/alsa/udev/dbus/egl/gl. **Não testado:** build `quick` completo com esse ambiente (o configure/compilação do SDL3 é o teste real) e máquina limpa / outra versão do Ubuntu.
- Windows: nenhum passo executado; scripts bash/gdb do boilerplate não funcionam lá sem adaptação (`docs/ambiente/3-nova-maquina-linux-e-windows.md`).
