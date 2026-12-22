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
RIDGE_Y = 363.0     # cumbrera principal medida en L4
Y_N, Y_S = -OVER, 777.0
X_W, X_E = -OVER, 1086 + OVER
WING_X0, WING_XC, WING_X1, WING_YEND = 271.0, 551.0, 831.0, 862.0
PORCH_X0, PORCH_XC, PORCH_X1, PORCH_YEND = 451.0, 642.0, 833.0, 1001.0
H_MAIN = 172.0      # L4 cerchas 1 y 3: sqrt(451^2-417^2)=171,8 y sqrt(329^2-280^2)=172,7
SLOPE = H_MAIN / (RIDGE_Y - Y_N)                   # ~41 % (L4 rotula 33 %)
S_WING = H_MAIN / (WING_XC - WING_X0)              # pendiente del ala (derivada, ~49 %)
H_PORCH = SLOPE * (PORCH_XC - PORCH_X0)            # sin dato: misma pendiente que el cuerpo principal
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
def beam(p0, p1, w, h, side=None):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; d /= np.linalg.norm(d)
    if side is not None:
        s = np.array(side, float); s = s - s.dot(d) * d
    else:
        ref = np.array([0, 0, 1.]) if abs(d[2]) < .99 else np.array([1., 0, 0])
        s = np.cross(d, ref)
    s /= np.linalg.norm(s); u = np.cross(s, d)
    pts = [p + a * s * w / 2 + b * u * h / 2 for p in (p0, p1) for a in (-1, 1) for b in (-1, 1)]
    return hull(pts)
def slab(poly, z0, z1):
    return hull([[x, y, z0 + z] for x, y, z in poly] + [[x, y, z1 + z] for x, y, z in poly])

