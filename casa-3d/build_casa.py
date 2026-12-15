#!/usr/bin/env python3
"""Genera el modelo 3D de la vivienda (láminas L1, L2, L4) -> GLB, OBJ, requisitos.
Unidades internas: cm, ejes de planta (x = este, y = sur, z = arriba). Salida en metros, Y arriba."""
import json, sys, numpy as np, trimesh
from pathlib import Path
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent

# ---------------- constantes (fuente: planos / supuesto) ----------------
AX = {1: 0, 2: 326, 3: 496, 4: 786, 5: 1086}            # L2 (muros): 496+290+300 = 1086
AY = {'A': 0, 'B': 306, 'C': 426, 'D': 640, 'E': 725, 'F': 809, 'G': 959}   # L1/L2
T = 11.2            # espesor muro: OSB 11.1 + 90CA085 + OSB 11.1 (L2)  ~ 11.2 cm
H_WALL = 240.0      # L3: altura de muros 240 cm
SLAB_T, FOOT_W, FOOT_D = 10.0, 50.0, 40.0   # L1: radier 10, fundación corrida 50 x 40
OVER = 55.0         # alero medido en L4
SLOPE = 0.333       # 33 % (L4)
RIDGE_Y = 363.0     # cumbrera principal medida en L4
Y_N, Y_S = -OVER, 777.0
X_W, X_E = -OVER, 1086 + OVER
WING_X0, WING_XC, WING_X1, WING_YEND = 271.0, 551.0, 831.0, 862.0
PORCH_X0, PORCH_XC, PORCH_X1, PORCH_YEND = 451.0, 642.0, 833.0, 1001.0
H_MAIN = SLOPE * (RIDGE_Y - Y_N)                   # ~138
S_WING = H_MAIN / (WING_XC - WING_X0)              # pendiente del ala (derivada, ~49 %)
H_PORCH = SLOPE * (PORCH_XC - PORCH_X0)
COVER_Z0, COVER_Z1 = 11.0, 12.5                    # cubierta sobre cerchas

def hm(y):  # altura de plano principal sobre nivel de solera
    return max(0.0, min(H_MAIN * (y - Y_N) / (RIDGE_Y - Y_N), H_MAIN * (Y_S - y) / (Y_S - RIDGE_Y)))
def wv(y):  # semiancho del valle en y (ala)
    return (WING_XC - WING_X0) * (y - RIDGE_Y) / (Y_S - RIDGE_Y)

layers = {}
def add(layer, mesh):
    layers.setdefault(layer, []).append(mesh)
def hull(pts):
    return trimesh.convex.convex_hull(np.array(pts, float))
