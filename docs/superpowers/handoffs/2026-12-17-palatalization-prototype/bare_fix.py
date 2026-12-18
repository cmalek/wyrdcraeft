"""Scratch: bare-spelling agreement against the list (ADR as written) vs against the whole snapshot."""
import collections, contextlib, io, sys
sys.path.insert(0, "/tmp")
with contextlib.redirect_stdout(io.StringIO()):
    import wright_check as W
C, F = W.C, W.F
snap_bare = collections.defaultdict(set)
for k, v in C.exact.items():
    snap_bare[tuple(a for a, _ in k)].add(v)
ovr = {}
for w in W.OVERRIDES:
    k, m = W.key_mask(w); ovr[k] = m
for k, m in ovr.items():
    snap_bare[tuple(a for a, _ in k)].add(m)

def match_b(key):
    if key in ovr:
        return ovr[key]
    if any(l for _, l in key):
        return W.exact.get(key)
    found = snap_bare.get(tuple(a for a, _ in key), set())
    return next(iter(found)) if len(found) == 1 else None

def pipe(key, matcher):
    m = matcher(key)
    if m is not None: return m
    m = F.compound(key, F.word_list)
    return m if m is not None else C.rules_mask(key)

items = [(k, v) for k, v in C.exact.items() if any(a in "cg" for a, _ in k)]
for name, matcher in [("A list-bare", W.match), ("B snapshot-bare", match_b)]:
    ok = sum(pipe(k, matcher) == v for k, v in items)
    stripped = collections.defaultdict(set)
    for k, v in items:
        stripped[tuple((a, False) for a, _ in k)].add(v)
    uni = [(k, next(iter(v))) for k, v in stripped.items() if len(v) == 1]
    ok2 = sum(pipe(k, matcher) == v for k, v in uni)
    print(f"{name}: snapshot exact {ok}/{len(items)} = {ok/len(items):.2%}; macronless unanimous {ok2}/{len(uni)} = {ok2/len(uni):.2%}")
W.match = match_b
bad = []
for word, v in W.d.items():
    key, _ = W.key_mask(word)
    gold = C.exact[key] if key in C.exact and not W.both_ways(word, v["heads"]) else W.wright_gold(word, v["group"])
    got = pipe(key, match_b)
    if got != gold: bad.append((word, W.render(key, gold), W.render(key, got)))
print("Wright failing with B:", bad)