# ---------------- terreno y fundación ----------------
add('terreno', box(-500, 1600, -500, 1500, -60, -SLAB_T))
for r in [(0, 326, 0, 640), (326, 496, 0, 809), (496, 786, 0, 959), (786, 1086, 0, 725)]:
    add('radier', box(r[0], r[1], r[2], r[3], -SLAB_T, 0))             # radier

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
BRACED = {'W7', 'W9a', 'W9b', 'W13', 'W14', 'W16', 'W10', 'W3', 'W12', 'W6', 'W8'}   # L3: cruces de San Andrés
OSB = 1.11
placed = []
for wid, a, b, ext, ops in WALLS:
    horiz = a[1] == b[1]
    lo, hi = (a[0], b[0]) if horiz else (a[1], b[1])
    fixed = a[1] if horiz else a[0]
    layer = 'muros_ext' if ext else 'tabiques'
    def bx(s0, s1, d0, d1, z0, z1):         # caja: a lo largo s0..s1, profundidad d0..d1 (relativa al eje), z0..z1
        if horiz: return box(s0, s1, fixed + d0, fixed + d1, z0, z1)
        return box(fixed + d0, fixed + d1, s0, s1, z0, z1)
    cx, cy = 540.0, 480.0                    # centro de la casa: define la cara exterior
    sgn = (1 if fixed > cy else -1) if horiz else (1 if fixed > cx else -1)
    def siding(s0, s1, z0, z1):             # tablas traslapadas de 15 cm, 1 cm de relieve
        z = z0
        while z < z1 - 0.1:
            zt = min(z + 15.0, z1)
            if zt - z > 1.0:
                d0, d1 = (T / 2, T / 2 + 1.0) if sgn > 0 else (-T / 2 - 1.0, -T / 2)
                add('revestimiento', bx(s0, s1, d0, d1, z + 0.4, zt - 0.2))
            z = zt
    def boards(s0, s1, z0, z1):             # dos placas OSB 11,1 mm (+ revestimiento exterior)
        add(layer, bx(s0, s1, -T / 2, -T / 2 + OSB, z0, z1)); add(layer, bx(s0, s1, T / 2 - OSB, T / 2, z0, z1))
        if ext: siding(s0, s1, z0, z1)
    def frame(s0, s1, z0, z1, d=T + 1):     # marcos de vanos (sobresalen 0,5 por lado)
        return bx(s0, s1, -d / 2, d / 2, z0, z1)
    def core(s0, s1, z0, z1, d=9.0, lay='muros_estructura'):
        add(lay, bx(s0, s1, -d / 2, d / 2, z0, z1))
    cur, ext0 = lo - T / 2, hi + T / 2
    solids, upper, lower, runs = [], [], [], []
    for o in sorted(ops, key=lambda o: o['c']):
        s0, s1 = o['c'] - o['w'] / 2, o['c'] + o['w'] / 2
        top = o['sill'] + o['h']
        if s0 > cur: boards(cur, s0, 0, H_WALL); solids.append((cur, s0))
        if o['sill'] > 0: boards(s0, s1, 0, o['sill'])
        if top < H_WALL: boards(s0, s1, top, H_WALL)
        cur = s1
        # --- estructura de vano (L3: dintel 2x90CA085, montantes rey, soleras 92C085)
        core(s0 - 3.8, s1 + 3.8, top, top + 9, 9)                      # dintel
        n = int(np.ceil((s1 - s0) / 40))
        for c in np.linspace(s0 + 1.9, s1 - 1.9, n + 1) if (s1 - s0) > 8 else []:
            if top + 9 < H_WALL - 3: core(c - 1.9, c + 1.9, top + 9, H_WALL - 3, 9)      # cripples sobre dintel
            if o['sill'] > 6: core(c - 1.9, c + 1.9, 3, o['sill'] - 3, 9)                # cripples bajo antepecho
        if o['sill'] > 0: core(s0, s1, o['sill'] - 3, o['sill'], 9.2)                    # solera de antepecho
        runs.append((s0, s1, o))
        if o['kind'].startswith('V'):
            f = 3.5
            add('ventanas_marcos', frame(s0, s0 + f, o['sill'], top)); add('ventanas_marcos', frame(s1 - f, s1, o['sill'], top))
            add('ventanas_marcos', frame(s0, s1, o['sill'], o['sill'] + f)); add('ventanas_marcos', frame(s0, s1, top - f, top))
            add('ventanas_vidrio', bx(s0 + f, s1 - f, -0.4, 0.4, o['sill'] + f, top - f))
        else:
            f = 3.0
            add('puertas', frame(s0, s0 + f, 0, top)); add('puertas', frame(s1 - f, s1, 0, top)); add('puertas', frame(s0, s1, top - f, top))
            add('puertas', bx(s0 + f, s1 - f, -2, 2, 0.5, top - f))             # hoja
            add('puertas', bx(s1 - f - 9, s1 - f - 6, -4.2, 4.2, 100, 102))      # manilla
        placed.append(dict(wall=wid, pos=((o['c'], fixed) if horiz else (fixed, o['c'])), nrm=((0, sgn) if horiz else (sgn, 0)), ext=ext, **o))
    if ext0 > cur: boards(cur, ext0, 0, H_WALL); solids.append((cur, ext0))
    # cierres de testa (dejan la pared cerrada en extremos libres)
    boards_end = [(lo - T / 2, lo - T / 2 + OSB), (hi + T / 2 - OSB, hi + T / 2)]
    for e0, e1 in boards_end: add(layer, bx(e0, e1, -T / 2, T / 2, 0, H_WALL))
    # --- bastidor Metalcon por tramos macizos: montantes 90CA085 @ ~40 cm, PL 100x0.85, cruces
    for (s0, s1) in solids:
        L = s1 - s0
        if L < 4: continue
        n = max(1, int(round(L / 40)))
        for c in np.linspace(s0 + 1.9, s1 - 1.9, n + 1): core(c - 1.9, c + 1.9, 3, H_WALL - 3, 9)
        for zc in (81, 165): core(s0, s1, zc - 5, zc + 5, 0.4)
        if wid in BRACED and L >= 100:
            for (za, zb) in ((6, H_WALL - 6), (H_WALL - 6, 6)):
                p0 = (s0 + 4, za); p1 = (s1 - 4, zb)
                P0 = (p0[0], fixed, p0[1]) if horiz else (fixed, p0[0], p0[1])
                P1 = (p1[0], fixed, p1[1]) if horiz else (fixed, p1[0], p1[1])
                add('muros_estructura', beam(P0, P1, 0.6, 5, side=(0, 1, 0) if horiz else (1, 0, 0)))
    # soleras inferior (salvo puertas) y superior 92C085
    cuts = sorted([(r[0], r[1]) for r in runs if r[2]['kind'].startswith('P')])
    x = lo - T / 2
    for c0, c1 in cuts + [(ext0, ext0)]:
        if c0 > x: core(x, c0, 0, 3, 9.2)
        x = c1
    core(lo - T / 2, ext0, H_WALL - 3, H_WALL, 9.2)
    # fundación corrida bajo el muro
    add('cimientos', (box(lo - FOOT_W / 2, hi + FOOT_W / 2, fixed - FOOT_W / 2, fixed + FOOT_W / 2, -FOOT_D, -SLAB_T) if horiz
                      else box(fixed - FOOT_W / 2, fixed + FOOT_W / 2, lo - FOOT_W / 2, hi + FOOT_W / 2, -FOOT_D, -SLAB_T)))

