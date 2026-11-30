"""Generador V2 (30-nov-2026): deck 2,00 × 2,50 con 6 pilotes (2 líneas × 3), viga central sobre brazos transversales.
Coordenadas V2 (m): x a lo ancho (0..2,00), z desde el volado (0..2,50); terreno = H(x+0,25, z-0,50) del modelo V1, y arriba; piso (teca) a 1,30.
Cota = y + 2830,80. Terreno natural en datos/HC.npy (grilla 0,05 m, ya con el deck corrido 0,50 m ladera arriba)."""
import json, math, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from malla import *
AQ = '/home/claude/deck-de-avistamiento/'
HN = np.load(AQ+'fuente/datos/HC.npy')[0]; GR = json.load(open(AQ+'fuente/datos/HCgrid.json')); DD = GR['dd']
OFF = 2830.80
def H(x, z):
    fi = min(max((x-GR['xs0'])/DD, 0), HN.shape[1]-1.0001); fj = min(max((z-GR['zs0'])/DD, 0), HN.shape[0]-1.0001); i, j = int(fi), int(fj); u, w = fi-i, fj-j
    return (1-u)*(1-w)*HN[j, i]+u*(1-w)*HN[j, i+1]+(1-u)*w*HN[j+1, i]+u*w*HN[j+1, i+1]
# ---------------- V2: terreno trasladado (deck centrado en el ancho anterior, frente de acceso en el mismo sitio)
H1 = H
def H(x, z): return H1(x+0.25, z-0.50)
# ---------------- parámetros
PISO, TE = 1.30, 0.02
VG0, VG1 = 1.20, 1.28            # viguetas 4x8
VB, VT = 1.14, 1.22              # vigas 4x8
AN, LA = 2.00, 2.50
YC = [0.02+i*(LA-0.04)/5 for i in range(6)]
FR = [(0.05, 1), (1.95, -1)]     # dos líneas de pilotes
XC = 1.00                        # viga central (sin pilotes, sobre brazos)
ZL, ZM, ZH = 0.28, 1.175, 2.07   # filas: volado, intermedia, frente de acceso
FILAS = (ZL, ZM, ZH)
RP, EMP = 0.05, 0.60
LUZ_D = 0.05
ANG = 45
MAXR = 0.34                      # alcance horizontal máximo de los brazos a 45°
QUEM, QUEMD, QUEMT, EUCA, ACERO, TECA, PINOB, HIERRO = (86, 66, 52), (98, 76, 60), (110, 88, 70), (96, 88, 78), (110, 116, 124), (156, 90, 52), (226, 196, 140), (90, 84, 80)
G = {k: Grupo() for k in ('est', 'lin', 'teca', 'linT', 'd1', 'linD1', 'bar1', 'linB1')}
xv = lambda x0, s: x0 if s > 0 else x0-0.04
xd = lambda x0, s: x0-0.04 if s > 0 else x0
def cyl(g, x, z, y0, y1, r, col, med=0, n=14):
    a0, a1 = (0, 2*math.pi) if not med else ((-math.pi/2, math.pi/2) if med > 0 else (math.pi/2, 3*math.pi/2))
    A = np.linspace(a0, a1, n+1); P = [(x+r*math.cos(a), z+r*math.sin(a)) for a in A]
    for (xa, za), (xb, zb) in zip(P[:-1], P[1:]):
        g.quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), col)
        g.tri((x, y1, z), (xa, y1, za), (xb, y1, zb), col); g.tri((x, y0, z), (xb, y0, zb), (xa, y0, za), col)
    if med:
        (xa, za), (xb, zb) = P[0], P[-1]; g.quad((xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za), col)
def caja(g, l, x0, x1, y0, y1, z0, z1, col): g.caja(caja_ejes(x0, x1, y0, y1, z0, z1), col, l)
def perno_x(g, xa, xb, y, z): g.caja(caja_ejes(xa, xb, y-0.006, y+0.006, z-0.006, z+0.006), ACERO)
def perno_z(g, x, y, za, zb): g.caja(caja_ejes(x-0.006, x+0.006, y-0.006, y+0.006, za, zb), ACERO)
def libre(pts, h=0.08):
    """pts: función t -> (x, y, z) del eje; revisa el canto inferior"""
    return min(p[1]-h/2-H(p[0], p[2]) for p in (pts(t) for t in np.linspace(0, 1, 25)))
