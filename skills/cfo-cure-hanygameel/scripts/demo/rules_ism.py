def transform(d, A):
    return {y: {k: [A.S(v) for v in a] for k, a in o.items()} for y, o in d.items()}
