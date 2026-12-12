# Append table-caption pseudo-blocks (first 2 lines of the table blocks) to src.json
import fitz, json, sys
d = fitz.open(sys.argv[1]); src = json.load(open('src.json'))
src = [i for i in src if not i['id'].endswith('cap')]
for pn, bn in ((1, 1), (6, 1), (9, 1)):
    b = d[pn].get_text('dict')['blocks'][bn]
    ls = b['lines'][:2]
    txt = ' '.join(s['text'] for l in ls for s in l['spans'] if 'LMRoman' not in s['font'])
    bb = fitz.Rect(ls[0]['bbox']) | fitz.Rect(ls[1]['bbox'])
    src.append({'id': f'{pn}:{bn}cap', 'page': pn, 'bbox': [bb.x0, bb.y0, 504.0, bb.y1], 'kind': 'caption',
                'size': 6.4, 'indent': False, 'color': '#000000',
                'lines': [[round(v, 2) for v in l['bbox']] for l in ls], 'src': [txt]})
    print(pn, txt)
json.dump(src, open('src.json', 'w'), ensure_ascii=False, indent=1)
