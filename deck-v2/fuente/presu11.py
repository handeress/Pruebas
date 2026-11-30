"""Cuadro interno V3 (30-nov-2026) para la V2 del deck: 2,00 × 2,50, 6 pilotes, viga central con brazos.
Precios iguales a presu9 (Gestión de materiales, mejor precio, con IVA). Mano de obra con el mismo % del cuadro V2
(deck 48 %, baranda 65 %) y el mismo valor adicional del deck (411.000)."""
import json
r = lambda v: int(round(v/1000.0))*1000
V2 = json.load(open('presu10.json'))
base = [('Pilote eucalipto inmunizado Ø10 × 4,00 m (6 pilotes: 1,56 + 1,25 + 0,94 por pieza)', '2 und', 2, 86900, 'Homecenter · 29-nov-2026 (captura)'),
        ('Pino 4 × 8,5 × 3,00 m inmunizado (3 vigas, 6 viguetas, 18 brazos, 2 para listones de amarre, 1 de reserva)', '14 und', 14, 27900, 'Homecenter · 29-oct-2026 (web)'),
        ('Teca seca deck 8 × 1,8 cm × 2,50 m (por m²)', '5,5 m²', 5.5, 115000, 'Sandra Castro – Piso Teca · 24-sep-2026'),
        ('Inmunizante Stacon negro, galón', '2 gal', 2, 56900, 'Homecenter · 15-jul-2026'),
        ('Varilla roscada galvanizada ½" (set de 9 × 1 m)', '2 sets', 2, 81900, 'Homecenter · 29-oct-2026'),
        ('Tuerca hexagonal galvanizada ½"', '100 und', 100, 252, 'Mundial de Tornillos · ref. 29-nov'),
        ('Arandela plana galvanizada ½"', '100 und', 100, 199, 'Mundial de Tornillos · ref. 29-nov'),
        ('Tornillo galvanizado 8 × 1½" (paq. 100), teca por debajo', '3 paq', 3, 7900, 'Homecenter · 29-nov-2026 (web, ref. irizado)'),
        ('Tornillo galvanizado 10 × 2½" (paq. 100), listón a vigueta', '1 paq', 1, 12900, 'Homecenter · 29-nov-2026 (web, ref. irizado)')]
op1 = [('Pino 4 × 8,5 × 3,00 m inmunizado (7 pares de parales, 14 listones)', '8 und', 8, 27900, 'Homecenter · 29-oct-2026 (web)'),
       ('Teca seca 8 × 2 cm para pasamanos (4,2 m)', '0,55 m²', 0.55, 115000, 'Sandra Castro – Piso Teca · 24-sep-2026'),
       ('Varilla corrugada 12 mm × 6 m', '3 und', 3, 24500, 'Ferretería JA SAS · 25-nov-2026'),
       ('Varilla roscada galvanizada ½" (por metro)', '6 m', 6, 11246, 'Mundial de Tornillos · precio fijado'),
       ('Tuerca hexagonal galvanizada ½"', '50 und', 50, 252, 'Mundial de Tornillos · ref. 29-nov'),
       ('Arandela plana galvanizada ½"', '50 und', 50, 199, 'Mundial de Tornillos · ref. 29-nov'),
       ('Inmunizante Stacon negro, galón', '1 gal', 1, 56900, 'Homecenter · 15-jul-2026'),
       ('Tornillo galvanizado 10 × 2½" (paq. 100), pasamanos', '1 paq', 1, 12900, 'Homecenter · 29-nov-2026 (web, ref. irizado)')]
out = {}
for k, L, pct in (('base', base, V2['base']['mo_pct']), ('op1', op1, V2['op1']['mo_pct'])):
    rows = [(a, c, u, round(q*u), f) for a, c, q, u, f in L]
    mat = r(sum(x[3] for x in rows)); mo = r(mat*pct/100)
    out[k] = {'items': rows, 'materiales': mat, 'mo': mo, 'mo_pct': pct, 'total': mat+mo}
out['base']['adicional'] = V2['base']['adicional']; out['base']['total'] += out['base']['adicional']
out['op1']['total_deck'] = out['base']['total']+out['op1']['total']
CAT = {'Madera estructural': ('Pilote', 'Pino 4'), 'Tornillería galvanizada': ('Varilla roscada', 'Tuerca', 'Arandela', 'Tornillo'), 'Madera del deck': ('Teca',), 'Pintura de protección y varios': ('Stacon',)}
mat = {k: sum(x[3] for x in out['base']['items'] if any(w in x[0] for w in ws)) for k, ws in CAT.items()}
f = out['base']['total']/sum(mat.values()); por = {k: r(v*f) for k, v in mat.items()}
por['Madera estructural'] += out['base']['total']-sum(por.values())
out['portal'] = {'deck': por, 'total_deck': out['base']['total'], 'baranda': out['op1']['total'], 'total_baranda': out['op1']['total_deck']}
json.dump(out, open('presu11.json', 'w'), ensure_ascii=False, indent=1)
for k in ('base', 'op1'): print(k, out[k]['materiales'], out[k]['mo'], out[k]['total'])
print(out['portal']); print('V2:', V2['base']['materiales'], V2['op1']['materiales'])
