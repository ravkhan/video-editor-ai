import json,sys
W=[w for w in json.load(open(sys.argv[1]))['words'] if w['text'].strip()]
low=lambda w:w['text'].lower().strip(',.:;!?"«»')
for i,w in enumerate(W):
    t=low(w)
    if t.startswith('салл') or t.startswith('салли'):
        j=i
        while j<len(W) and not low(W[j]).startswith(('саллям','саллам','салям')): j+=1
        j=min(j,len(W)-1)
        gaps=[round(W[k+1]['start']-W[k]['end'],2) for k in range(i,j)]
        print(f"{w['start']:6.2f} SALAWAT {' '.join(x['text'] for x in W[i:j+1])} | total {W[j]['end']-w['start']:.2f}s | gaps {gaps} | pause before {W[i]['start']-W[i-1]['end']:.2f}s")
    if t.startswith(('ин','иншаа','иншаллах')) and ('ша' in t or (i+1<len(W) and low(W[i+1]) in('ша','шаа'))):
        j=i
        while j<len(W) and 'алл' not in low(W[j]): j+=1
        print(f"{w['start']:6.2f} INSHALLAH {' '.join(x['text'] for x in W[i:j+1])} | total {W[j]['end']-w['start']:.2f}s | pause before {W[i]['start']-W[i-1]['end']:.2f}s, after {W[j+1]['start']-W[j]['end']:.2f}s")
