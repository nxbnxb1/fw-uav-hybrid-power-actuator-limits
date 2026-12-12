"""Replace text blocks of a PDF with translated HTML, keeping figures/tables/equations.
Usage: python render.py in.pdf src.json trans.json out.pdf
trans.json: {block_id: [html paragraph, ...]}  (missing ids keep the original text)
"""
import fitz, sys, json

FONTDIR = '/System/Library/Fonts/Supplemental'
CSS = """
@font-face {font-family: vt; src: url("Times New Roman.ttf");}
@font-face {font-family: vt; src: url("Times New Roman Bold.ttf"); font-weight: bold;}
@font-face {font-family: vt; src: url("Times New Roman Italic.ttf"); font-style: italic;}
@font-face {font-family: vt; src: url("Times New Roman Bold Italic.ttf"); font-weight: bold; font-style: italic;}
* {font-family: vt; margin: 0; padding: 0;}
body {font-size: %(size)spt; line-height: %(lh)s; text-align: %(align)s; color: %(color)s;}
p {margin: 0; text-indent: 0;}
p.ind {text-indent: 1.2em;}
sub, sup {font-size: 70%%;}
"""


def build_html(item, paras):
    kind = item['kind']
    out = []
    merged = []
    for p in paras:  # re-join paragraphs split inside an inline root
        if merged and merged[-1].rstrip().endswith('√('):
            merged[-1] = merged[-1].rstrip() + p
        else:
            merged.append(p)
    paras = merged
    for i, p in enumerate(paras):
        ind = (i > 0) or item['indent']
        if kind in ('heading', 'subheading', 'caption', 'title'):
            ind = False
        out.append(f'<p class="{"ind" if ind else ""}">{p}</p>')
    return ''.join(out)


def style(item):
    kind, size = item['kind'], item['size']
    st = _style(item); st['color'] = item.get('color', '#000000'); return st


def _style(item):
    kind, size = item['kind'], item['size']
    if kind == 'title':
        return dict(size=size + 3, lh=1.15, align='left')
    if kind == 'heading':
        return dict(size=size + (6 if size > 15 else 0.5), lh=1.15, align='left')
    if kind == 'subheading':
        return dict(size=size + 0.5, lh=1.2, align='left')
    if kind == 'caption':
        return dict(size=size + 0.5, lh=1.2, align='center' if item['center'] else 'left')
    return dict(size=size + 1.0, lh=1.32, align='justify')


def main():
    src, sj, tj, out = sys.argv[1:5]
    items = json.load(open(sj))
    trans = json.load(open(tj))
    doc = fitz.open(src)
    arch = fitz.Archive(FONTDIR)
    by_page = {}
    for it in items:
        if it['id'] in trans:
            by_page.setdefault(it['page'], []).append(it)
    report = []
    patches = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else []
    for pt in patches:
        page = doc[pt['page']]
        rr = fitz.Rect(pt['rect'])
        page.add_redact_annot(fitz.Rect(rr.x0, rr.y0 + 1, rr.x1, rr.y1 - 1), fill=None)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                              graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)
    for pno, its in by_page.items():
        page = doc[pno]
        for it in its:
            for lb in it['lines']:
                r = fitz.Rect(lb)
                r.y0 += 1; r.y1 -= 1  # avoid touching neighbouring lines
                page.add_redact_annot(r, fill=None)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                              graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)
        for it in its:
            r = fitz.Rect(it['bbox'])
            colw = r.width
            it['center'] = False
            if it['kind'] == 'caption' and len(it['lines']) == 1:
                it['center'] = True
                if r.x1 <= 300:
                    r.x0, r.x1 = 38, 292
                elif r.x0 >= 300:
                    r.x0, r.x1 = 307, 561
                else:
                    r.x0, r.x1 = 52, page.rect.width - 52
            if it['kind'] in ('heading', 'subheading'):
                r.x1 = max(r.x1, r.x0 + 239)  # full column width for short headings
            if it['kind'] in ('heading', 'subheading', 'caption', 'title'):
                r.y0 -= 1; r.y1 += 3
            elif r.height < 26:  # one- or two-line fragments: allow room for Vietnamese diacritics
                r.y0 -= 1; r.y1 += 3
            else:
                r.y1 += 1.5
            css = CSS % style(it)
            html = build_html(it, trans[it['id']])
            spare, scale = page.insert_htmlbox(r, html, css=css, archive=arch, scale_low=0)
            if scale < 0.999:
                report.append((it['id'], round(scale, 3)))
    if len(sys.argv) > 5:
        for pt in patches:
            page = doc[pt['page']]
            rr = fitz.Rect(pt['rect'])
            if pt.get('html'):
                css = CSS % dict(size=pt.get('size', 8.5), lh=1.2, align='left', color='#000000')
                box = fitz.Rect(rr.x0, rr.y0 - 1, rr.x0 + pt.get('w', rr.width), rr.y1 + 3)
                spare, scale = page.insert_htmlbox(box, pt['html'], css=css, archive=arch, scale_low=0)
                if scale < 0.999:
                    report.append(('patch' + str(pt['rect']), round(scale, 3)))
    doc.save(out, garbage=3, deflate=True)
    print('saved', out)
    if report:
        print('shrunk blocks (id, scale):', report)


if __name__ == '__main__':
    main()
