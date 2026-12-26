"""Mask supplier short names left in the free-text notes of DATA.sup / DATA.unalloc in the demo page (26 Dec 2026). Usage: python3 mask_sup.py <Demo html>; run.py calls it after writing."""
import re, json, sys, os
def run(p):
    N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo_names.json'), encoding='utf8'))
    R = [(re.compile(r'(?<![\u0621-\u064AA-Za-z])([\u0648\u0644\u0628]?)' + re.escape(k) + r'(?![\u0621-\u064AA-Za-z])'), v) for ks, v in ((N['suppliers'] + N['short'], r'\1مورد'), (N['family'], r'\1المالك')) for k in ks]
    L = open(p, encoding='utf8').read().split('\n'); n = 0
    for i, l in enumerate(L):
        if l.startswith('DATA.sup = '):
            d = json.loads(l[11:].rstrip().rstrip(';'))
            for m in d['rec'].values():
                for r in m.values():
                    for k in ('note', 'src'):
                        if isinstance(r.get(k), str):
                            s = r[k]
                            for rx, v in R: s = rx.sub(v, s)
                            n += s != r[k]; r[k] = s
            L[i] = 'DATA.sup = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';'
    open(p, 'w', encoding='utf8').write('\n'.join(L)); print('mask_sup:', n, 'texts')
if __name__ == '__main__': run(sys.argv[1])
