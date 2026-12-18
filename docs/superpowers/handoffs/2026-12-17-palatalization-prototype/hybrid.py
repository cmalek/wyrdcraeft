"""Scratch: exact matching for index-settled tokens, snapshot-wide bare matching for the rest."""
import collections, contextlib, io, sys
sys.path.insert(0, "/tmp")
with contextlib.redirect_stdout(io.StringIO()):
    import bare_fix as B
W, C, F = B.W, B.C, B.F

def match_exact(key):
    return B.ovr.get(key, W.exact.get(key))

items = [(k, v) for k, v in C.exact.items() if any(a in "cg" for a, _ in k)]
ok = sum(B.pipe(k, match_exact) == v for k, v in items)
print(f"settled tokens, exact only: {ok}/{len(items)} = {ok/len(items):.2%}")
wrong = [W.render(k, v) for k, v in items if B.pipe(k, match_exact) != v]
print("  wrong:", wrong[:30])
bad = []
for word, v in W.d.items():
    key, _ = W.key_mask(word)
    gold = C.exact[key] if key in C.exact and not W.both_ways(word, v["heads"]) else W.wright_gold(word, v["group"])
    got = B.pipe(key, match_exact)
    if got != gold: bad.append((word, v["group"], W.render(key, gold), W.render(key, got)))
print("Wright failing:", bad)
multi = [(w, v["group"]) for w, v in W.d.items() if sum(ch in "cg" for ch in W.R.letters(w) and [x[0] for x in W.R.letters(w)]) > 1]
