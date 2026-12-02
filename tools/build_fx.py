# Génère seqtrak/fx.js à partir des CSV de seqtrak-docs (Jaeger, licence MIT)
import csv, json, re, sys
src, out = sys.argv[1], sys.argv[2]
types = {}
for r in csv.DictReader(open(f'{src}/effect-types.csv')):
    types[(r['msb'] + r['lsb']).upper()] = r['type_name']
def rng(s):
    m = re.match(r'\(\s*(-?\d+)\s*[-–]\s*(-?\d+)\s*\)', s or '')
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)
prm = {'SM': {}, 'SEND': {}}
copy69 = []
for r in csv.DictReader(open(f'{src}/effect-parameters.csv')):
    blk = 'SEND' if r['block'].startswith('Send') else 'SM' if r['block'].startswith('Single / Master') else None
    if not blk: continue
    pn = r['parameter_number'].strip()
    if pn == '6 - 9':      # « mêmes paramètres que les lignes grisées de CROSS DELAY » (6 à 9), recopiés plus bas
        for t in [x.strip() for x in re.split(r'[,/]', r['effect_types'])]: copy69.append((blk, t))
        continue
    if not pn.isdigit(): continue
    n = int(pn); name = r['parameter'].strip()
    a, b = rng(r['value_range'])
    entry = None if name in ('---', '') else [name, r['display_range'].strip(), a, b, int(r['data_assign_table']) if r['data_assign_table'].strip().isdigit() else None]
    for t in [x.strip() for x in re.split(r'[,/]', r['effect_types'])]:
        lst = prm[blk].setdefault(t, [])
        while len(lst) < n: lst.append(None)
        lst[n-1] = entry
for blk, t in copy69:
    srcl = prm[blk].get('CROSS DELAY') or prm['SM']['CROSS DELAY']; lst = prm[blk].setdefault(t, [])
    while len(lst) < 9: lst.append(None)
    # lignes grisées de CROSS DELAY = ses paramètres d'EQ 13-16 (EQ Low Freq/Gain, EQ High Freq/Gain)
    for k in range(4):
        if lst[5+k] is None and 12+k < len(srcl): lst[5+k] = srcl[12+k]
tables = {}
for r in csv.DictReader(open(f'{src}/effect-data-assign-tables.csv')):
    if not (r['table'].isdigit() and r['data'].lstrip('-').isdigit()): continue
    t = int(r['table']); d = int(r['data']); lst = tables.setdefault(t, [])
    while len(lst) <= d: lst.append(None)
    lst[d] = r['value']
js = ("// Effets SEQTRAK : types, paramètres et tables de conversion.\n"
      "// Généré depuis seqtrak-docs (https://github.com/jaeggerr/seqtrak-docs, © Jaeger, licence MIT),\n"
      "// lui-même transcrit du « SEQTRAK Data List » de Yamaha.\n"
      "self.FX_TYPES = " + json.dumps(types, separators=(',',':')) + ";\n"
      "self.FX_PARAMS = " + json.dumps(prm, separators=(',',':'), ensure_ascii=False) + ";\n"
      "self.FX_TABLES = " + json.dumps(tables, separators=(',',':'), ensure_ascii=False) + ";\n")
open(out, 'w').write(js)
print(len(types), 'types ·', len(prm['SM']), '+', len(prm['SEND']), 'listes de paramètres ·', len(tables), 'tables ·', len(js.encode()), 'octets')