# ---------------- encofrado de fundación corrida (tablas por el contorno exterior de cada zapata) ----------------
FR = []   # rectángulos de zapata (x0, x1, y0, y1)
for wid, a_, b_, ext_, ops_ in WALLS:
    x0, x1 = sorted((a_[0], b_[0])); y0, y1 = sorted((a_[1], b_[1]))
    FR.append((x0 - FOOT_W / 2, x1 + FOOT_W / 2, y0 - FOOT_W / 2, y1 + FOOT_W / 2) if a_[1] == b_[1] else (x0 - FOOT_W / 2, x1 + FOOT_W / 2, y0 - FOOT_W / 2, y1 + FOOT_W / 2))
def free(lo, hi, cuts):
    segs = [(lo, hi)]
    for c0, c1 in sorted(cuts):
        new = []
        for s0, s1 in segs:
            if c1 <= s0 or c0 >= s1: new.append((s0, s1)); continue
            if c0 > s0: new.append((s0, c0))
            if c1 < s1: new.append((c1, s1))
        segs = new
    return [(s0, s1) for s0, s1 in segs if s1 - s0 > 1]
BT, BZ0, BZ1 = 2.5, -FOOT_D, 5.0                          # tablas de 2,5 cm; de la base de la zapata a +5 cm
for i, (x0, x1, y0, y1) in enumerate(FR):
    others = [r for j, r in enumerate(FR) if j != i]
    for y, sg in ((y0, -1), (y1, 1)):                       # caras largas paralelas a x
        cuts = [(r[0], r[1]) for r in others if r[2] < y < r[3]]
        for s0, s1 in free(x0, x1, cuts): add('encofrado', box(s0, s1, y if sg > 0 else y - BT, y + BT if sg > 0 else y, BZ0, BZ1))
    for x, sg in ((x0, -1), (x1, 1)):                       # caras paralelas a y
        cuts = [(r[2], r[3]) for r in others if r[0] < x < r[1]]
        for s0, s1 in free(y0, y1, cuts): add('encofrado', box(x if sg > 0 else x - BT, x + BT if sg > 0 else x, s0, s1, BZ0, BZ1))
    horiz = (x1 - x0) > (y1 - y0)                           # travesaños de ancho cada ~1 m
    n = int(((x1 - x0) if horiz else (y1 - y0)) // 100)
    for k in range(1, n + 1):
        c = (x0 + (x1 - x0) * k / (n + 1)) if horiz else (y0 + (y1 - y0) * k / (n + 1))
        add('encofrado', box(c - 2, c + 2, y0 - BT, y1 + BT, BZ1 - 2, BZ1) if horiz else box(x0 - BT, x1 + BT, c - 2, c + 2, BZ1 - 2, BZ1))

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
CH, CW = 15.0, 8.0                 # cordones 2x150CA085: 15 de alto en el plano, 8 de ancho
Z0 = H_WALL
def tb(p0, p1, w=CW, h=CH, side=None): add('estructura_techo', beam(p0, p1, w, h, side))
def truss(axis, fixed, a, r, b, H, left=True, right=True):
    """Cercha Howe en el plano perpendicular a 'axis'. a=alero izq, r=cumbrera, b=alero der (coordenadas a lo largo de axis)."""
    P = (lambda c, z: (fixed, c, Z0 + z)) if axis == 'y' else (lambda c, z: (c, fixed, Z0 + z))
    side = (1, 0, 0) if axis == 'y' else (0, 1, 0)
    hl = lambda c: H * (c - a) / (r - a); hr = lambda c: H * (b - c) / (b - r)
    end = b if right else r
    tb(P(a if left else r, 7.5), P(end, 7.5), CW, CH, side)                         # cordón inferior
    if left:  tb(P(a, 0), P(r, H), CW, CH, side)
    if right: tb(P(r, H), P(b, 0), CW, CH, side)
    for (c0, c1, hf, ok, mirror) in ((a, r, hl, left, False), (r, b, hr, right, True)):
        if not ok: continue
        n = max(2, int(round(abs(c1 - c0) / 60)))                                       # paneles ~60 cm (L4)
        cs = [c0 + (c1 - c0) * i / n for i in range(n + 1)]
        for i in range(1, n + 1):
            if mirror and i == n: continue
            if not mirror or i > 0: tb(P(cs[i], 7.5), P(cs[i], hf(cs[i]) if (i < n or mirror) else H), 4, 9, side)   # montantes
        for i in range(n):                                                               # diagonales, suben hacia la cumbrera
            if mirror: tb(P(cs[i + 1], 7.5), P(cs[i], hf(cs[i])), 4, 9, side)
            else:      tb(P(cs[i], 7.5), P(cs[i + 1], hf(cs[i + 1])), 4, 9, side)
TX = [0, 82, 164, 245, 326, 410, 496, 580, 665, 750, 786, 835, 919, 1003, 1086]   # cerchas ~81 cm (L4)
for x in TX:
    inwing = WING_X0 - 5 < x < WING_X1 + 5
    truss('y', x, Y_N, RIDGE_Y, Y_S, H_MAIN, True, not inwing)
# costaneras omega 38x35x0.85 cada ~42 cm (recortadas fuera del ala)
for k in range(0, 20):
    for side in (0, 1):
        y = (Y_N + 15 + 42 * k) if side == 0 else (Y_S - 15 - 42 * k)
        if (side == 0 and y > RIDGE_Y) or (side == 1 and y < RIDGE_Y): continue
        z = Z0 + hm(y) + 9.2
        segs = [(X_W, X_E)]
        if side == 1 and RIDGE_Y < y < Y_S:
            w = wv(y); segs = [(X_W, WING_XC - w), (WING_XC + w, X_E)]
        for a, b in segs:
            if b > a: tb((a, y, z), (b, y, z), 3.8, 3.5)
# ala sur: cumbrera, limahoyas, cabios y cerchas completas (cercha 3 de L4: luz 560)
tb((WING_XC, RIDGE_Y, Z0 + H_MAIN), (WING_XC, WING_YEND, Z0 + H_MAIN), 5, 15)
for sx in (-1, 1):
    tb((WING_XC, RIDGE_Y, Z0 + H_MAIN), (WING_XC + sx * 280, Y_S, Z0), 5, 15)
for y in np.arange(RIDGE_Y + 42, Y_S, 42):
    for sx in (-1, 1):
        tb((WING_XC, y, Z0 + H_MAIN), (WING_XC + sx * wv(y), y, Z0 + hm(y) + 2), 4, 12, (0, 1, 0))
for y in (798, 840, WING_YEND - 4):
    truss('x', y, WING_X0, WING_XC, WING_X1, H_MAIN)
# portal de acceso
for y in (PORCH_YEND - 130, PORCH_YEND - 88, PORCH_YEND - 46, PORCH_YEND - 6):
    if y > WING_YEND + 6: truss('x', y, PORCH_X0, PORCH_XC, PORCH_X1, H_PORCH)
tb((PORCH_XC, WING_YEND, Z0 + H_PORCH), (PORCH_XC, PORCH_YEND, Z0 + H_PORCH), 5, 10)

# ---------------- cubierta (plancha acanalada) ----------------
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
ZT = Z0 + COVER_Z1 + 0.5
def course(p0, p1): add('cubierta', beam(p0, p1, 1.3, 1.0))             # hilera de tejas asfálticas
def hS(y): return H_MAIN * (Y_S - y) / (Y_S - RIDGE_Y)
def hN(y): return H_MAIN * (y - Y_N) / (RIDGE_Y - Y_N)
for y in np.arange(Y_N + 8, RIDGE_Y - 2, 17.0): course((X_W, y, ZT + hN(y)), (X_E, y, ZT + hN(y)))
for y in np.arange(RIDGE_Y + 8, Y_S - 2, 17.0):
    z = ZT + hS(y)
    if y < Y_S: w = wv(y); segs = [(X_W, WING_XC - w), (WING_XC + w, X_E)]
    for a_, b_ in segs: course((a_, y, z), (b_, y, z))
for x in np.arange(WING_X0 + 8, WING_XC - 2, 15.0):                  # ala: hileras paralelas a la cumbrera
    yv = RIDGE_Y + (WING_XC - x) * (Y_S - RIDGE_Y) / 280
    h = S_WING * (x - WING_X0)
    course((x, yv, ZT + h), (x, WING_YEND, ZT + h)); xr = 2 * WING_XC - x
    course((xr, yv, ZT + h), (xr, WING_YEND, ZT + h))
for x in np.arange(PORCH_X0 + 8, PORCH_XC - 2, 15.0):                # portal
    h = SLOPE * (x - PORCH_X0); xr = PORCH_X0 + PORCH_X1 - x
    course((x, WING_YEND, ZT + h), (x, PORCH_YEND, ZT + h))
    h2 = SLOPE * (PORCH_X1 - xr) if False else H_PORCH * (PORCH_X1 - xr) / (PORCH_X1 - PORCH_XC)
    course((xr, WING_YEND, ZT + h2), (xr, PORCH_YEND, ZT + h2))
ZC = Z0 + COVER_Z1 + 2.2                                       # cumbreras, limahoyas y tapacanes
def cap(p0, p1, w=30, h=3): add('cubierta', beam(p0, p1, w, h))
cap((X_W, RIDGE_Y, ZC + H_MAIN), (X_E, RIDGE_Y, ZC + H_MAIN))
cap((WING_XC, RIDGE_Y, ZC + H_MAIN), (WING_XC, WING_YEND, ZC + H_MAIN))
cap((PORCH_XC, WING_YEND, ZC + H_PORCH), (PORCH_XC, PORCH_YEND, ZC + H_PORCH), 24)
for sx in (-1, 1): cap((WING_XC, RIDGE_Y, ZC + H_MAIN), (WING_XC + sx * 280, Y_S, ZC), 24)
FZ = Z0 - 2
for (x0, x1) in ((X_W, WING_X0), (WING_X1, X_E)): add('madera', box(x0, x1, Y_S, Y_S + 2, FZ, Z0 + COVER_Z1))     # tapacán sur
add('madera', box(X_W, X_E, Y_N - 2, Y_N, FZ, Z0 + COVER_Z1))                                                    # tapacán norte
for xx in (X_W - 2, X_E):                                                                                          # tapacanes de hastial
    sd = (1, 0, 0)
    add('madera', beam((xx + 1, Y_N, Z0 + 3), (xx + 1, RIDGE_Y, Z0 + H_MAIN + 3), 2, 16, sd))
    add('madera', beam((xx + 1, RIDGE_Y, Z0 + H_MAIN + 3), (xx + 1, Y_S, Z0 + 3), 2, 16, sd))
add('madera', beam((WING_X0, WING_YEND + 1, Z0 + 3), (WING_XC, WING_YEND + 1, Z0 + H_MAIN + 3), 2, 16, (0, 1, 0)))
add('madera', beam((WING_XC, WING_YEND + 1, Z0 + H_MAIN + 3), (WING_X1, WING_YEND + 1, Z0 + 3), 2, 16, (0, 1, 0)))
add('madera', beam((PORCH_X0, PORCH_YEND + 1, Z0 + 3), (PORCH_XC, PORCH_YEND + 1, Z0 + H_PORCH + 3), 2, 14, (0, 1, 0)))
add('madera', beam((PORCH_XC, PORCH_YEND + 1, Z0 + H_PORCH + 3), (PORCH_X1, PORCH_YEND + 1, Z0 + 3), 2, 14, (0, 1, 0)))

# ---------------- exportación ----------------
def to_three(m):
    v = np.asarray(m.vertices)[:, [0, 2, 1]] / 100.0       # (x, z, y) en metros
    return trimesh.Trimesh(v, np.asarray(m.faces)[:, ::-1], process=False)
STYLE = {  # capa: (RGBA, metálico, rugosidad)  — paleta tomada de la foto de referencia
 'terreno': ((107, 84, 65, 255), 0, .95), 'cimientos': ((155, 154, 149, 255), 0, .9), 'muros_ext': ((243, 243, 239, 255), 0, .85),
 'revestimiento': ((246, 246, 242, 255), 0, .8), 'tabiques': ((233, 231, 224, 255), 0, .85), 'muros_estructura': ((170, 176, 182, 255), .55, .5),
 'frontones': ((243, 243, 239, 255), 0, .85), 'ventanas_marcos': ((185, 99, 26, 255), 0, .6), 'ventanas_vidrio': ((127, 151, 168, 115), 0, .1),
 'puertas': ((168, 90, 26, 255), 0, .6), 'estructura_techo': ((183, 189, 195, 255), .55, .5), 'cubierta': ((38, 39, 42, 255), 0, .9),
 'madera': ((185, 99, 26, 255), 0, .6), 'radier': ((176, 175, 170, 255), 0, .9), 'encofrado': ((217, 176, 115, 255), 0, .8)}
def styled(m, name):
    rgba, met, rough = STYLE[name]
    mat = trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=rgba, metallicFactor=met, roughnessFactor=rough,
                                              alphaMode='BLEND' if rgba[3] < 255 else 'OPAQUE', doubleSided=True)
    m.visual = trimesh.visual.TextureVisuals(material=mat); return m
