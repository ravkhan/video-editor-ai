# Builds subs.js: narration words grouped into on-screen chunks (<= ~34 chars), numbers shown as digits.
import json, re, os
d = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(d, 'voice', 'words.json')))
SUBS = {  # line index -> [(spoken words, display)]
 0: [('Сто шестьдесят тысяч', '160 000')],
 1: [('саллаллаху алейхи ва саллям.', 'ﷺ.')],
 6: [('двух тысяч', '2 000')],
 7: [('тысячи четырёхсот', '1 400'), ('полутора тысяч', '1 500')],
 8: [('двести', '200'), ('трёхсот', '300')],
 9: [('десять тысяч квадратных метров.', '10 000 м².')],
 11: [('две тысячи семнадцатом', '2017'), ('сто миллионов', '100 млн')],
 12: [('сто пальм', '100 пальм')],
 15: [('две тысячи двадцать второму', '2022'), ('ста шестидесяти тысяч', '160 000'), ('Девять', '9'), ('одиннадцати миллионов квадратных метров,', '11 млн м²,')],
 17: [('саллаллаху алейхи ва саллям', 'ﷺ'), ('ПАльцами.', 'пальцами.')],
}
KEY = re.compile(r'^[«]?(Такафуль|Медин|сирот|Раю|вакф|садак|пальм|Пальм|Искан|Нахиль|Хайбар)|\d', re.I)
norm = lambda s: re.sub(r'[^\wё]', '', s.lower())
out = []
for i, words in enumerate(W):
    toks = [[w, s, e] for w, s, e in words]
    for spoken, disp in SUBS.get(i, []):
        sp = spoken.split(); n = len(sp)
        for k in range(len(toks) - n + 1):
            if [norm(t[0]) for t in toks[k:k + n]] == [norm(x) for x in sp]:
                toks[k:k + n] = [[disp, toks[k][1], toks[k + n - 1][2]]]; break
        else: raise SystemExit(f'line {i + 1}: not found {spoken!r}')
    # sentences, then each sentence cut into balanced chunks (DP), preferring cuts after commas, never before a short word
    sents, cur = [], []
    for t in toks:
        cur.append(t)
        if re.search(r'[.!?]»?$', t[0]): sents.append(cur); cur = []
    if cur: sents.append(cur)
    chunks = []
    for S in sents:
        n = len(S); best = [0.0] + [1e9] * n; prev = [0] * (n + 1)
        for j in range(1, n + 1):
            for k in range(j):
                txt = ' '.join(x[0] for x in S[k:j]); L = len(txt)
                if L > 36 and j - k > 1: continue
                c = (34 - L) ** 2 * 0.05 + 10
                if j < n and not re.search(r'[,—:»]$', S[j - 1][0]): c += 8
                if j < n and len(S[j - 1][0]) <= 2: c += 40   # chunk ending in a short word ("в", "и", "с")
                if best[k] + c < best[j]: best[j] = best[k] + c; prev[j] = k
        cuts, j = [], n
        while j: cuts.append((prev[j], j)); j = prev[j]
        chunks += [S[k:j] for k, j in reversed(cuts)]
    out.append([[[w, round(s, 2), round(e, 2), 1 if KEY.search(w) else 0] for w, s, e in c] for c in chunks])
open(os.path.join(d, 'subs.js'), 'w').write('// Narration words by line and chunk: [word, start, end, keyword] (seconds from the line start).\nwindow.SUBS = ' + json.dumps(out, ensure_ascii=False) + ';\n')
for i, l in enumerate(out): print(i + 1, ' | '.join(' '.join(w[0] for w in c) for c in l))
