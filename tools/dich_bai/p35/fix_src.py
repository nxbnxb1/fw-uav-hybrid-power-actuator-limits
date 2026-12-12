"""Post-process src.json for paper 35: drop equation-brace lines from text blocks,
split two-column block 9:2, restructure bullet blocks 2:3/2:4."""
import json, sys, re, fitz
pdf, p = sys.argv[1], sys.argv[2]
doc = fitz.open(pdf)
items = json.load(open(p))
BR = set('⎧⎪⎨⎩{ ')
out = []
for it in items:
    i = it['id']
    pg, bi = map(int, i.split(':'))
    b = doc[pg].get_text('dict')['blocks'][bi]
    texts = [''.join(s['text'] for s in l['spans']) for l in b['lines']]
    if len(texts) == len(it['lines']):
        keep = [k for k, t in enumerate(texts) if not (set(t.strip()) <= BR or t.strip().startswith('{'))]
        if len(keep) < len(texts):
            it['lines'] = [it['lines'][k] for k in keep]
            ys = [l[3] for l in it['lines']]
            it['bbox'][3] = max(ys)
            last = it['src'][-1]
            last = re.sub(r'\s*[⎧⎪⎨\s]+$', '', last)
            last = re.sub(r'\s*\{.*$', '', last)
            it['src'][-1] = last
            print('trimmed', i, len(texts) - len(keep), 'lines')
    if i == '2:3':
        s = ' '.join(it['src'])
        a, b2 = s.split(' • ')
        it['src'] = [a, '• ' + b2]; it['bullet'] = True; it['indent'] = False
    if i == '2:4':
        s = ' '.join(it['src'])
        a, b2 = s.split(' • ')
        it['src'] = [a, '• ' + b2]; it['bullet'] = True; it['indent'] = False
    if i == '7:19' and len(it['src']) == 1:
        a, b2 = it['src'][0].split(' The determination', 1)
        it['src'] = [a, 'The determination' + b2]
    if i == '9:2':
        a = dict(it); c = dict(it)
        a['id'] = '9:2a'; a['lines'] = it['lines'][:2]; a['bbox'] = [38, 712, 291, 736]; a['src'] = [it['src'][0]]
        c['id'] = '9:2b'; c['lines'] = it['lines'][2:]; c['bbox'] = [307, 724, 560, 737]; c['src'] = [it['src'][1]]
        out += [a, c]; continue
    out.append(it)
# merge fragmented blocks 7:18..7:22 (same column) into one
grp = ['7:18', '7:19', '7:20', '7:21', '7:22']
gi = [k for k, x in enumerate(out) if x['id'] in grp]
if len(gi) == 5:
    g = [out[k] for k in gi]
    m = dict(g[0]); m['lines'] = sum((x['lines'] for x in g), [])
    m['bbox'] = [min(x['bbox'][0] for x in g), g[0]['bbox'][1], max(x['bbox'][2] for x in g), g[-1]['bbox'][3]]
    m['src'] = [g[0]['src'][0] + ' ' + g[1]['src'][0],
                ' '.join([g[1]['src'][1]] + [x['src'][0] for x in g[2:]])]
    m['indent'] = False
    out = out[:gi[0]] + [m] + out[gi[-1] + 1:]
    print('merged 7:18-7:22')
for x in out:
    if x['id'] in ('6:25', '6:31'):
        x['bbox'][2] = 380
    if x['id'] in ('7:24', '12:10'):
        x['bbox'][2] = 291
# table captions: allow full column width
for x in out:
    if x['id'] in ('7:30', '8:10', '8:13', '10:19', '11:5', '11:16'):
        x['bbox'][2] = x['bbox'][0] + 240
json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
print(len(out), 'items after fix')