scene = trimesh.Scene(); report = {}
for name, ms in layers.items():
    m = styled(to_three(trimesh.util.concatenate(ms)), name)
    assert m.volume > 0, f'{name}: orientación invertida'
    scene.add_geometry(m, node_name=name, geom_name=name)
    report[name] = dict(piezas=len(ms), vol_m3=round(float(m.volume), 2))
(OUT / 'casa.glb').write_bytes(scene.export(file_type='glb'))
scene.export(str(OUT / 'casa.obj'), include_color=True)

# ---------------- cotas para el visor ----------------
xs = [AX[k] for k in sorted(AX)]; ys = [AY[k] for k in 'ABCDEFG']
dims = {'ejes': [], 'alturas': [], 'vanos': [], 'ejes_x': [(f'{k}', AX[k]) for k in sorted(AX)], 'ejes_y': [(k, AY[k]) for k in 'ABCDEFG']}
for i in range(len(xs) - 1):
    dims['ejes'].append(dict(p0=[xs[i], 0, 0], p1=[xs[i + 1], 0, 0], off=[0, -150, 0], t=f'{xs[i+1]-xs[i]:.0f}'))
dims['ejes'].append(dict(p0=[0, 0, 0], p1=[1086, 0, 0], off=[0, -215, 0], t='1086'))
for i in range(len(ys) - 1):
    dims['ejes'].append(dict(p0=[0, ys[i], 0], p1=[0, ys[i + 1], 0], off=[-150, 0, 0], t=f'{ys[i+1]-ys[i]:.0f}'))
