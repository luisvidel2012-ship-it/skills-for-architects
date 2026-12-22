#!/usr/bin/env python3
"""Empaqueta main.js (Three.js, via esbuild) + casa.glb en ../casa_3d.html (archivo único, sin red).
Requisitos: npm i three esbuild (en una carpeta de trabajo; pasar su ruta como argumento)."""
import base64, subprocess, sys
from pathlib import Path
here = Path(__file__).parent; out = here.parent; npm = Path(sys.argv[1])
subprocess.run(['npx', 'esbuild', str(here / 'main.js'), '--bundle', '--minify', '--format=iife', '--define:GLB=window.GLB_DATA',
                f'--outfile={npm / "bundle.js"}', '--log-level=error'], cwd=npm, check=True,
               env={**__import__('os').environ, 'NODE_PATH': str(npm / 'node_modules')})
glb = base64.b64encode((out / 'casa.glb').read_bytes()).decode(); js = (npm / 'bundle.js').read_text(); dims = (out / 'dimensiones.json').read_text()
import json
CAPS = {1: 'Foto 1: vista general del encofrado', 4: 'Foto 4: encofrado visto desde el frente', 10: 'Foto 10: contraluz, lado largo del encofrado'}
photos = []
from PIL import Image
import io
for n, cap in CAPS.items():
    im = Image.open(out / 'fotos_obra' / f'foto_{n:02d}.jpg'); im.thumbnail((900, 900)); b = io.BytesIO(); im.save(b, 'JPEG', quality=70)
    photos.append({'src': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), 'cap': cap})
html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vivienda 3D — Metalcon (L1 a L4)</title>
<style>html,body{{margin:0;height:100%;overflow:hidden;font:13px system-ui,sans-serif}}#v{{position:fixed;inset:0}}
#p{{position:fixed;top:12px;left:12px;background:#fffe;padding:10px 12px;border-radius:8px;box-shadow:0 1px 6px #0003;max-width:250px}}
#p h1{{font-size:14px;margin:0 0 6px}}#p label{{display:block;margin:2px 0}}#vb button{{margin:2px 2px 0 0;padding:3px 7px;cursor:pointer}}
#cut{{width:100%}}#n{{position:fixed;bottom:10px;left:12px;background:#fffc;padding:5px 9px;border-radius:6px;font-size:11px;max-width:440px}}</style></head>
<body><div id="v"></div><div id="p"><h1>Vivienda unifamiliar — modelo 3D</h1><div id="vb"></div><hr><div id="ui"></div><hr>
<div>Corte horizontal: <span id="cv">sin corte</span></div><input id="cut" type="range" min="-0.2" max="10" step="0.05" value="10"></div>
<div id="n">Base: láminas L1 a L4. Muros 2,40 m y vanos según L3; pendientes derivadas de las cerchas de L4. Arrastra para orbitar, rueda para zoom.</div>
<script>window.GLB_DATA="{glb}";window.DIMS={dims};window.PHOTOS={json.dumps(photos)};</script><script>{js}</script></body></html>"""
(out / 'casa_3d.html').write_text(html); print(len(html) // 1024, 'KB')