def diag(x0, s, A_z, B, ang=None, g=None, l=None, xplano=None):
    """brazo longitudinal (plano z-y) desde el pilote; el pie sube hasta tener LUZ_D; con ang la cabeza se acerca"""
    xa = xd(x0, s) if xplano is None else xplano
    y = H(xa+0.02, A_z)+0.06
    if ang: y = max(y, B[1]-MAXR*math.tan(math.radians(ang)))
    def cab(y):
        if not ang: return B
        sg = 1 if B[0] > A_z else -1; return (A_z+sg*(B[1]-y)/math.tan(math.radians(ang)), B[1])
    while y < B[1]-0.10:
        Bc = cab(y)
        if libre(lambda t: (xa+0.02, y+(Bc[1]-y)*t, A_z+(Bc[0]-A_z)*t)) >= LUZ_D: break
        y += 0.01
    Bc = cab(y); g = g or G['est']; l = l or G['lin']
    A3, B3 = np.array([xa+0.02, y, A_z]), np.array([xa+0.02, Bc[1], Bc[0]])
    g.caja(barra(A3, B3, 0.04, 0.08, up=(0, 0, 1)), QUEMD, l)
    dd = (B3-A3)/np.linalg.norm(B3-A3)
    for P in (A3+dd*0.06, B3-dd*0.05): perno_x(g, xa-0.06, xa+0.10, P[1], P[2])
    return round(y, 3), round(float(np.linalg.norm(B3-A3)), 3), round(math.degrees(math.atan2(abs(Bc[1]-y), abs(Bc[0]-A_z))), 1), round(Bc[0], 3)
def diag_t(zp, Ax, Bx):
    """brazo transversal (plano x-y, en z = zp..zp+0,04) desde la cara del pilote hasta la viga central"""
    By = VB-0.005; y = H(Ax, zp+0.02)+0.06
    while y < By-0.06 and libre(lambda t: (Ax+(Bx-Ax)*t, y+(By-y)*t, zp+0.02)) < LUZ_D: y += 0.01
    A3, B3 = np.array([Ax, y, zp+0.02]), np.array([Bx, By, zp+0.02])
    G['est'].caja(barra(A3, B3, 0.04, 0.08, up=(1, 0, 0)), QUEMD, G['lin'])
    dd = (B3-A3)/np.linalg.norm(B3-A3)
    for P in (A3+dd*0.06, B3-dd*0.05): perno_z(G['est'], P[0], P[1], zp-0.06, zp+0.10)
    return round(y, 3), round(float(np.linalg.norm(B3-A3)), 3), round(math.degrees(math.atan2(By-y, abs(Bx-Ax))), 1), round(libre(lambda t: (Ax+(Bx-Ax)*t, y+(By-y)*t, zp+0.02)), 3)
INF = {'diagonales': {}, 'pilotes': {}, 'transversales': {}}
NOM = {ZL: 'volado', ZM: 'medio', ZH: 'frente'}
# ---------------- pilotes, vigas y brazos longitudinales
for x0, s in FR:
    for zr in FILAS:
        t = H(x0, zr); yb = t-EMP
        cyl(G['est'], x0, zr, yb, VB, RP, EUCA)
        cyl(G['est'], x0, zr, VB, VT, RP, EUCA, med=-s)
        perno_x(G['est'], x0-0.07, x0+0.07, 1.18, zr-0.025); perno_x(G['est'], x0-0.07, x0+0.07, 1.18, zr+0.025)
        INF['pilotes']['%s_%.2f' % (NOM[zr], x0)] = {'terreno': round(t, 3), 'libre': round(VT-t, 3), 'total': round(VT-t+EMP, 3), 'piso_sobre_terreno': round(PISO-t, 3)}
    caja(G['est'], G['lin'], xv(x0, s), xv(x0, s)+0.04, VB, VT, 0, LA, QUEM)
    INF['diagonales']['D1_%.2f' % x0] = diag(x0, s, ZL-RP, (0.04, 1.17), g=G['d1'], l=G['linD1'])      # al borde del volado (sin baranda)
    INF['diagonales']['volado+_%.2f' % x0] = diag(x0, s, ZL+RP, (ZM-0.10, 1.17), ang=ANG)
    INF['diagonales']['medio-_%.2f' % x0] = diag(x0, s, ZM-RP, (ZL+0.10, 1.17), ang=ANG)
    INF['diagonales']['medio+_%.2f' % x0] = diag(x0, s, ZM+RP, (ZH-0.10, 1.17), ang=ANG)
    INF['diagonales']['frente-_%.2f' % x0] = diag(x0, s, ZH-RP, (ZM+0.10, 1.17), ang=ANG)
    INF['diagonales']['frente+_%.2f' % x0] = diag(x0, s, ZH+RP, (LA-0.06, 1.17), ang=ANG)
