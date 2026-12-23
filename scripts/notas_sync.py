#!/usr/bin/env python3
"""Junta e separa as notas pessoais (docs/notas/) num único .md para o artifact privado.

Formato do pacote: cada nota começa com um bloco
    ---
    # arquivo: <caminho relativo a docs/notas/>
    ---
    <linha em branco>
seguido do conteúdo exato da nota. O fim do conteúdo é o início do próximo bloco.

Uso:
  notas_sync.py pack   [--notas DIR] [--out DIR]   # gera <out>/notas.md e <out>/index.html
  notas_sync.py unpack ARQUIVO.md [--dest DIR]      # recria as notas em DIR (padrão: um diretório novo)
  notas_sync.py check  [--notas DIR]                # pack + unpack em memória e compara byte a byte
"""
import argparse, html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOTAS = os.path.normpath(os.path.join(HERE, '..', 'docs', 'notas'))
SKIP_DIRS = {'.artifact'}
HDR = '---\n# arquivo: {}\n---\n\n'
SPLIT = re.compile(r'^---\n# arquivo: (.+)\n---\n\n', re.M)
PREAMBLE = ('Pacote das notas pessoais de docs/notas/ (gerado por scripts/notas_sync.py).\n'
            'Cada nota começa com "---", "# arquivo: <caminho>" e "---". Não editar à mão.\n\n')


def collect(notas):
    files = []
    for root, dirs, names in os.walk(notas):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in sorted(names):
            if n.endswith('.md'):
                p = os.path.join(root, n)
                files.append((os.path.relpath(p, notas).replace(os.sep, '/'), open(p, encoding='utf-8').read()))
    return files


def pack(files):
    out = [PREAMBLE]
    for rel, text in files:
        if SPLIT.search(text):
            sys.exit(f'{rel}: contém um cabeçalho "# arquivo:" entre "---"; o pacote ficaria ambíguo')
        out.append(HDR.format(rel) + text)
    return ''.join(out)


def unpack(bundle):
    parts = SPLIT.split(bundle)
    if parts[0] != PREAMBLE:
        sys.exit('pacote sem o preâmbulo esperado')
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts), 2)]


def index_html(files):
    rows = ''.join(f'<li><a href="#n{i}">{html.escape(r)}</a> <small>{len(t.splitlines())} linhas</small></li>'
                   for i, (r, t) in enumerate(files))
    body = ''.join(f'<section id="n{i}"><h2>{html.escape(r)}</h2><pre>{html.escape(t)}</pre></section>'
                   for i, (r, t) in enumerate(files))
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Notas pessoais de recomp</title>
<meta name="claude:search" content="Cópia de segurança privada de notas pessoais em Markdown sobre recompilação estática de jogos de PS1. Lista os arquivos e mostra o texto de cada um, como um arquivo de notas. O pacote completo fica em notas.md.">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#1a1a19);--ink:light-dark(#1a1a19,#ecece8);--rule:light-dark(#d8d8d4,#3a3a37);--ac:light-dark(#0b5d63,#7fd0d6)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Hanken Grotesk",system-ui,sans-serif;overflow-x:clip}}
main{{max-width:1000px;margin:auto;padding:32px max(4vw,16px)}}
h1{{font-size:clamp(30px,6vw,44px);line-height:1.05;margin:0 0 8px}}
h2{{font-size:20px;margin:36px 0 8px;border-top:1px solid var(--rule);padding-top:16px}}
a{{color:var(--ac)}}small{{opacity:.7}}
pre{{overflow-x:auto;white-space:pre-wrap;overflow-wrap:anywhere;font:13.5px/1.5 ui-monospace,monospace;background:light-dark(#f4f4f1,#232321);padding:14px;border-radius:4px}}
</style></head><body><main>
<h1>Notas pessoais de recomp</h1>
<p>Cópia privada de <code>docs/notas/</code>, {len(files)} arquivos. O pacote completo, que o Claude lê no pull, é o <a href="notas.md">notas.md</a>.</p>
<ul>{rows}</ul>{body}
</main></body></html>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['pack', 'unpack', 'check'])
    ap.add_argument('bundle', nargs='?')
    ap.add_argument('--notas', default=NOTAS)
    ap.add_argument('--out', default=os.path.join(NOTAS, '.artifact'))
    ap.add_argument('--dest')
    a = ap.parse_args()
    if a.cmd == 'pack':
        files = collect(a.notas)
        os.makedirs(a.out, exist_ok=True)
        open(os.path.join(a.out, 'notas.md'), 'w', encoding='utf-8', newline='\n').write(pack(files))
        open(os.path.join(a.out, 'index.html'), 'w', encoding='utf-8', newline='\n').write(index_html(files))
        print(f'{len(files)} notas -> {a.out}/notas.md e index.html')
    elif a.cmd == 'unpack':
        if not a.bundle or not a.dest:
            sys.exit('uso: unpack ARQUIVO.md --dest DIR')
        for rel, text in unpack(open(a.bundle, encoding='utf-8').read()):
            p = os.path.join(a.dest, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w', encoding='utf-8', newline='\n').write(text)
            print('escrito', p)
    else:
        files = collect(a.notas)
        back = unpack(pack(files))
        ok = back == files
        print(f'{len(files)} notas; ida e volta idênticas: {ok}')
        sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
