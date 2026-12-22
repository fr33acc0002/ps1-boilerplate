# Ambiente 2: máquina Linux nova (ex.: Ryzen 4700S + RX 6600)

Estratégia para montar o ambiente **do zero em outro Linux**, mantendo a regra do usuário: **nada no disco do sistema e sem sudo**. Tudo vai para uma pasta no disco externo (ou numa partição de dados).

## Duas formas de levar o ambiente
| Forma | Quando usar | Como |
|---|---|---|
| **A. Recriar com o script** (recomendado) | outra distro/versão, outro ponto de montagem | `ps1-boilerplate-v2/scripts/setup-ambiente.sh <destino>` |
| **B. Levar o disco externo** | mesmo Ubuntu 24.04 **e** mesmo ponto de montagem (`/media/<user>/<disco>`) | ligar o disco e usar como no `1-maquina-atual.md` |

Na forma B, se o ponto de montagem mudar, o `env.sh`, os `.pc` do sysroot, o symlink de `sysroot/toollib/` e os builds (CMake grava caminhos absolutos) quebram. Nesse caso, use a forma A e recompile os builds (o cache AOT `.so` pode ser copiado; ver abaixo).

## Pré-requisitos do sistema (não são instalados pelo script)
`gcc`, `g++`, `make`, `git`, `python3` com `venv`, `apt-get`/`dpkg` (Debian/Ubuntu). Se faltar, o script lista e para: é a única coisa que pede alguém com sudo. Em Fedora/Arch o script não serve como está (usa apt): ali, baixar os pacotes `-devel` com `dnf download` + `rpm2cpio | cpio -idm`, ou usar o toolchain do framework (`psxrecomp/tools/fetch_toolchain.sh --artifact linux-x64`, cmake+clang+ninja prontos; os `-dev` de X11/Wayland/ALSA continuam necessários para o SDL3).

## Passos
1. Montar o disco externo e copiar/clonar `recomp/ps1-boilerplate-v2/` (e o disco do jogo; **nunca** por serviço externo).
2. `ps1-boilerplate-v2/scripts/setup-ambiente.sh /media/<user>/<disco>/recomp/ps1-tools`
   - recusa destino em `/`, `/usr`, `/home`, `/opt`, `/var`;
   - cria `tools-venv` (cmake 4.5.1, ninja 1.13.2, capstone 5.0.9), com cache do pip e temporários dentro do destino;
   - `apt-get -s install` para saber o que o sistema **não** tem; baixa só esses `.deb` e extrai com `dpkg -x` (atualizações de pacotes do sistema são ignoradas);
   - reescreve os `.pc`, religa os symlinks `.so`, cria `sysroot/toollib/libpkgconf.so.3`, gera `env.sh` e testa o pkg-config (x11, wayland, alsa, udev, dbus, egl, gl).
3. `export PSX_TOOLS=/media/<user>/<disco>/recomp/ps1-tools` (pôr no `~/.bashrc`/`~/.zshrc` é a única escrita fora do disco externo; alternativa: exportar a cada sessão).
4. `ps1-boilerplate-v2/scripts/novo-projeto.sh title-c "<.cue>"` e seguir o `CHECKLIST.md`.
5. BIOS retail para o modo `release`: copiar o dump **próprio** manualmente e apontar `BIOS_RETAIL` no `config.sh` (nunca baixar, nunca commitar).

## O que dá para reaproveitar de um projeto existente
- **Cache AOT** (`build/<modo>/cache/<serial>/...`): os `.so` não usam `-march=native`; copiar para o build novo evita 45 min–1 h. Conferir que o psxrecomp e os patches são os mesmos (`a4243da5` + 6 patches).
- **Perfis PGO (`.gcda`) não:** os nomes codificam o caminho do build e o gcc rejeita perfis de outra árvore ("source locations changed"). Treinar de novo (`pgo_train_real.py`).
- `keybinds.ini`/`config.ini`/`settings.toml`: `scripts/instalar-controles.sh <build>`.

## O que muda com CPU/GPU melhores
- Gargalo = uma thread do motor: um desktop Zen 2 a ~4 GHz deve dar folga para 60 q/s (estimativa, **medir** com `bench.py` antes de afirmar).
- Builds: subir `-j` (o `AGENTS.md` pede 2 jobs para não disputar com o jogo; numa máquina dedicada, combinar com o usuário). 16 GB bastam com `-O2`; `-O3` + muitos jobs pode estourar.
- GPU dedicada: resolução interna 4x deixa de custar fps; vale testar o renderer Vulkan.
- Medidas antigas (bateria, 15 W, cluster/VLC) **não valem** lá: refazer a base com `bench.py` (3 rodadas alternadas).

## Verificação do ambiente
`. $PSX_TOOLS/env.sh; cmake --version; ninja --version; pkg-config --exists x11 wayland-client alsa && echo ok`, depois o build `quick` do projeto novo (o configure do SDL3 é o teste real).

## Estado do script
Escrito em 22/12/2026 a partir do procedimento manual do título A. Testado nesta máquina numa pasta temporária: 49 s, 182 MB, 47 pacotes, pkg-config ok (`../08-lacunas.md`). Ainda não rodado numa máquina limpa nem seguido de um build completo.