dims['ejes'].append(dict(p0=[0, 0, 0], p1=[0, 959, 0], off=[-215, 0, 0], t='959'))
dims['alturas'] += [
    dict(p0=[1086, 725, 0], p1=[1086, 725, H_WALL], off=[75, 0, 0], t=f'muros {H_WALL:.0f}'),
    dict(p0=[0, RIDGE_Y, H_WALL], p1=[0, RIDGE_Y, H_WALL + H_MAIN], off=[-110, 0, 0], t=f'cumbrera +{H_MAIN:.0f}  (total {H_WALL+H_MAIN:.0f})'),
    dict(p0=[0, Y_N, H_WALL], p1=[0, 0, H_WALL], off=[-85, 0, 0], t=f'alero {OVER:.0f}'),
    dict(p0=[0, Y_S, H_WALL], p1=[0, 725, H_WALL], off=[-85, 0, 0], t=f'alero {Y_S-725:.0f}'),
    dict(p0=[X_E, 0, 0], p1=[X_E, 0, -SLAB_T - 0], off=[40, 0, 0], t=f'radier {SLAB_T:.0f}'),
]
for o in placed:
    cx, cy = o['pos']; nx, ny = o['nrm']; top = o['sill'] + o['h']; d = T / 2 + 22
    txt = [f"{o['kind']}  {o['w']:.0f}x{o['h']:.0f}"] + ([f"antepecho {o['sill']:.0f}"] if o['kind'].startswith('V') and o['sill'] > 0 else [])
    dims['vanos'].append(dict(p=[cx + nx * d, cy + ny * d, top + 16], t=txt, ext=bool(o['ext'])))
