import re
s = open('extract.py').read()
# 1. block_html: heading-line and list-item splitting, pkinds
old = s[s.index('def block_html'):s.index('def dominant')]
new = '''def line_kind(spans, li, prev_kind, nlines, block_font):
    t = ''.join(x['text'] for x in spans).strip()
    vis = [x for x in spans if x['text'].strip()]
    if not vis or li == nlines - 1:
        return None
    if all('Corbel-Bold' in x['font'] for x in vis) and 'Corbel-Bold' not in (block_font or '') and vis[0]['size'] >= 9.5:
        return 'h1' if vis[0]['size'] >= 10.5 else 'h2'
    if all('MinionPro-It' in x['font'] for x in vis) and len(t) < 70 and (li == 0 or prev_kind) and not t.endswith('.'):
        return 'h3'
    return None


def block_html(b, nosplit=False):
    """Return list of paragraphs (HTML strings) + info."""
    paras = []
    pk = []
    cur = ''
    bx0 = b['bbox'][0]
    lines = b['lines']
    state = {}
    first_indent = None
    prev_kind = None
    bfont = dominant(b)[0]
    for li, l in enumerate(lines):
        spans = [s for s in l['spans'] if s['text']]
        if not spans:
            continue
        lx0 = spans[0]['bbox'][0]
        lk = line_kind(spans, li, prev_kind, len(lines), bfont)
        newrow = li == 0 or l['bbox'][1] > prev_y1 - 2
        if li > 0 and newrow:
            prev_y1 = l['bbox'][3]
        brk = (lx0 - bx0 > 6) or spans[0]['text'].startswith('\\t') or lk or prev_kind
        if li > 0 and newrow and not nosplit and brk and cur.strip():
            paras.append(cur.strip()); pk.append(prev_kind or 'p'); cur = ''
        if li == 0:
            first_indent = lx0 - bx0 > 6; prev_y1 = l['bbox'][3]
        maxsz = max(s['size'] for s in spans)
        base_y = max((s['origin'][1] for s in spans if abs(s['size'] - maxsz) < 0.3), default=spans[0]['origin'][1])
        for s in spans:
            t = map_span(s['font'], s['text'], state)
            t = html.escape(t, quote=False)
            if not t:
                continue
            f = s['font']
            if s['size'] < maxsz - 1.2 and maxsz >= 7:
                if s['origin'][1] < base_y - 0.8:
                    t = f'<sup>{t}</sup>'
                else:
                    t = f'<sub>{t}</sub>'
            if 'It' in f or (s['flags'] & 2):
                t = f'<i>{t}</i>'
            if ('HVY' in f or 'Bd' in f or 'Bold' in f) and 'LMMath' not in f and 'Corbel' not in f:
                t = f'<b>{t}</b>'
            cur += t
        if cur.endswith('-') and not cur.endswith(' -'):
            cur = cur[:-1] + '\\xad'
        else:
            cur += ' '
        prev_kind = lk
    if cur.strip():
        paras.append(cur.strip()); pk.append(prev_kind or 'p')
    out = []
    for p in paras:
        p = p.replace('\\xad', '')
        p = re.sub(r'</i><i>', '', p); p = re.sub(r'</b><b>', '', p)
        p = re.sub(r'</sub><sub>', '', p); p = re.sub(r'</sup><sup>', '', p)
        p = re.sub(r'\\s+', ' ', p)
        p = p.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ﬀ', 'ff')
        out.append(p)
    return out, first_indent, pk


'''
s = s.replace(old, new)
s = s.replace("paras, ind = block_html(b, nosplit=b['_merged'])", "paras, ind, pk = block_html(b, nosplit=b['_merged'])")
s = s.replace("'src': paras})", "'src': paras, 'pkinds': pk})")
# groups
s = s.replace("    items = []\n", "    groups = cfg.get('groups', {})\n    member = {m: g for g, ms in groups.items() for m in ms}\n    items = []\n")
s = s.replace("            b['_id'] = f'{pi}:{bi}'; b['_merged'] = False\n",
"""            b['_id'] = f'{pi}:{bi}'; b['_merged'] = False
            if b['_id'] in member:
                lead = next(x for x in raw if x['_id'] == member[b['_id']])
                lead['lines'] += b['lines']
                lead['bbox'] = tuple(fitz.Rect(lead['bbox']) | fitz.Rect(b['bbox']))
                continue
""")
open('extract.py', 'w').write(s)
