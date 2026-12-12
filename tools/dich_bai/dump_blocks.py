import fitz, sys, json
from collections import Counter
d=fitz.open(sys.argv[1])
for pi,p in enumerate(d):
    imgs=[p.get_image_bbox(x) for x in p.get_images(full=True)]
    for bi,b in enumerate(p.get_text('dict')['blocks']):
        if b['type']!=0: continue
        c=Counter(); txt=''
        for l in b['lines']:
            for s in l['spans']:
                c[(s['font'],round(s['size'],1))]+=len(s['text']); txt+=s['text']
            txt+=' '
        f=c.most_common(1)[0][0] if c else None
        r=fitz.Rect(b['bbox'])
        inimg=any(r.intersects(i) for i in imgs)
        print(f"{pi}:{bi} [{r.x0:.0f},{r.y0:.0f},{r.x1:.0f},{r.y1:.0f}] {f} img={int(inimg)} | {txt[:90]!r}")
