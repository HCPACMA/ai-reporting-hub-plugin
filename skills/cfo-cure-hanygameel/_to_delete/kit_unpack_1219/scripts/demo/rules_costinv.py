"""costinv: gzip+base64 JSON {nm: patient names, b: {branch: [10-12 \\x01-joined columns]}, cu: customers}.
Columns: 0 date, 1 invoice, 2 service idx, 3 group idx, 4 cost, 5 bill type, 6 qty, 7 gross, 8 'disc~patient share', 9 patient file, 10 name idx, 11 customer idx.
Patients -> 'مريض NNNNN', file numbers masked, money x6.25."""
import json, gzip, base64
def transform(d, A):
    j = json.loads(gzip.decompress(base64.b64decode(d['gz'])))
    j['nm'] = ['مريض %05d' % (i + 1) for i in range(len(j['nm']))]
    sc = lambda v: ('%g' % A.S(float(v))) if v not in ('', None) else v
    for b, cols in j['b'].items():
        c = [s.split('\x01') for s in cols]
        if len(c) > 4: c[4] = [sc(v) for v in c[4]]
        if len(c) > 7: c[7] = [sc(v) for v in c[7]]
        if len(c) > 8: c[8] = ['~'.join(sc(x) for x in v.split('~')) for v in c[8]]
        if len(c) > 9: c[9] = [A.digits(v) if v else v for v in c[9]]
        j['b'][b] = ['\x01'.join(col) for col in c]
    j['cu'] = [[x[0], A.names(x[1])] for x in j.get('cu', [])]
    o = dict(d); o['gz'] = base64.b64encode(gzip.compress(json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode('utf8'))).decode()
    if 'x' in o and isinstance(o['x'], str) and o['x'].isdigit(): o['x'] = A.digits(o['x'])
    return o