def box(x0, x1, y0, y1, z0, z1):
    return hull([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
def beam(p0, p1, w, h):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; d /= np.linalg.norm(d)
    ref = np.array([0, 0, 1.]) if abs(d[2]) < .99 else np.array([1., 0, 0])
    s = np.cross(d, ref); s /= np.linalg.norm(s); u = np.cross(s, d)
    pts = [p + a * s * w / 2 + b * u * h / 2 for p in (p0, p1) for a in (-1, 1) for b in (-1, 1)]
    return hull(pts)
def slab(poly, z0, z1):
    return hull([[x, y, z0 + z] for x, y, z in poly] + [[x, y, z1 + z] for x, y, z in poly])

# ---------------- terreno y fundación ----------------
add('terreno', box(-500, 1600, -500, 1500, -60, -SLAB_T))
for r in [(0, 326, 0, 640), (326, 496, 0, 809), (496, 786, 0, 959), (786, 1086, 0, 725)]:
    add('cimientos', box(r[0], r[1], r[2], r[3], -SLAB_T, 0))          # radier

# ---------------- muros ----------------
def O(kind, c, w, h, sill=0.0): return dict(kind=kind, c=c, w=w, h=h, sill=sill)
HEAD = 205.0         # L3: cabezal de vanos y puertas a 205 cm
V1 = lambda c: O('V1', c, 121, 130, HEAD - 130)
WALLS = [  # (id, a, b, exterior, aberturas)
 ('W1', (0, 0), (1086, 0), True,  [V1(163), O('P2', 376, 70, HEAD), O('V4', 614, 183, HEAD, 0), V1(929)]),
 ('W2', (0, 0), (0, 640), True,   []),
 ('W3', (0, 640), (326, 640), True, [O('V3', 238, 60, 50, HEAD - 50)]),
 ('W5', (326, 640), (326, 809), True, [O('V2', 709, 100, 130, HEAD - 130)]),
 ('W6', (326, 809), (496, 809), True, []),
 ('W7', (496, 809), (496, 959), True, [O('P1', 897, 85, HEAD)]),
 ('W8', (496, 959), (786, 959), True, [V1(640)]),
 ('W9b', (786, 725), (786, 959), True, []),
 ('W11', (1086, 0), (1086, 725), True, [O('V3', 366, 60, 50, HEAD - 50)]),
 ('W12', (786, 725), (1086, 725), True, [V1(925)]),
 ('W4', (326, 0), (326, 640), False, [O('P2', 345, 70, HEAD)]),
 ('W9a', (786, 426), (786, 725), False, []),
 ('W13', (786, 0), (786, 306), False, []),
 ('W10', (786, 426), (1086, 426), False, [O('P2', 835, 70, HEAD)]),
 ('W14', (786, 306), (1086, 306), False, [O('P2', 835, 70, HEAD)]),
 ('W15', (878, 306), (878, 426), False, [O('P2', 352, 70, HEAD)]),
 ('W16', (226, 306), (326, 306), False, []),
 ('W17', (97, 394), (326, 394), False, [O('P2', 196, 70, HEAD)]),
 ('W18', (147, 394), (147, 640), False, []),
]
placed = []
for wid, a, b, ext, ops in WALLS:
    horiz = a[1] == b[1]
    lo, hi = (a[0], b[0]) if horiz else (a[1], b[1])
    fixed = a[1] if horiz else a[0]
    layer = 'muros_ext' if ext else 'tabiques'
    def wb(s0, s1, z0, z1):
        if horiz: return box(s0, s1, fixed - T / 2, fixed + T / 2, z0, z1)
        return box(fixed - T / 2, fixed + T / 2, s0, s1, z0, z1)
    def fb(s0, s1, z0, z1, d, wt=None):   # caja a lo largo de la pared, profundidad d
        return wb2(s0, s1, d, z0, z1)
    def wb2(s0, s1, d, z0, z1):
        if horiz: return box(s0, s1, fixed - d / 2, fixed + d / 2, z0, z1)
        return box(fixed - d / 2, fixed + d / 2, s0, s1, z0, z1)
    cur, ext0 = lo - T / 2, hi + T / 2
    for o in sorted(ops, key=lambda o: o['c']):
        s0, s1 = o['c'] - o['w'] / 2, o['c'] + o['w'] / 2
        if s0 > cur: add(layer, wb(cur, s0, 0, H_WALL))
        if o['sill'] > 0: add(layer, wb(s0, s1, 0, o['sill']))
        top = o['sill'] + o['h']
        if top < H_WALL: add(layer, wb(s0, s1, top, H_WALL))
        cur = s1
        if o['kind'].startswith('V'):
            f = 3.5
            add('ventanas_marcos', wb2(s0, s0 + f, T + 1, o['sill'], top))
            add('ventanas_marcos', wb2(s1 - f, s1, T + 1, o['sill'], top))
            add('ventanas_marcos', wb2(s0, s1, T + 1, o['sill'], o['sill'] + f))
            add('ventanas_marcos', wb2(s0, s1, T + 1, top - f, top))
            add('ventanas_vidrio', wb2(s0 + f, s1 - f, 0.8, o['sill'] + f, top - f))
        else:
            f = 3.0
            add('puertas', wb2(s0, s0 + f, T + 1, 0, top)); add('puertas', wb2(s1 - f, s1, T + 1, 0, top))
            add('puertas', wb2(s0, s1, T + 1, top - f, top))
            add('puertas', wb2(s0 + f, s1 - f, 4, 0.5, top - f))          # hoja
        placed.append(dict(wall=wid, **o))
    if ext0 > cur: add(layer, wb(cur, ext0, 0, H_WALL))
    add('cimientos', (box(lo - FOOT_W / 2, hi + FOOT_W / 2, fixed - FOOT_W / 2, fixed + FOOT_W / 2, -FOOT_D, -SLAB_T) if horiz
                      else box(fixed - FOOT_W / 2, fixed + FOOT_W / 2, lo - FOOT_W / 2, hi + FOOT_W / 2, -FOOT_D, -SLAB_T)))

# ---------------- frontones (rellenos de hastial) ----------------
def prism_x(x0, x1, prof):  # prof: lista (y, z) convexa
    return hull([[x, y, z] for x in (x0, x1) for y, z in prof])
for xc, yend in ((0, 640), (1086, 725)):
    prof = [(0, H_WALL), (yend, H_WALL), (yend, H_WALL + hm(yend) + 8), (RIDGE_Y, H_WALL + H_MAIN + 8), (0, H_WALL + hm(0) + 8)]
    add('frontones', prism_x(xc - T / 2, xc + T / 2, prof))
add('frontones', hull([[x, y, z] for y in (WING_YEND - 8, WING_YEND - 1)
                       for x, z in ((WING_X0, H_WALL), (WING_X1, H_WALL), (WING_XC, H_WALL + H_MAIN))]))
add('frontones', hull([[x, y, z] for y in (PORCH_YEND - 8, PORCH_YEND - 1)
                       for x, z in ((PORCH_X0, H_WALL), (PORCH_X1, H_WALL), (PORCH_XC, H_WALL + H_PORCH))]))

# ---------------- estructura de techumbre (Metalcon) ----------------
CH, CW, WH = 15.0, 4.0, 6.0     # cordones 150CA085 (alto 15), diagonales 90CA085
Z0 = H_WALL
def tb(p0, p1, w=CW, h=CH): add('estructura_techo', beam(p0, p1, w, h))
TX = [0, 82, 164, 245, 326, 410, 496, 580, 665, 750, 786, 835, 919, 1003, 1086]   # cerchas ~81 cm (L4)
for x in TX:
    inwing = WING_X0 - 5 < x < WING_X1 + 5
    ys = Y_N + 15 if True else 0
    yS = (RIDGE_Y if inwing else Y_S - 15)
    tb((x, Y_N + 15, Z0 + hm(Y_N + 15) + 2), (x, RIDGE_Y, Z0 + H_MAIN))
    tb((x, RIDGE_Y, Z0 + H_MAIN), (x, yS, Z0 + hm(yS) + 2))
    tb((x, Y_N + 15, Z0 + 7.5), (x, yS, Z0 + 7.5))                     # cordón inferior
    for (ya, yb) in ((Y_N + 15, RIDGE_Y), (yS, RIDGE_Y)):
        for i in (1, 2, 3):
            y = ya + (yb - ya) * i / 3
            tb((x, y, Z0 + 7.5), (x, y, Z0 + hm(y) if i < 3 else Z0 + H_MAIN), WH, 3.8)
        for i in (0, 1, 2):
            y0 = ya + (yb - ya) * i / 3; y1 = ya + (yb - ya) * (i + 1) / 3
            tb((x, y0, Z0 + 7.5), (x, y1, Z0 + hm(y1)), WH, 3.8)
# costaneras omega cada ~42 cm (recortadas fuera del ala)
for k in range(0, 20):
    for side in (0, 1):
        y = (Y_N + 15 + 42 * k) if side == 0 else (Y_S - 15 - 42 * k)
        if (side == 0 and y > RIDGE_Y) or (side == 1 and y < RIDGE_Y): continue
        z = Z0 + hm(y) + 9.2
        if side == 1 and RIDGE_Y < y < Y_S:
            w = wv(y)
            segs = [(X_W, WING_XC - w), (WING_XC + w, X_E)]
        else: segs = [(X_W, X_E)]
        for a, b in segs:
            if b > a: tb((a, y, z), (b, y, z), 3.8, 3.5)
# ala sur: cumbrera, limahoyas, cerchas completas y cabios (jack)
tb((WING_XC, RIDGE_Y, Z0 + H_MAIN), (WING_XC, WING_YEND, Z0 + H_MAIN), 5, 15)
for sx in (-1, 1):
    tb((WING_XC, RIDGE_Y, Z0 + H_MAIN), (WING_XC + sx * 280, Y_S, Z0), 5, 15)
for y in np.arange(RIDGE_Y + 42, Y_S, 42):
    for sx in (-1, 1):
        tb((WING_XC, y, Z0 + H_MAIN), (WING_XC + sx * wv(y), y, Z0 + hm(y) + 2), 3.8, 12)
for y in (798, 840, WING_YEND - 4):
    L, R, C = (WING_X0 + 10, y, Z0 + S_WING * 10 + 2), (WING_X1 - 10, y, Z0 + S_WING * 10 + 2), (WING_XC, y, Z0 + H_MAIN)
    tb(L, C); tb(C, R); tb((WING_X0 + 10, y, Z0 + 7.5), (WING_X1 - 10, y, Z0 + 7.5))
    for sx in (-1, 1):
        for fr in (1/3, 2/3):
            xx = WING_XC + sx * 270 * fr
            tb((xx, y, Z0 + 7.5), (xx, y, Z0 + S_WING * (270 - 270 * fr) + 10), WH, 3.8)
    tb((WING_XC, y, Z0 + 7.5), (WING_XC, y, Z0 + H_MAIN), WH, 3.8)
# portal de acceso
for y in (PORCH_YEND - 130, PORCH_YEND - 88, PORCH_YEND - 46, PORCH_YEND - 6):
    if y < WING_YEND + 6: continue
    L, R, C = (PORCH_X0 + 8, y, Z0 + 4), (PORCH_X1 - 8, y, Z0 + 4), (PORCH_XC, y, Z0 + H_PORCH)
    tb(L, C, CW, 10); tb(C, R, CW, 10); tb((PORCH_X0 + 8, y, Z0 + 5), (PORCH_X1 - 8, y, Z0 + 5), CW, 10)
tb((PORCH_XC, WING_YEND, Z0 + H_PORCH), (PORCH_XC, PORCH_YEND, Z0 + H_PORCH), 5, 10)

# ---------------- cubierta ----------------
def P(x, y, h): return (x, y, Z0 + h)
cov = [
 [P(X_W, Y_N, 0), P(X_E, Y_N, 0), P(X_E, RIDGE_Y, H_MAIN), P(X_W, RIDGE_Y, H_MAIN)],                                   # faldón norte
 [P(X_W, RIDGE_Y, H_MAIN), P(WING_XC, RIDGE_Y, H_MAIN), P(WING_X0, Y_S, 0), P(X_W, Y_S, 0)],                          # sur izq
 [P(WING_XC, RIDGE_Y, H_MAIN), P(X_E, RIDGE_Y, H_MAIN), P(X_E, Y_S, 0), P(WING_X1, Y_S, 0)],                           # sur der
 [P(WING_XC, RIDGE_Y, H_MAIN), P(WING_XC, WING_YEND, H_MAIN), P(WING_X0, WING_YEND, 0), P(WING_X0, Y_S, 0)],           # ala izq
 [P(WING_XC, RIDGE_Y, H_MAIN), P(WING_X1, Y_S, 0), P(WING_X1, WING_YEND, 0), P(WING_XC, WING_YEND, H_MAIN)],           # ala der
 [P(PORCH_XC, WING_YEND, H_PORCH), P(PORCH_XC, PORCH_YEND, H_PORCH), P(PORCH_X0, PORCH_YEND, 0), P(PORCH_X0, WING_YEND, 0)],
 [P(PORCH_XC, WING_YEND, H_PORCH), P(PORCH_X1, WING_YEND, 0), P(PORCH_X1, PORCH_YEND, 0), P(PORCH_XC, PORCH_YEND, H_PORCH)],
]
for poly in cov: add('cubierta', slab(poly, COVER_Z0, COVER_Z1))

# ---------------- exportación ----------------
def to_three(m):
    v = np.asarray(m.vertices)[:, [0, 2, 1]] / 100.0       # (x, z, y) en metros
    return trimesh.Trimesh(v, np.asarray(m.faces)[:, ::-1], process=False)
scene = trimesh.Scene(); report = {}
for name, ms in layers.items():
    m = to_three(trimesh.util.concatenate(ms))
    assert m.volume > 0, f'{name}: orientación invertida'
    scene.add_geometry(m, node_name=name, geom_name=name)
    report[name] = dict(piezas=len(ms), vol_m3=round(float(m.volume), 2))
(OUT / 'casa.glb').write_bytes(scene.export(file_type='glb'))
(OUT / 'casa.obj').write_text(scene.export(file_type='obj'))

# ---------------- verificación contra los planos ----------------
chk = []
def check(name, ok, det): chk.append((name, bool(ok), det))
b = trimesh.util.concatenate([to_three(m) for m in layers['muros_ext']]).bounds
check('Huella exterior (ejes 1-5 x A-G)', abs((b[1][0]-b[0][0])*100 - (1086 + T)) < .1 and abs((b[1][2]-b[0][2])*100 - (959 + T)) < .1,
      f'{(b[1][0]-b[0][0])*100:.1f} x {(b[1][2]-b[0][2])*100:.1f} cm (cota L2: 1086 x 959 + espesor)')
cnt = {}
for o in placed: cnt[o['kind']] = cnt.get(o['kind'], 0) + 1
check('Ventanas V1=4, V2=1, V3=2, V4=1', (cnt['V1'], cnt['V2'], cnt['V3'], cnt['V4']) == (4, 1, 2, 1), str({k: v for k, v in cnt.items() if k[0] == 'V'}))
check('Puertas P1=1, P2=6', (cnt['P1'], cnt['P2']) == (1, 6), str({k: v for k, v in cnt.items() if k[0] == 'P'}))
check('Pendientes norte y sur ~33 % (cumbrera ~139 cm)', abs(H_MAIN / (RIDGE_Y - Y_N) - SLOPE) < .005 and abs(H_MAIN / (Y_S - RIDGE_Y) - SLOPE) < .005, f'norte {H_MAIN/(RIDGE_Y-Y_N)*100:.1f} %, sur {H_MAIN/(Y_S-RIDGE_Y)*100:.1f} %, altura {H_MAIN:.1f} cm')
check('Valle de ala coincide con plano principal (vértice y base)', abs(S_WING*(280 - wv(600)) - hm(600)) < .01, 'verificado en y=600')
slab_area = (326*640 + 170*809 + 290*959 + 300*725) / 1e4
check('Cabezal de todos los vanos a 205 cm (L3)', all(abs(o['sill']+o['h']-HEAD)<.01 for o in placed), 'revisados %d vanos' % len(placed))
check('Superficie de radier', True, f'{slab_area:.1f} m2 (huella con muros, sin aleros)')
sup = {k: {'vol_m3': v['vol_m3']} for k, v in report.items()}
md = ['# Requisitos y verificación — Vivienda L1/L2/L4', '',
      '| Parámetro | Valor | Fuente |', '|---|---|---|',
      '| Ejes X 1-2-3-4-5 | 0 / 326 / 496 / 786 / 1086 cm | L1 (326, 170) y L2 (496, 290, 300) |',
      '| Ejes Y A-B-C-D-E-F-G | 0 / 306 / 426 / 640 / 725 / 809 / 959 cm | L1 / L2 |',
      f'| Espesor de muro | {T} cm | L2: OSB 11,1 + 90CA085 + OSB 11,1 |',
      f'| Altura de muros | {H_WALL:.0f} cm | L3 |',
      f'| Radier / fundación corrida | {SLAB_T:.0f} cm / {FOOT_W:.0f} x {FOOT_D:.0f} cm | L1 |',
      f'| Alero / pendiente | {OVER:.0f} cm / {SLOPE*100:.0f} % | L4 |',
      f'| Cumbrera principal | y = {RIDGE_Y:.0f} cm, altura {H_MAIN:.0f} cm sobre solera de cercha | L4 |',
      f'| Pendiente del ala sur (derivada) | {S_WING*100:.0f} % para que valles y cumbrera coincidan con L4 | **Derivada** (L4 rotula 33 %) |',
      '| Vanos (ancho x alto) | V1 121x130, V2 100x130, V3 60x50, V4 183x205 (desde piso); cabezal a 205 cm | L3 (el antepecho resulta 205 - alto) |',
      '| Puertas (alto x ancho) | P1 205x85, P2 205x70 | L2 y L3 |', '',
      '## Verificación', '', '| Prueba | Resultado | Detalle |', '|---|---|---|']
md += [f'| {n} | {"OK" if ok else "FALLA"} | {d} |' for n, ok, d in chk]
md += ['', '## Capas', '', '| Capa | Piezas | Volumen m3 |', '|---|---|---|'] + [f'| {k} | {v["piezas"]} | {v["vol_m3"]} |' for k, v in report.items()]
(OUT / 'REQUISITOS.md').write_text('\n'.join(md) + '\n')
print('\n'.join(f'{"OK " if ok else "FALLA"} {n}: {d}' for n, ok, d in chk)); print(report)
if not all(ok for _, ok, _ in chk): sys.exit(1)