# ---------------- viga central y brazos transversales (V hacia el centro en cada fila)
caja(G['est'], G['lin'], XC-0.02, XC+0.02, VB, VT, 0, LA, QUEM)
for zr in FILAS:
    INF['transversales']['%s_izq' % NOM[zr]] = diag_t(zr+RP, 0.05+RP, XC-0.02)
    INF['transversales']['%s_der' % NOM[zr]] = diag_t(zr+RP, 1.95-RP, XC+0.02)
# ---------------- viguetas, listones de amarre, teca
for yc in YC:
    caja(G['est'], G['lin'], 0, AN, VG0, VG1, yc-0.02, yc+0.02, QUEM)
    z0 = yc+0.02 if yc < 0.1 else yc-0.06
    caja(G['est'], G['lin'], 0, AN, 1.248, 1.278, z0, z0+0.04, QUEMT)
NT = 22; paso = (AN-0.08)/(NT-1)
for i in range(NT):
    x0 = i*paso; caja(G['teca'], G['linT'], x0, x0+0.08, VG1, PISO, 0, LA, TECA)
# ---------------- baranda: volado (z = 0) y lateral x = 0; en x = 2,00 solo el par de la esquina
b, lb = G['bar1'], G['linB1']
TOPL, PT = 2.25, 2.15
HV = [PISO+(PT-0.08-PISO)*k/3 for k in (1, 2)]
for x0, s in FR:
    v = xv(x0, s)
    caja(b, lb, v, v+0.04, VB, VT, -0.08, 0, QUEM)
    INF['diagonales']['D1bar_%.2f' % x0] = diag(x0, s, ZL-RP, (-0.04, 1.06), g=b, l=lb, xplano=v)
    arr = 1.06-0.13
    for xa_ in (v-0.04, v+0.04): caja(b, lb, xa_, xa_+0.04, arr, TOPL, -0.08, 0, PINOB)
    for y in (VB+0.025, VT-0.025): perno_x(b, v-0.05, v+0.09, y, -0.04)
v = XC-0.02                                              # par en la punta de la viga central (sin brazo)
caja(b, lb, v, v+0.04, VB, VT, -0.08, 0, QUEM)
for xa_ in (v-0.04, v+0.04): caja(b, lb, xa_, xa_+0.04, 0.93, TOPL, -0.08, 0, PINOB)
for y in (VB+0.025, VT-0.025): perno_x(b, v-0.05, v+0.09, y, -0.04)
for xe in (0.0, AN):
    x0 = 0.05 if xe == 0 else 1.95
    xa, xb = (xe-0.08, xe) if xe == 0 else (xe, xe+0.08)
    for zr in (FILAS if xe == 0 else (ZL,)):
        t = H(x0, zr); a = min(t+0.75*(VT-t), VT-0.25)
        for za in (zr-0.06, zr+0.02): caja(b, lb, xa, xb, a, TOPL, za, za+0.04, PINOB)
        caja(b, lb, xa, xb, a, a+0.17, zr-0.02, zr+0.02, PINOB)
        for h in (a+0.05, a+0.12, a+0.19): perno_x(b, min(xa, x0)-0.01, max(xb, x0)+0.01, h, zr)
        INF.setdefault('arranque_lat', {})['%.2f_%.2f' % (x0, zr)] = round(a, 3)
