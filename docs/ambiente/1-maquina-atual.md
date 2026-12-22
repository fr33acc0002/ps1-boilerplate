# Ambiente 1: nesta máquina (o que já está instalado)

Estratégia para o próximo jogo **nesta máquina** (i5-8265U, Ubuntu 24.04, GNOME/Wayland). Nada a instalar: o ambiente foi montado à mão em 17/12/2026 (`../../../ps1-metal-slug1/title-a/docs/DEVLOG.md`) e serviu aos títulos A e B.

## O que já existe
| Peça | Onde | Conteúdo |
|---|---|---|
| Ambiente (`PSX_TOOLS`) | `recomp/ps1-metal-slug1/` | `env.sh`, `sysroot/`, `tools-venv/` |
| `tools-venv/` | idem | Python 3.11, cmake 4.5.1, ninja 1.13.2, capstone 5.0.9 |
| `sysroot/root/` | idem | 54 `.deb` extraídos (`sysroot/debs/`): os `-dev` de X11/Wayland/ALSA/Pulse/udev/dbus/EGL/GL para o SDL3, clang 18, pkgconf, xdotool. Listas em `sysroot/novos.txt` e `novos2.txt` |
| Do sistema | `/usr` | gcc/g++ 13, git, python3, gdb |
| BIOS retail (só local) | `recomp/ps1-metal-slug1/bios-ps1-backup/scph1001.bin` | exigida pelo modo `release`; **nunca** commitar |
| Builds de referência | `ps1-metal-slug1/title-a/build/quick`, `ps1-police-chases/title-b/build/rel-pgo-lto` | para comparar fps e reaproveitar receitas |

`PSX_TOOLS` não precisa ser exportado aqui: `config.sh`, `novo-projeto.sh` e `template/env.sh` usam `recomp/ps1-metal-slug1` como padrão.

## Passos
1. `. ps1-metal-slug1/env.sh` (ou `. ./config.sh` dentro do projeto) antes de cmake/ninja/gcc/pkg-config/python do framework.
2. Ler o disco: `python3 ps1-boilerplate-v2/scripts/isols.py <bin> cat SYSTEM.CNF`.
3. `ps1-boilerplate-v2/scripts/novo-projeto.sh title-c "<.cue>"` cria `recomp/ps1-title-c/` com o psxrecomp `a4243da5` e os 6 patches.
4. Seguir `../02-fluxo-de-construcao.md` e `../../CHECKLIST.md` (quick → cache AOT → jogar → build final LTO+PGO).

## Faltou pacote?
`apt-get download <pkg>` dentro de `ps1-metal-slug1/sysroot/debs/` + `dpkg -x "<deb>" ../root` (aspas: nomes com `%3a`), reescrever os `.pc` novos (`=/usr` → sysroot) e religar symlinks `.so` quebrados. **Nunca** sudo nem `apt upgrade`. Não extrair `ccache` (quebra o build do SDL3 por falta de `libhiredis`).

## Limites desta máquina (medidos)
- CPU de 15 W: tomada obrigatória para medir; bateria derruba o clock. Cluster `kind` e VLC atrapalham (`../03-desempenho.md`).
- Cache AOT: ~45 min com 6 jobs; build final LTO+PGO: ~40 min com `-j2`; `-O3` de uma unidade grande usa até 7,5 GB de RAM.
- XWayland + vsync + janela oculta → 1 q/s: corrigido pelo patch `present-self-heal-whole-present` (e contornado por `PSX_VSYNC=0`).
- Espaço: cada build completo ~600 MB; o cache AOT do título A tem 2,5 GB **por build**. Apagar builds de experimento depois de medir (limpeza de 22/12/2026 liberou ~10 GB).

## Prós e contras
- **Pró:** zero preparação; tudo validado em dois jogos; mesmas medições de referência (título B: ~57 q/s no `rel-pgo-lto`).
- **Contra:** CPU fraca para o motor (gargalo é uma thread); builds longos; depende do caminho absoluto do disco externo (`/media/<user>/<disco>/...`).
