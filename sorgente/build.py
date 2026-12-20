#!/usr/bin/env python3
"""Ricostruisce index.html da sorgente/src.html + sorgente/data.json.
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
(R/'index.html').write_text(src.replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('</', '<\\/')), encoding='utf-8')
print('index.html ricostruito')
