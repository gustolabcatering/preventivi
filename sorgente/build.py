#!/usr/bin/env python3
"""Ricostruisce la pagina del preventivo (anteprima/index.html) da sorgente/src.html + sorgente/data.json
e la pagina pubblica index.html, che dal 21/12/2026 rimanda al sito www.gustolab.it.
Uso (dalla radice del repository): python3 sorgente/build.py"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R/'sorgente'/'src.html').read_text(encoding='utf-8')
data = json.loads((R/'sorgente'/'data.json').read_text(encoding='utf-8'))
assert src.count('__DATA__') == 1, 'src.html deve contenere __DATA__ una volta sola'
# controlla che ogni foto citata esista in foto/
foto = {p.stem for p in (R/'foto').glob('*.webp')}
usate = {'classico'} | {g.lower() for g, _ in data['gourmet']['gusti']}
for c in data['cat']:
    for g in c['groups']:
        for i in g['items']:
            usate |= set(([i['foto']] if i.get('foto') else []) + i.get('fx', []))
usate |= {m['img'] for g in data['menu'] for m in g['menu'] if m.get('img')}
mancanti, inutili = usate - foto, foto - usate
assert not mancanti, f'foto mancanti in foto/: {sorted(mancanti)}'
if inutili: print('Attenzione, foto non usate:', sorted(inutili))
pagina = src.replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
# La pagina completa resta per le prove (verifica.py) ma non va indicizzata
# <base href="../">: la pagina sta in anteprima/ ma usa foto/ e logo.svg della radice
pagina = pagina.replace('<head>', '<head>\n<meta name="robots" content="noindex, nofollow">\n<base href="../">', 1)
(R/'anteprima').mkdir(exist_ok=True)
(R/'anteprima'/'index.html').write_text(pagina, encoding='utf-8')
# Pagina pubblica: il preventivo ora è dentro il sito. Porta con sé il carrello già iniziato.
(R/'index.html').write_text((R/'sorgente'/'redirect.html').read_text(encoding='utf-8'), encoding='utf-8')
print('index.html (rimando al sito) e anteprima/index.html ricostruiti')
