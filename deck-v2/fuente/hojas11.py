import json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams['font.family'] = ['Liberation Sans', 'DejaVu Sans']
P = json.load(open('presu11.json'))
f = lambda v: f"{v:,}".replace(',', '.')
HDR = (203/255, 218/255, 237/255); GRIS = (217/255, 217/255, 217/255); LIN = '#9a9a9a'
X = [0.3, 4.95, 5.7, 6.65, 7.7, 10.7]; AL = ['left', 'center', 'right', 'right', 'left']
def hoja(titulo, k, extra):
    fig = plt.figure(figsize=(11, 8.5)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 11); ax.set_ylim(8.5, 0); ax.axis('off')
    st = {'y': 0.6}; rh, fs = 0.36, 9.2
    def fila(cells, fc, bold):
        y = st['y']
        for i, t in enumerate(cells):
            xl, xr = X[i], X[i+1]; ax.add_patch(plt.Rectangle((xl, y), xr-xl, rh, fc=fc, ec=LIN, lw=.6))
            ax.text({'left': xl+0.08, 'center': (xl+xr)/2, 'right': xr-0.08}[AL[i]], y+rh/2, t, ha=AL[i], va='center', fontsize=fs, weight='bold' if bold else 'normal')
        st['y'] += rh
    ax.add_patch(plt.Rectangle((X[0], st['y']), X[-1]-X[0], rh+0.1, fc=HDR, ec=LIN, lw=.8))
    ax.text((X[0]+X[-1])/2, st['y']+(rh+0.1)/2, titulo, ha='center', va='center', fontsize=fs+3, weight='bold'); st['y'] += rh+0.1
    fila(('ÍTEM', 'CANT.', 'VR. UNITARIO', 'VALOR', 'FUENTE'), GRIS, True)
    for a, c, u, v, s in P[k]['items']: fila((a, c, f(u), f(v), s), 'w', False)
    fila(('SUBTOTAL MATERIALES', '', '', f(P[k]['materiales']), ''), GRIS, True)
    fila(('MANO DE OBRA (%d %% de materiales)' % P[k]['mo_pct'], '', '', f(P[k]['mo']), ''), 'w', False)
    for t, v in extra: fila((t, '', '', f(v), ''), 'w', False)
    fila(('TOTAL', '', '', f(P[k]['total']), ''), GRIS, True)
    return fig
f1 = hoja('DECK DE AVISTAMIENTO · CUADRO INTERNO V3 · DECK 2,00 × 2,50', 'base', [('VALOR ADICIONAL', P['base']['adicional'])])
f2 = hoja('DECK DE AVISTAMIENTO · CUADRO INTERNO · BARANDA', 'op1', [])
ax = f2.axes[0]; y = 5.6
ax.text(0.3, y, 'Deck sin baranda: %s   ·   Baranda: %s   ·   Deck con baranda: %s' % (f(P['base']['total']), f(P['op1']['total']), f(P['op1']['total_deck'])), fontsize=10.5, weight='bold')
ax.text(0.3, y+0.35, 'V3 (30-nov-2026), deck 2,00 × 2,50 con 6 pilotes: mano de obra con el mismo % del cuadro V2 y el mismo adicional. V2: deck 2.850.000, baranda 880.000.', fontsize=8.5, color='#333333')
ax.text(0.3, y+0.62, 'Precios con IVA. Los tornillos galvanizados llevan precio de referencia del irizado de Homecenter (no hay galvanizado en Gestión).', fontsize=8.5, color='#333333')
with PdfPages('/home/claude/out/Suesca deck cuadro interno V3.pdf') as pdf: pdf.savefig(f1); pdf.savefig(f2)
f1.savefig('/home/claude/out/Suesca deck cuadro interno V3.jpg', dpi=150, pil_kwargs={'quality': 90})
f2.savefig('/home/claude/out/Suesca deck cuadro interno V3_h2.jpg', dpi=150, pil_kwargs={'quality': 90})
