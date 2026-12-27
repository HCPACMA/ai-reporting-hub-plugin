import re
from smart import txt
_AR = re.compile(r'[ء-ي]')
def transform(d, A):
    S, D = A.S, A.digits
    sc = lambda x: [S(v) for v in x]
    d['ret'] = {b: {ym: {bx: sc(v) for bx, v in m.items()} for ym, m in y.items()} for b, y in d['ret'].items()}
    d['tb'] = {b: {a: {ym: sc(v) for ym, v in m.items()} for a, m in ac.items()} for b, ac in d['tb'].items()}
    d['adj'] = {b: {ym: {k: S(v) for k, v in m.items()} for ym, m in y.items()} for b, y in d['adj'].items()}
    d['names'] = {k: A.names(v) for k, v in d['names'].items()}
    d['note'] = A.text(d['note'], money=True)
    for r in d['inv']:
        r[2] = D(r[2]); r[7] = A.names(r[7])
        for i in (8, 9, 10, 11): r[i] = S(r[i])
    for r in d['cm']:
        r[2] = A.names(r[2]); r[3] = S(r[3]); r[4] = S(r[4])
    for r in d['dif']:
        r[2] = A.names(r[2])
        for i in list(range(4, 13)) + list(range(14, len(r))): r[i] = S(r[i])
    d['cg'] = {k: A.names(v) for k, v in d['cg'].items()}
    z = d['zat']
    for r in z['agg']:
        r[13] = S(r[13]); r[14] = S(r[14])
    for r in z['prob']:
        r[1] = D(r[1]); r[11] = S(r[11]); r[12] = S(r[12])
        for i in (13, 14):
            if isinstance(r[i], str): r[i] = txt(r[i], A, money=False)
    for r in (d.get('open') or {}).get('rows', []):      # descriptions carry staff / supplier names -> dropped
        r[6] = None if r[6] is None else S(r[6]); r[7] = S(r[7]); r[8] = S(r[8]); r[9] = 'Demo transaction'; r[10] = 'user ' + str(sum(map(ord, r[10])) % 9 + 1)
    for r in z.get('unsent', []):
        r[3] = S(r[3])
    if d.get('dup'): dup(d['dup'], A)
    return d

def dup(z, A):                                   # Double Reporting: money x factor, serial and invoice numbers masked, voucher texts dropped (26 Dec 2026; it was left as real figures before)
    import gzip, base64
    S, D = A.S, A.digits
    def sc(rows, idx):
        for r in rows:
            for i in idx: r[i] = S(r[i])
    sc(z['agg'], (8, 9, 10)); sc(z['sum'], (10, 11, 12)); sc(z['rps'], (5, 6, 7)); sc(z.get('un', []), (7, 8, 9)); sc(z.get('cnl', []), (8, 9, 10))
    sc(z['cn']['rows'], (3, 4, 6, 7, 9, 10, 11, 12)); sc(z['cn']['unc'], (3, 4))
    for r in z.get('cnl', []): r[3] = D(r[3]); r[12] = 'Demo credit note'
    for k in ('feed', 'unf'):
        if not z.get(k): continue
        out = []
        for ln in gzip.decompress(base64.b64decode(z[k])).decode('utf8').split('\n'):
            if not ln: continue
            br, v, body = ln.split('|', 2); tk = []
            for n, t in enumerate(body.split('~')):
                q = t.split(';'); q[4] = str(1000000 + (n * 37) % 899999)
                if n == 0: q[0] = str(int(q[0]) // 1000 * 1000 + 111)
                for i in (5, 6, 7): q[i] = str(round(S(int(q[i]) / 100) * 100))
                if len(q) > 9: q[9] = txt(q[9], A, money=False) if q[9] else ''
                tk.append(';'.join(q))
            out.append(f'{br}|{v}|' + '~'.join(tk))
        z[k] = base64.b64encode(gzip.compress('\n'.join(out).encode('utf8'), 9)).decode()
