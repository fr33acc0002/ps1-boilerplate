# 02. Fluxo de construção: do disco ao jogo nativo

Consolidado das receitas `ps1-metal-slug1/title-a/docs/build-recipe-quick.md` e `ps1-police-chases/docs/build-recipe-quick.md`. Tempos medidos num i5-8265U. Os scripts citados estão em `../scripts/`.

## 0. Ambiente (já pronto nesta máquina; em máquina nova, `scripts/setup-ambiente.sh`)
Estratégias completas: `ambiente/1-maquina-atual.md`, `ambiente/2-nova-maquina-linux.md`, `ambiente/3-nova-maquina-linux-e-windows.md`.
- **Máquina nova:** `scripts/setup-ambiente.sh <destino no disco externo>` (ex.: `/media/<user>/<disco>/recomp/ps1-tools`) e depois `export PSX_TOOLS=<destino>`. Sem sudo: confere gcc/g++/git/python3-venv do sistema (se faltar, avisa e para), cria o `tools-venv` (cmake 4.5.1, ninja 1.13.2, capstone 5.0.9), baixa com `apt-get download` só os pacotes `-dev` que o sistema não tem (a lista do título A), extrai com `dpkg -x`, faz os ajustes abaixo, gera o `env.sh` e testa o pkg-config. Recusa destino em `/`, `/usr`, `/home`, `/opt`, `/var`; caches do pip e temporários também vão para o destino. Testado nesta máquina numa pasta temporária (49 s, pkg-config ok); falta um build completo e uma máquina limpa; lista pensada para Ubuntu 24.04: em outra versão, o script avisa o pacote que não existir.
- Nesta máquina, `PSX_TOOLS` = `recomp/ps1-metal-slug1` (padrão de `config.sh`, `novo-projeto.sh` e `template/env.sh`).
- `. $PSX_TOOLS/env.sh` (aqui, `recomp/ps1-metal-slug1/env.sh`) antes de **qualquer** cmake/ninja/gcc/pkg-config/python do framework. Ele exporta `PATH`, `PKG_CONFIG_PATH`, `CMAKE_PREFIX_PATH`, includes, `LIBRARY_PATH` e `LD_LIBRARY_PATH` do sysroot.
- Conteúdo: `tools-venv/` (cmake 4.5.1, ninja 1.13.2, capstone), `sysroot/root/` (45 pacotes `-dev`, clang 18, xdotool), gcc 13 do sistema.
- Faltou pacote? `apt-get download <pkg>` + `dpkg -x <deb> sysroot/root`. **Nunca** sudo nem `apt upgrade`. Truques: reescrever os `.pc` (`=/usr` → sysroot), religar symlinks `.so`, `sysroot/toollib/` com `libpkgconf.so.3`, não extrair `ccache`, `%3a` no nome do `.deb`.

## 1. Ler o disco antes de criar o projeto (~5 min)
- `scripts/isols.py <bin> ls|exehdr <PATH>|cat <PATH>|xa`: leitor ISO9660 MODE2/2352 sem dependências.
- Procurar: `SYSTEM.CNF` (`BOOT=`), o serial, o cabeçalho `PS-X EXE` (endereço de carga `t_addr`, entry `pc0`) e os arquivos grandes `.EXE`/`.BIN`/`.STR`/`.XA`.
- **Regra prática:** executável de boot pequeno, em endereço alto e com `LoadImage` nas strings é **carregador**; o motor é outro `.EXE`.
  - Título A: o carregador tinha 53 KB e 311 funções; o motor `0x80021200` tinha 8.509 funções.
  - Título B: o carregador estava em `0x80180000`, com 79 funções; o motor `0x80010000` tinha 3.197 funções.
- **O motor pode não ser um `.EXE`** (título C): estava num arquivo de dados grande, sem cabeçalho, apontado por uma tabela `{setor, tamanho}` no executável de boot.
- Nunca copiar conteúdo do disco para os docs, só metadados.

