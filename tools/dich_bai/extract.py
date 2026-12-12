"""Extract translatable text blocks from an Elsevier PDF into JSON (HTML with inline math).
Usage: python extract.py in.pdf out.json [skip_ids...]
"""
import fitz, sys, json, re, html
from collections import Counter

# Elsevier "Adv" symbol-font character maps
FONTMAP = {
    'AdvP4C4E74': {'¼': '=', 'þ': '+', '\x03': '−', 'ð': '(', 'Þ': ')', '\x01': '•', '\x04': '·',
                   '\x05': '≤', '\x06': '[', '\x07': ']', '½': '[', '\x02': '±'},
    'AdvP4721B4': {'a': 'α', 'c': 'χ', 'g': 'γ', 'h': 'η', 'j': 'ψ', 'l': 'λ', 'p': 'π', 'q': 'θ',
                   'b': 'β', 'd': 'δ', 'e': 'ε', 'r': 'ρ', 's': 'σ', 'u': 'ω', 'w': 'ω', 'm': 'μ', 'f': 'φ', 't': 'τ', 'x': 'ξ', 'n': 'ν', 'k': 'κ', 'z': 'ζ', 'o': 'o'},
    'AdvPS4721B4': {'4': 'φ', 'e': 'ε', 'r': 'ρ', 'u': 'ω', 'a': 'α', 'g': 'γ', 'c': 'χ', 'h': 'η', 'l': 'λ', 'p': 'π', 'q': 'θ', 's': 'σ', 't': 'τ', 'm': 'μ', 'j': 'ψ'},
    'AdvP4C4E46': {'\x02': '(', '\x03': ')', '\x08': '‖', '\t': '[', '\n': ']', '\x0b': '(', '\x0c': ')',
                   '\x04': '[', '\x06': '[', '\x07': ']', '8': '{', 'ﬃ': ''},
    'AdvP4C4E51': {':': '.', ';': ',', '=': '/'},
    'AdvP3F4C13': {'D': 'Δ', 'U': 'Ω', 'G': 'Γ', 'S': 'Σ', 'F': 'Φ', 'P': 'Π', 'Q': 'Θ', 'L': 'Λ', 'J': 'Ψ'},
    'AdvPS3F4C13': {'D': 'Δ', 'U': 'Ω', 'G': 'Γ', 'S': 'Σ', 'F': 'Φ'},
    'AdvPS3FDD77': {',': '′', 's': '≠', '2': '∈'},
    'AdvPS44A44B': {'e': '–'},
    'AdvP4C4E59': {'~': '~'},
}
# private-use glyphs seen in STIX math fonts (papers 20, 21, 22)
PUA = {'\ue232': 'ℱ', '\ue237': '𝒦', '\ue242': '𝒱', '\ue247': '𝓐'}
GENERIC = {'¼': '=', 'þ': '+', 'ð': '(', 'Þ': ')', '\x03': '−', '\x01': '•'}


def map_span(font, text, state):
    base = font.split('+')[0]
    m = FONTMAP.get(base)
    out = []
    for ch in text:
        if base == 'AdvP4C4E59' and ch == '_':
            state['dot'] = True; continue
        if base == 'AdvP4C4E46' and ch == 'ﬃ':
            if not state.get('sqrt'):
                state['sqrt'] = True; out.append('√(')
            continue
        if base == 'AdvP4C4E46' and ch == 'p' and state.get('sqrt'):
            state['sqrt'] = False; out.append(')'); continue
        if m is not None:
            c = m.get(ch, ch)
        else:
            c = GENERIC.get(ch, ch) if not ch.isprintable() or ch in '¼þðÞ' else ch
        if c in ('\x04',):
            c = '·'
        if state.get('dot') and c.strip():
            c = c + '̇'; state['dot'] = False
        out.append(c)
    return ''.join(out)