# ---------------- recintos: medidas libres (entre caras de muro) ----------------
from scipy import ndimage
OX = OY = -20
G = np.zeros((1000, 1130), bool)                       # [y, x] a 1 cm
for r in [(0, 326, 0, 640), (326, 496, 0, 809), (496, 786, 0, 959), (786, 1086, 0, 725)]: G[r[2]-OY:r[3]-OY, r[0]-OX:r[1]-OX] = True
for wid, a_, b_, ext_, ops_ in WALLS:
    if a_[1] == b_[1]: G[int(a_[1] - T/2 - OY):int(np.ceil(a_[1] + T/2 - OY)), int(min(a_[0], b_[0]) - T/2 - OX):int(np.ceil(max(a_[0], b_[0]) + T/2 - OX))] = False
    else:              G[int(min(a_[1], b_[1]) - T/2 - OY):int(np.ceil(max(a_[1], b_[1]) + T/2 - OY)), int(a_[0] - T/2 - OX):int(np.ceil(a_[0] + T/2 - OX))] = False
G[306 - OY:426 - OY, 786 - OX - 1:786 - OX + 1] = False   # umbral virtual: separa el pasillo de la sala
lab, n = ndimage.label(G); NAMES = {}
def largest_rect(m, st=2):               # mayor rectángulo alineado a ejes dentro del recinto (resolución 2 cm)
    q = m[::st, ::st]; h = np.zeros(q.shape[1], int); best = (0, None)
    for j in range(q.shape[0]):
        h = np.where(q[j], h + 1, 0); stack = []
        for k in range(q.shape[1] + 1):
            cur = h[k] if k < q.shape[1] else 0; start = k
            while stack and stack[-1][1] >= cur:
                s0, hh = stack.pop(); a_ = hh * (k - s0)
                if a_ > best[0]: best = (a_, (s0, j - hh + 1, k, j + 1))
                start = s0
            stack.append((start, cur))
    x0_, y0_, x1_, y1_ = best[1]
    return [x0_ * st + OX, y0_ * st + OY, x1_ * st + OX, y1_ * st + OY]
