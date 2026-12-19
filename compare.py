"""Side-by-side sheets: flow deep (reference, screen only) vs our theme, same file extensions."""
import json, os, subprocess, sys
R = os.path.expanduser('~/.vscode/extensions/thang-nm.flow-icons-2.0.10/')
T = os.path.expanduser('~/Documents/orzu-icons/theme/')
S = sys.argv[1] if len(sys.argv) > 1 else '/tmp/'
fj = json.load(open(R + 'deep.json')); fd = fj['iconDefinitions']
t = json.load(open(T + 'orzu-icons.json')); d = t['iconDefinitions']
common = [e for e in fj['fileExtensions'] if e in t['fileExtensions']]
PRIORITY = ['ts','tsx','js','jsx','json','md','css','scss','html','py','go','rs','java','c','cpp','cs','php','rb','sql','sh','yml','yaml','toml','xml','vue','svelte','swift','kt','dart','lua','env','lock','svg','png','jpg','pdf','zip','txt','log','gitignore','dockerfile','graphql','prisma','sass','less','ini','csv','mdx','astro']
exts = [e for e in PRIORITY if e in common] + [e for e in common if e not in PRIORITY][:max(0, 96 - len(PRIORITY))]
print('common extensions', len(common), 'shown', len(exts))
cells = []
for i, e in enumerate(exts):
    pair = []
    for tag, p in (('f', os.path.normpath(R + fd[fj['fileExtensions'][e]]['iconPath'])), ('o', T + d[t['fileExtensions'][e]]['iconPath'][2:])):
        o = f'{S}cmp_{i}_{tag}.png'
        subprocess.run(['rsvg-convert', '-w', '80', '-h', '80', '-b', '#14141c', p, '-o', o], capture_output=True)
        pair.append(o)
    subprocess.run(['magick', *pair, '+append', f'{S}pair_{i}.png'])
    cells.append(f'{S}pair_{i}.png')
for n, chunk in enumerate([cells[:48], cells[48:96]]):
    if chunk:
        subprocess.run(['magick', 'montage', *chunk, '-tile', '8x', '-geometry', '+6+6', '-background', '#14141c', f'{S}sheet_{n}.png'])
print(exts)