def block_html(b, nosplit=False):
    """Return list of paragraphs (HTML strings) + info."""
    paras = []
    cur = ''
    bx0 = b['bbox'][0]
    lines = b['lines']
    state = {}
    first_indent = None
    for li, l in enumerate(lines):
        spans = [s for s in l['spans'] if s['text']]
        if not spans:
            continue
        lx0 = spans[0]['bbox'][0]
        # paragraph break: line indented relative to block left edge (and not first line)
        newrow = li == 0 or l['bbox'][1] > prev_y1 - 2
        if li > 0 and newrow:
            prev_y1 = l['bbox'][3]
        if li > 0 and newrow and not nosplit and lx0 - bx0 > 6 and cur.strip():
            paras.append(cur.strip()); cur = ''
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
            if 'HVY' in f or 'Bd' in f:
                t = f'<b>{t}</b>'
            cur += t
        # join lines: dehyphenate
        if cur.endswith('-') and not cur.endswith(' -'):
            cur = cur[:-1] + '­'  # soft marker, removed below
        else:
            cur += ' '
    if cur.strip():
        paras.append(cur.strip())
    out = []
    for p in paras:
        p = p.replace('­', '')
        p = re.sub(r'</i><i>', '', p); p = re.sub(r'</b><b>', '', p)
        p = re.sub(r'</sub><sub>', '', p); p = re.sub(r'</sup><sup>', '', p)
        p = re.sub(r'\s+', ' ', p)
        p = p.replace('ﬃ', 'ffi').replace('ﬄ', 'ffl').replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ﬀ', 'ff')
        for k, v in PUA.items():
            p = p.replace(k, v)
        out.append(p)
    return out, first_indent


def clean_block(b):
    """Drop whitespace-only spans. Some PDFs draw every word space in another font/size
    (Helvetica 10pt, LMRoman 10pt, GlyphLessFont), which otherwise breaks sub/sup and font detection."""
    if b['type'] != 0:
        return b
    for l in b['lines']:
        sp = []
        for s in l['spans']:
            if not s['text'].strip():
                if sp and not sp[-1]['text'].endswith(' '):
                    sp[-1]['text'] += ' '
                continue
            sp.append(s)
        l['spans'] = sp
        if sp:
            l['bbox'] = tuple(_union([s['bbox'] for s in sp]))
    b['lines'] = [l for l in b['lines'] if l['spans']]
    if b['lines']:
        b['bbox'] = tuple(_union([l['bbox'] for l in b['lines']]))
    return b


def _union(rects):
    r = fitz.Rect(rects[0])
    for x in rects[1:]:
        r |= fitz.Rect(x)
    return r


BRACE_ONLY = re.compile(r'[\s\u239b-\u23ad{}\[\]()|]')


def dominant(b):
    c = Counter()
    for l in b['lines']:
        for s in l['spans']:
            c[(s['font'], round(s['size'], 1))] += len(s['text'])
    return c.most_common(1)[0][0] if c else (None, 0)


def plain(b):
    return ' '.join(s['text'] for l in b['lines'] for s in l['spans'])


BOLD = re.compile(r'Bold|HVY|Bd|Black|Semibold|Heavy|Medi|\.B$|-B$', re.I)


def is_bold(b):
    c = Counter()
    for l in b['lines']:
        for s in l['spans']:
            c[bool(BOLD.search(s['font']) or (s['flags'] & 16))] += len(s['text'].strip())
    return c[True] > c[False]