## 2. Projeto e submódulo fixado
```sh
mkdir ps1-title-X && cd ps1-title-X && cp -r <boilerplate>/template/. .   # ou scripts/novo-projeto.sh
mkdir title-x && cd title-x && git init
git submodule add https://github.com/RetroPortingToolKit/psxrecomp.git psxrecomp
git -C psxrecomp checkout a4243da598516bf9db6447cab104d4cf5555e95e
git add psxrecomp
python3 psxrecomp/tools/title.py add --project-root . --disc "<.cue>"    # gera game.toml, seeds/, C do carregador e copia o disco para disc/
```
**Não renomear a pasta depois daqui:** o `CMakeCache.txt` e o cache gravam caminhos absolutos. Se for inevitável, ver `05-armadilhas.md`.

## 3. Patches de núcleo, todos antes do primeiro build
```sh
for p in runtime-crash-fixes fps-osd-frametime pgo-consistent-debug-tools pgo-atomic-counters present-self-heal-whole-present gpu-draw-pacing aot-extent-duplicate-name display-aspect-fps openbios-initgun2; do
  git -C psxrecomp apply --check "$PWD/../docs/patches/$p.patch" && git -C psxrecomp apply "$PWD/../docs/patches/$p.patch"; done
git -C recomp-ui checkout ca9e30287f74ba1dd6da580dfe318e1f58284e2b; git -C recomp-ui submodule update --init --recursive; git add recomp-ui   # o add traz o mais novo
git -C recomp-ui apply "$PWD/../docs/patches/recomp-ui-display-aspect-fps.patch"   # o recomp-ui vem do title.py add
```
Motivo: qualquer mudança no runtime depois do PGO invalida os perfis. Descrição de cada patch: `../patches/README.md`.

## 4. Build `quick` (~10–15 min com 2 jobs)
```sh
python3 psxrecomp/tools/title.py build --project-root . --mode quick --jobs 2 \
  --cmake-arg=-DCMAKE_BUILD_TYPE=RelWithDebInfo --disc "disc/<jogo>.cue"
```
- Debug puro roda a ~9 q/s e engana nas medições. Depois de mudar só o runtime: `cd build/quick && ninja -j2`.
- Não usar `python3 -I` com o `title.py` (quebra o import).
- Instalar controles, volume e volume inicial: `./instalar-controles.sh quick` (`docs/07-controles.md`).

## 5. Rodar e medir a fração nativa
```sh
cd build/quick && PSX_DEBUG_SERVER=1 PSX_INTERNAL_RESOLUTION=1x PSX_VSYNC=0 ./<EXE> --no-launcher --disc "../../disc/<jogo>.cue" --debug-port 4370
```
`scripts/dbg.py '{"cmd":"dispatch_stats"}'`. Se a fração nativa for baixa (título A: 25–30%), o motor está rodando interpretado e é preciso o passo 6.

## 6. Registro do motor + cache AOT
**Registro (~10 s):** em `aot/overlays.json`, colocar **só o executável do motor** em `psx_exe`, com `expected_records: 1`. Com o boot junto dá `Expected 2 recipes, got 1`.
```sh
python3 psxrecomp/tools/aot_overlay_pipeline.py extract --profile aot/overlays.json --game-toml game.toml \
  --recompiler psxrecomp/recompiler/build/psxrecomp-game --work-dir build/aot-work --gcc "$(which gcc)" --workers 2
cp build/aot-work/disc-aot-*/generic.json build/quick/engine_record.json
```
Se o `extract` falhar (no título A, dois executáveis compartilhavam o mesmo endereço), usar o `generic.json` de uma execução gravada.

