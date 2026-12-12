import json,sys,re
for f in sys.argv[1:]:
    W=[w for w in json.load(open(f))['words'] if w['text'].strip()]
    talk=0;syl=0
    for k,w in enumerate(W):
        syl+=len(re.findall(r'[аеёиоуыэюяАЕЁИОУЫЭЮЯ]',w['text']))
        talk+=w['end']-w['start']
        if k+1<len(W):
            g=W[k+1]['start']-w['end']
            if g<0.25: talk+=g
    print(f"{f:14s} {syl/talk:.2f} syllables/s (pauses >0.25s excluded)")
