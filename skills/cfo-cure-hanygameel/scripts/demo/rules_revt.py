"""Demo rules for DATA.revt (Revenue Trail): money x factor, customers via A.names, users/file numbers scrambled. Also writes demo/rev/ (last posted month only) from the Desk's rev/ part files."""
import base64, gzip, os
SRC, DST = '/home/claude/work/rev', '/home/claude/work/demo/rev'
def transform(d, A):
    S = A.S; o = dict(d); o['tol'] = round(d['tol'] * 6.25, 2); o['demo'] = 1
    cnt = {0, 1, 2, 27, 28, 30}
    o['day'] = [r[:3] + [v if i in cnt else S(v) for i, v in enumerate(r[3:])] for r in d['day']]
    o['pm'] = [d['pm'][0], S(d['pm'][1])]; o['prior'] = [d['prior'][0], S(d['prior'][1])]
    U = {}; us = lambda u: U.setdefault(u, str(9000 + len(U))) if u else u
    o['jv'] = [{**j, 'rev': S(j['rev']), 'vat': S(j['vat']), 'ar': S(j['ar']), 'ln': [[l[0]] + [S(v) for v in l[1:]] for l in j['ln']], 'ins': [[i[0], S(i[1])] for i in j['ins']], 'li': j['li'][:2] + [S(v) for v in j['li'][2:]], 'eu': us(j['eu']), 'pu': us(j['pu'])} for j in d['jv']]
    o['un'] = [u[:4] + [S(u[4])] + u[5:] for u in d['un']]; o['rc'] = [r[:4] + [S(v) for v in r[4:]] for r in d['rc']]; o['ns'] = [r[:3] + [S(v) for v in r[3:]] for r in d['ns']]
    o['ctl'] = [r[:3] + [S(v) for v in r[3:]] for r in d['ctl']]; o['oth'] = [r[:6] + [S(r[6]), S(r[7]), A.text(r[8], money=True)] for r in d['oth']]; o['arm'] = [r[:2] + [S(v) for v in r[2:]] for r in d['arm']]
    o['ins'] = [r[:4] + [S(v) for v in r[4:]] for r in d['ins']]; o['lag'] = [r[:2] + [S(r[2])] for r in d['lag']]; o['zx'] = [r[:3] + [S(r[3])] + r[4:] for r in d['zx']]
    o['nm'] = {k: A.names(v or '') for k, v in d['nm'].items()}
    post = {}
    for j in d['jv']: post.setdefault(j['d'][:4], set()).add((j['b'], j['k']))
    last = max(m for m, s in post.items() if len(s) == 2 * len(d['br'])); os.makedirs(DST, exist_ok=True); o['parts'] = {}
    n4 = lambda x: ('%.4f' % (float(x) * 6.25)).rstrip('0').rstrip('.') if x else x
    for b in d['br']:
        k = f'{b}-{last}'; t = open(f'{SRC}/{k}.js').read(); C = gzip.decompress(base64.b64decode(t.split('="', 1)[1].split('"')[0])).decode().split('\x02'); c = [x.split('\n') for x in C[2:]]
        for i in (7, 8, 9, 10, 11): c[i] = [n4(x) for x in c[i]]
        c[12] = [','.join(p[0] + n4(p[1:]) for p in x.split(',')) if x else x for x in c[12]]
        c[4] = [str((int(x) * 7919 + 13) % 899999 + 100000) if x.isdigit() else '' for x in c[4]]
        z = base64.b64encode(gzip.compress('\x02'.join(C[:2] + ['\n'.join(x) for x in c]).encode(), 9, mtime=0)).decode()
        open(f'{DST}/{k}.js', 'w').write(f'(window.__revp=window.__revp||{{}})["{k}"]="{z}";'); o['parts'][k] = [d['parts'][k][0], len(z)] + d['parts'][k][2:]
    return o
