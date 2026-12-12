# post-extract tweaks: give tight bottom-of-column blocks a bit more room
import json
S = json.load(open('src.json'))
ADJ = {'3:8': (-5, 4)}
for i in S:
    if i['id'] in ADJ:
        a, b = ADJ[i['id']]; i['bbox'][1] += a; i['bbox'][3] += b
json.dump(S, open('src.json', 'w'), ensure_ascii=False, indent=1)
