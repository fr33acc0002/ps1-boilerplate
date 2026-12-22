# Receita do build `quick` (AAAA-MM-DD)

Como recriar do zero. Base: `../ps1-boilerplate-v2/docs/02-fluxo-de-construcao.md`.

| Parte | Onde fica | Versionado? |
|---|---|---|
| psxrecomp | submódulo, commit `a4243da598516bf9db6447cab104d4cf5555e95e` | só o ponteiro |
| Patches de núcleo | `docs/patches/` (5) | sim (os patches) |
| Registro do motor | `build/quick/engine_record.json` | **não** (tem bytes do jogo) |
| Cache AOT | `build/quick/cache/<serial>/gcc/linux-x64/<chave>/` (N shards) | não; regenerável (~__ min) |

## Comandos que funcionaram
(registrar aqui à medida que forem usados: add, build, extract, compile_overlays, validação)