caja(b, lb, 0.0, 0.02, PT-0.08, PT, 0.02, ZH+0.06, TECA)
for h in HV: b.caja(barra((-0.04, h, 0.0), (-0.04, h, ZH+0.06), 0.012, 0.012), HIERRO)
caja(b, lb, 0.0, AN, PT-0.08, PT, 0.0, 0.02, TECA)
for h in HV: b.caja(barra((-0.06, h, -0.04), (AN+0.06, h, -0.04), 0.012, 0.012), HIERRO)
# ---------------- terreno natural (sin recortes)
XS = np.arange(-2.5, 4.5+1e-9, 0.10); ZS = np.arange(-2.5, 5.0+1e-9, 0.10)
HG = np.array([[H(x, z) for x in XS] for z in ZS])
old = json.load(open(AQ+'fuente/datos/deck_28nov.json'))['grupos']
Lo = Grupo(old['lindero']).l.copy(); Lo[:, 0] -= 0.25
A, B = Lo[0], Lo[-1]
lado = lambda x, z: np.sign((B[0]-A[0])*(z-A[2])-(B[2]-A[2])*(x-A[0])); dentro = lado(1.0, 1.25)
tg = Grupo(); TER, RES, SUE = (201, 206, 184), (178, 190, 160), (150, 128, 100)
P = lambda i, j: (XS[i], HG[j, i], ZS[j])
for j in range(len(ZS)-1):
    for i in range(len(XS)-1):
        col = RES if lado((XS[i]+XS[i+1])/2, (ZS[j]+ZS[j+1])/2) != dentro else TER
        tg.quad(P(i, j), P(i, j+1), P(i+1, j+1), P(i+1, j), col)
base = HG.min()-0.6; ni, nj = len(XS)-1, len(ZS)-1
def pared(seq):
    for (xa, ha, za), (xb, hb, zb) in zip(seq[:-1], seq[1:]):
        tg.quad((xa, base, za), (xb, base, zb), (xb, hb, zb), (xa, ha, za), SUE); G['lin'].linea((xa, ha, za), (xb, hb, zb))
pared([P(i, 0) for i in range(ni+1)]); pared([P(i, nj) for i in range(ni+1)][::-1]); pared([P(0, j) for j in range(nj+1)][::-1]); pared([P(ni, j) for j in range(nj+1)])
for (i, j) in ((0, 0), (ni, 0), (0, nj), (ni, nj)): x, h, z = P(i, j); G['lin'].linea((x, base, z), (x, h, z))
c1, c2 = Grupo(), Grupo()
cs = plt.contour(XS, ZS, HG+OFF, levels=np.arange(2820, 2840, 0.5))
for lev, segs in zip(cs.levels, cs.allsegs):
    g = c2 if abs(lev-round(lev/2)*2) < 1e-6 else c1
    for sg in segs:
        for (xa, za), (xb, zb) in zip(sg[:-1], sg[1:]): g.linea((xa, lev-OFF+0.02, za), (xb, lev-OFF+0.02, zb))
ln = Grupo()
for a, c in Lo.reshape(-1, 2, 3):
    if all(-2.5 <= p[0] <= 4.5 and -2.5 <= p[2] <= 5.0 for p in (a, c)): ln.linea((a[0], H(a[0], a[2])+0.03, a[2]), (c[0], H(c[0], c[2])+0.03, c[2]))
# ---------------- salida
grupos = {'est': G['est'].a_json(), 'lin': G['lin'].a_json('l'), 'teca': G['teca'].a_json(), 'linT': G['linT'].a_json('l'),
          'terreno': tg.a_json(), 'curvas': c1.a_json('l'), 'curvas10': c2.a_json('l'), 'lindero': ln.a_json('l'),
          'bar1': G['bar1'].a_json(), 'linB1': G['linB1'].a_json('l'), 'd1': G['d1'].a_json(), 'linD1': G['linD1'].a_json('l')}
json.dump({'centro': [1.0, 0.75, 1.25], 'cota_piso': 2832.10, 'grupos': grupos}, open(AQ+'modelo/deck.json', 'w'), separators=(',', ':'))
json.dump(INF, open(AQ+'fuente/datos/info_v2.json', 'w'), indent=1, default=float)
for k, v in INF['diagonales'].items(): print(k, [round(float(x), 3) for x in v])
for k, v in INF['pilotes'].items(): print(k, v)
print(INF['transversales']); print(INF.get('arranque_lat'))
