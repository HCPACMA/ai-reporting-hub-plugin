def transform(d, A):
    out = dict(d)
    out['mailboxes'] = [A.names(m) for m in d['mailboxes']]
    out['req'] = [dict(r, note=A.text(r.get('note'), money=True), url='#') for r in d['req']]
    out['appr'] = [dict(r, note=A.text(r.get('note'), money=True), url='#') for r in d['appr']]
    return out
