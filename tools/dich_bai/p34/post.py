import json, re
d = json.load(open('trans_vi.json'))
for k, v in d.items():
    d[k] = [re.sub('</i>̂', '̂</i>', p) for p in v]
json.dump(d, open('trans_vi.json', 'w'), ensure_ascii=False, indent=1)