regs = []
for i in range(1, n + 1):
    m = lab == i; area = int(m.sum())
    if area < 8000: continue
    yy, xx = np.nonzero(m); x0, x1, y0, y1 = xx.min() + OX, xx.max() + 1 + OX, yy.min() + OY, yy.max() + 1 + OY
    dist = ndimage.distance_transform_edt(m); cy_, cx_ = np.unravel_index(dist.argmax(), dist.shape)
    regs.append(dict(x0=int(x0), x1=int(x1), y0=int(y0), y1=int(y1), area=area, fill=area / ((x1 - x0) * (y1 - y0)), c=(int(cx_ + OX), int(cy_ + OY)), rect=largest_rect(m)))
def room_name(r):
    cx, cy = (r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2
    if r['area'] > 300000: return 'Sala-comedor y acceso'
    if r['x0'] < 330 and r['area'] > 100000: return 'Dormitorio 1'
    if r['x0'] < 330: return 'Baño 1'
    if r['y1'] <= 320: return 'Dormitorio 2'
    if r['y0'] > 420: return 'Dormitorio 3'
    return 'Pasillo' if r['x1'] < 890 else 'Baño 2'
dims['recintos'] = []
for r in sorted(regs, key=lambda r: (r['x0'] > 330, r['y0'], r['x0'])):
    w, l = r['x1'] - r['x0'], r['y1'] - r['y0']; L = r['fill'] < 0.96
    r['nombre'] = room_name(r); r['w'], r['l'] = w, l; r['m2'] = r['area'] / 1e4
    dims['recintos'].append(dict(nombre=r['nombre'], c=list(r['c']), w=w, l=l, m2=round(r['m2'], 2), L=bool(L), box=[r['x0'], r['y0'], r['x1'], r['y1']], rect=[int(v) for v in r['rect']]))
(OUT / 'dimensiones.json').write_text(json.dumps(dims))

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
c1 = float(np.hypot(RIDGE_Y - Y_N, H_MAIN)); c3 = float(np.hypot(WING_XC - WING_X0, H_MAIN))
check('Largo de cordón superior = cercha 1 (451) y cercha 3 (329) de L4', abs(c1 - 451) < 3 and abs(c3 - 329) < 3, f'cercha 1: {c1:.0f} cm, cercha 3: {c3:.0f} cm')
check('Valle de ala coincide con plano principal (vértice y base)', abs(S_WING*(280 - wv(600)) - hm(600)) < .01, 'verificado en y=600')
check('Luces de cerchas: 834 (cercha 1) y 560 (cercha 3)', abs((Y_S - Y_N) - 832) < 3 and abs((WING_X1 - WING_X0) - 560) < 1, f'{Y_S-Y_N:.0f} y {WING_X1-WING_X0:.0f} cm')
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
      f'| Alero | {OVER:.0f} cm | L4 |',
      f'| Cumbrera principal | y = {RIDGE_Y:.0f} cm, altura {H_MAIN:.0f} cm sobre el nivel de muros | L4 plano de techumbre y cerchas 1 y 3 |',
      f'| Pendientes | cuerpo principal {SLOPE*100:.0f} %, ala sur {S_WING*100:.0f} % | Derivadas de las cerchas (L4 rotula 33 %: se priorizó la geometría de las cerchas) |',
      '| Vanos (ancho x alto) | V1 121x130, V2 100x130, V3 60x50, V4 183x205 (desde piso); cabezal a 205 cm | L3 (el antepecho resulta 205 - alto) |',
      '| Puertas (alto x ancho) | P1 205x85, P2 205x70 | L2 y L3 |', '',
      '## Verificación', '', '| Prueba | Resultado | Detalle |', '|---|---|---|']
md += [f'| {n} | {"OK" if ok else "FALLA"} | {d} |' for n, ok, d in chk]
md += ['', '## Recintos (medidas libres entre caras de muro; nombres inferidos: los planos no los rotulan)', '', '| Recinto | Ancho x largo (cm) | Área (m2) | Forma |', '|---|---|---|---|'] + [f'| {r["nombre"]} | {(r["rect"][2]-r["rect"][0]) if r["L"] else r["w"]} x {(r["rect"][3]-r["rect"][1]) if r["L"] else r["l"]} | {r["m2"]:.2f} | {"en L: rectángulo principal (caja envolvente " + str(r["w"]) + " x " + str(r["l"]) + ")" if r["L"] else "rectangular"} |' for r in dims['recintos']] + ['', '## Capas', '', '| Capa | Piezas | Volumen m3 |', '|---|---|---|'] + [f'| {k} | {v["piezas"]} | {v["vol_m3"]} |' for k, v in report.items()]
(OUT / 'REQUISITOS.md').write_text('\n'.join(md) + '\n')
print('\n'.join(f'{"OK " if ok else "FALLA"} {n}: {d}' for n, ok, d in chk)); print(report)
if not all(ok for _, ok, _ in chk): sys.exit(1)