def main():
    """python extract.py in.pdf out.json [config.json | skip ids...]
    config.json keys (all optional):
      skip: [ids]            blocks never translated (tables, equations, refs, front matter...)
      force: {id: kind}      force a kind (para/heading/subheading/caption/title)
      body_sizes: [sizes]    font sizes counted as body text (default: auto)
      merge_sizes: [sizes]   sizes whose one-line blocks get merged into paragraphs (default [7.5])
      skip_fonts: [substr]   fonts never translated (running headers etc.)
      min_words: 3
      lines: {id: [line indices]}  keep only these lines of a block (when a text block also holds
                             an equation; the other lines stay untouched in the PDF)
    Lines made only of brace/bracket glyphs (big equation braces) are always dropped from text blocks.
    """
    src, out = sys.argv[1], sys.argv[2]
    cfg = {}
    if len(sys.argv) > 3 and sys.argv[3].endswith('.json'):
        cfg = json.load(open(sys.argv[3]))
    else:
        cfg['skip'] = sys.argv[3:]
    skip = set(cfg.get('skip', []))
    force = cfg.get('force', {})
    merge_sizes = set(cfg.get('merge_sizes', [7.5]))
    skip_fonts = cfg.get('skip_fonts', ['LtSc', 'RmSc'])
    min_words = cfg.get('min_words', 3)
    d = fitz.open(src)
    sc = Counter()
    for p in d:
        for b in [clean_block(x) for x in p.get_text('dict')['blocks']]:
            for l in b.get('lines', []):
                for s in l['spans']:
                    sc[round(s['size'], 1)] += len(s['text'])
    body = sc.most_common(1)[0][0]
    body_sizes = set(cfg.get('body_sizes', [body] + [z for z, _ in sc.most_common(4)[1:] if 0 < body - z <= 1.7]))
    items = []
    for pi, p in enumerate(d):
        raw = []
        for bi, b in enumerate([clean_block(x) for x in p.get_text('dict')['blocks']]):
            if b['type'] != 0 or f'{pi}:{bi}' in skip or not b['lines']:
                continue
            b['_id'] = f'{pi}:{bi}'; b['_merged'] = False
            lines = b['lines']
            if b['_id'] in cfg.get('lines', {}):
                lines = [lines[k] for k in cfg['lines'][b['_id']]]
            if len(lines) > 1:
                lines = [l for l in lines if BRACE_ONLY.sub('', ''.join(s['text'] for s in l['spans']))] or lines
            if lines is not b['lines']:
                b['lines'] = lines
                b['bbox'] = tuple(_union([l['bbox'] for l in lines]))
            fnt, sz = dominant(b)
            prev = raw[-1] if raw else None
            if (prev is not None and sz in merge_sizes and dominant(prev)[1] == sz and (b['bbox'][3] - b['bbox'][1]) < 10
                    and abs(prev['bbox'][0] - b['bbox'][0]) < 8
                    and 0 <= b['bbox'][1] - prev['bbox'][3] < 5 and not plain(b).lstrip().startswith('\x01')
                    and b['_id'] not in force and prev['_id'] not in force):
                prev['lines'] += b['lines']; prev['_merged'] = True
                prev['bbox'] = tuple(fitz.Rect(prev['bbox']) | fitz.Rect(b['bbox']))
                continue
            raw.append(b)
        for b in raw:
            bid = b['_id']
            font, size = dominant(b)
            txt = plain(b)
            words = re.findall(r'[A-Za-z]{3,}', txt)
            if font is None or (any(f in font for f in skip_fonts) and bid not in force):
                continue
            bold = is_bold(b)
            kind = force.get(bid)
            if kind:
                pass
            elif size >= body + 5 and bold:
                kind = 'title'
            elif re.match(r'\s*(Fig\.|Figure|FIGURE|Fig|Table|TABLE|Scheme)\s*\.?\s*\d', txt) and size <= body + 0.6 \
                    and (size < body or BOLD.search(b['lines'][0]['spans'][0]['font']) or len(txt) < 250):
                kind = 'caption'
            elif bold and len(txt) < 200 and size >= body - 0.6:
                kind = 'heading' if size >= body + 0.9 or (not re.search(r'[a-z]', txt[:3]) and size >= body) else 'subheading'
            elif size in body_sizes and len(words) >= min_words:
                kind = 'para'
            if not kind:
                continue
            paras, ind = block_html(b, nosplit=b['_merged'])
            items.append({'id': bid, 'page': pi, 'bbox': [round(v, 2) for v in b['bbox']],
                          'kind': kind, 'size': size, 'indent': bool(ind),
                          'color': '#%06x' % Counter({s['color']: 0 for l in b['lines'] for s in l['spans']} | Counter(
                              [s['color'] for l in b['lines'] for s in l['spans'] for _ in s['text']])).most_common(1)[0][0],
                          'lines': [[round(v, 2) for v in l['bbox']] for l in b['lines']],
                          'src': paras})
    json.dump(items, open(out, 'w'), ensure_ascii=False, indent=1)
    print(len(items), 'blocks;', sum(len(' '.join(i['src'])) for i in items), 'chars; body size', body, 'body_sizes', sorted(body_sizes))


if __name__ == '__main__':
    main()
