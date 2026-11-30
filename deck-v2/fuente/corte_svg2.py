"""V2: corte longitudinal por la línea de pilotes x = 0,05 (2,50 m), en SVG para la página."""
import json, numpy as np, sys
sys.argv = ['x']; import importlib.util
from malla import *
exec(open('generador2.py').read().split('# ---------------- parámetros')[0].replace("AQ+'modelo/deck.json'", "'/dev/null'"))
AQ = '/home/claude/deck-de-avistamiento/'
D = json.load(open(AQ+'modelo/deck.json')); Gm = D['grupos']
XS, Z0, Z1 = 0.05, -2.0, 4.3
W, Hh, k = 651, 376, 95.0
ox, oy = 30-Z0*k, 300
X = lambda z: ox+z*k; Y = lambda y: oy-(y-0.6)*k
pc = [(X(z), Y(H(XS, z))) for z in np.arange(Z0, Z1+1e-9, 0.05)]
out = ['<path d="M%.1f %.1f ' % (pc[0][0], Hh-4)+' '.join('L%.1f %.1f' % p for p in pc)+' L%.1f %.1f Z" fill="#E3EACF" stroke="none"/>' % (pc[-1][0], Hh-4),
       '<path d="'+'M'+' L'.join('%.1f %.1f' % p for p in pc)+'" fill="none" stroke="#595959" stroke-width="1.6"/>']
QUEMD = (98, 76, 60)
for kname in ('est', 'd1', 'teca'):
    gr = Grupo(Gm[kname]); T = gr.tris(); C = gr.c[::3]
    for tr, c in zip(T, C):
        xmin, xmax = tr[:, 0].min(), tr[:, 0].max()
        if not (xmin <= XS+0.05 and xmax >= XS-0.05): continue
        if tuple(c) == QUEMD and xmax-xmin > 0.2: continue
        if tr[:, 1].min() < -0.5: tr = tr.copy(); tr[:, 1] = np.maximum(tr[:, 1], -0.75)
        col = '#%02X%02X%02X' % tuple(int(v) for v in c)
        out.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s" stroke="%s" stroke-width="0.3"/>' % (X(tr[0, 2]), Y(tr[0, 1]), X(tr[1, 2]), Y(tr[1, 1]), X(tr[2, 2]), Y(tr[2, 1]), col, col))
def cota_v(z, y0, y1, txt, lado=1):
    x = X(z)
    out.append('<path d="M%.1f %.1f V%.1f" stroke="#424D22" stroke-width="0.8"/>' % (x, Y(y0), Y(y1)))
    for yy in (y0, y1): out.append('<path d="M%.1f %.1f h8" stroke="#424D22" stroke-width="0.8"/>' % (x-4, Y(yy)))
    out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#424D22" text-anchor="%s">%s</text>' % (x+lado*6, (Y(y0)+Y(y1))/2+4, 'start' if lado > 0 else 'end', txt))
f = lambda v: ('%.2f' % v).replace('.', ',')
cota_v(-0.12, H(XS, 0.28), 1.30, f(1.30-H(XS, 0.28)), -1)
cota_v(2.62, H(XS, 2.07), 1.30, f(1.30-H(XS, 2.07)), 1)
out.append('<path d="M%.1f %.1f H%.1f" stroke="#424D22" stroke-width="0.8"/>' % (X(0), Y(1.30)-22, X(2.5)))
for zz in (0, 2.5): out.append('<path d="M%.1f %.1f v8" stroke="#424D22" stroke-width="0.8"/>' % (X(zz), Y(1.30)-26))
out.append('<text x="%.1f" y="%.1f" font-size="12" fill="#424D22" text-anchor="middle">2,50</text>' % (X(1.25), Y(1.30)-27))
out.append('<text x="%.1f" y="%.1f" font-size="11" fill="#424D22" letter-spacing="1.5" text-anchor="middle">VOLADO</text>' % (X(0.0), Y(1.30)-50))
out.append('<text x="%.1f" y="%.1f" font-size="11" fill="#424D22" letter-spacing="1.5" text-anchor="middle">FRENTE DE ACCESO</text>' % (X(2.5), Y(1.30)-50))
svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Corte longitudinal del deck sobre la ladera">%s</svg>' % (W, Hh, ''.join(out))
s = open(AQ+'index.html').read()
a = s.index('<svg viewBox="0 0 651 376"'); z = s.index('</svg>', a)+6
s = s[:a]+svg+s[z:]
# planta 2,00 × 2,50 (y = 330 - z·112)
K = 112; x0p = 128
P = ['<svg viewBox="0 0 480 400" role="img" aria-label="Planta del deck de 2,00 por 2,50 metros"><rect x="%d" y="50" width="%d" height="%d" fill="#EFDCCD" stroke="#9C5A34" stroke-width="1.5"/>' % (x0p, 2.0*K, 2.5*K)]
paso = (2.0-0.08)/21
for i in range(21):
    xx = x0p+(i*paso+0.08+(paso-0.08)/2)*K
    P.append('<line x1="%.1f" y1="50" x2="%.1f" y2="330" stroke="#9C5A34" stroke-width="0.8" opacity=".55"/>' % (xx, xx))
for xm in (0.05, 1.95):
    for zm in (0.28, 1.175, 2.07):
        P.append('<circle cx="%.1f" cy="%.1f" r="7" fill="none" stroke="#595959" stroke-width="1.2" stroke-dasharray="3 2"/>' % (x0p+xm*K, 330-zm*K))
P.append('<path d="M%d 32H%d M%d 27v10 M%d 27v10" stroke="#595959" stroke-width="1"/><text x="240" y="25" font-size="15" text-anchor="middle" fill="#595959">2,00</text>' % (x0p, x0p+2*K, x0p, x0p+2*K))
P.append('<path d="M372 50V330 M367 50h10 M367 330h10" stroke="#595959" stroke-width="1"/><text x="378" y="195" font-size="15" fill="#595959">2,50</text>')
P.append('<text x="240" y="356" font-size="13" letter-spacing="2" text-anchor="middle" fill="#424D22">VOLADO</text><text x="240" y="10" font-size="13" letter-spacing="2" text-anchor="middle" fill="#424D22">FRENTE DE ACCESO</text></svg>')
a = s.index('<svg viewBox="0 0 480 400"'); z = s.index('</svg>', a)+6
s = s[:a]+''.join(P)+s[z:]
open(AQ+'index.html', 'w').write(s); print('ok')