**Cache (~45 min a ~1 h com 6 jobs; `-O2`, padrão):**
```sh
python3 psxrecomp/tools/compile_overlays.py --captures build/quick/engine_record.json --game-toml game.toml \
  --recompiler psxrecomp/recompiler/build/psxrecomp-game --runtime-include psxrecomp/runtime/include \
  --out-dir build/quick/cache --gcc "$(which gcc)" --jobs 6
```
- O `seeds=` do `extract` prevê o tempo: 8.509 funções levaram ~1 h; 3.197 levaram 45 min.
- O cache depende do recompilador e do registro, não do runtime. Ele pode ser **copiado** para qualquer build (`quick`, `release`, PGO, LTO). Fragmentos `skipped` (auditoria do C gerado, delay-slot-identity) caem com segurança no interpretador.

## 6b. Vários overlays por modo ou fase (título C)
Quando o código fica em endereço fixo e sem compressão, dá para compilar tudo direto do disco, sem jogar cada modo antes.
1. **Achar as imagens:** procurar no executável de boot a tabela do arquivo de dados (pares em ordem crescente que cabem no arquivo). Overlays trocados entre si carregam no **mesmo endereço**.
2. **Conferir cada endereço:** contar quantos `jal` internos caem em início de função com a base suposta e repetir com a base deslocada em `0x1000`. A certa ganha com folga (motor do título C: 332 contra 3).
3. **Recortar o motor** no endereço onde começam os overlays: o resto da imagem é só reserva e será sobrescrito.
4. **Descrever** as imagens num JSON e gerar o perfil: `scripts/gerar_perfil_overlays.py`. Ele usa `fixed_address_extents`, `cross_image_call_roots` e `expected_records` igual ao número de imagens. A regra "só o motor" do passo 6 não vale aqui.
5. **Excluir** demos de outros jogos que venham no disco.
6. **`extract`** e depois **`scripts/compilar_overlays.py`** (6 processos, uma receita cada; escrito para o Windows). Título C: 15 de 15 em 255 s.
7. **Medir em cada modo** (`scripts/medir_nativo.py`), não só no primeiro. O CRC dos primeiros bytes no endereço do overlay diz qual está carregado.

## 7. Validar
| Verificação | Esperado |
|---|---|
| `{"cmd":"overlay_loader_status"}` | `registered` > 0 e `last_msg` com `loaded …so`; `dispatch_native` ≫ `dispatch_interp_fallback` |
| `{"cmd":"interp_ds_xfer"}` | `ok:true` (o patch de núcleo está no binário) |
| `{"cmd":"fmv_state"}` | `mdec_decode_count` > 0 e `xa_stream_active` em jogos com vídeo |
| linha `native=` no log ao fechar | ≈ 99,9% |
| `{"cmd":"dma_hold_stats"}` | `native_lists: 0` (o patch `gpu-draw-pacing` está ativo) |
| pausa, menus e telas de instrução | todos os textos aparecem |
| `{"cmd":"perf"}`, `{"cmd":"vblank_rate"}` | fps real, percentis e NTSC/PAL |

## 8. Fases de pronto
(a) boot até o menu → (b) primeiro vídeo sem travar → (c) primeira fase jogável → (d) X minutos sem crash, com ~99% nativo → (e) build final otimizado (`03-desempenho.md`).

## 9. Builds e o que cada um faz
| Build | Para quê | Observação |
|---|---|---|
| `quick` (RelWithDebInfo, `-O2`) | jogar e desenvolver | anéis de diagnóstico sempre ligados (~3% de custo) |
| `debug` (`-DPSX_DEBUG_TOOLS=ON`) | investigar (`ramread_*` etc.) | separado; o cache pode ser copiado |
| `release` | build final | exige BIOS retail SCPH-1001 (`PSXRECOMP_BIOS_SCPH1001_IMAGE`); sem TCP nem anéis, salvo manifesto; exclui os mods `cd-speed`/`fast-loading` |
| final (release + LTO + PGO) | jogar no máximo | `scripts/build-final.sh`; ~40 min |
