import sys, collections, unicodedata
sys.path.insert(0, "/tmp")
import rules_v4 as Q
forms = Q.load()
for k, v in dict(g_long_plain=False, liquid_g=True, liquid_c=True, cc_front=True, g_init_y=True).items():
    Q.V[k] = v
orig = Q.c_rule
def cbf(b, L, i, j, s, st):
    d, r = orig(b, L, i, j, s, st)
    nxt = b[j + 1] if j + 1 < len(b) else None
    return (True, r) if (r == "c7" and not d and nxt in Q.FRONT) else (d, r)
Q.c_rule = cbf

exact = {k: next(iter(v)) for k, v in forms.items() if len(v) == 1}
# element lexicon: all consensus spellings of >= MIN letters
MIN_B = int(sys.argv[1]) if len(sys.argv) > 1 else 4
MIN_A = int(sys.argv[2]) if len(sys.argv) > 2 else 3

def word_of(key):
    return "".join(a + ("\u0304" if l else "") for a, l in key)

def rules_mask(key):
    ls, d, _ = Q.palatalize(word_of(key))
    return tuple(d[i] for i, x in enumerate(ls) if x[0] in "cg")

def compound_mask(key):
    n = len(key)
    for k in range(MIN_A, n - MIN_B + 1):
        b = key[k:]
        if b in exact and b != key:
            a = key[:k]
            am = exact[a] if a in exact else rules_mask(a)
            return am + exact[b], word_of(a) + "|" + word_of(b)
    return None, None

ok_r = ok_c = n = split = 0
gain, loss = [], []
for key, gold in exact.items():
    if not any(a in "cg" for a, _ in key): continue
    n += 1
    r = rules_mask(key)
    c, how = compound_mask(key)
    got = c if c is not None else r
    split += c is not None
    ok_r += r == gold; ok_c += got == gold
    if r != gold and got == gold: gain.append(how)
    if r == gold and got != gold: loss.append(how)
print(f"MIN_B={MIN_B} MIN_A={MIN_A} forms={n} split={split} rules={ok_r/n:.2%} rules+compounds={ok_c/n:.2%} gains={len(gain)} losses={len(loss)}")
print(" gains:", " ".join(unicodedata.normalize('NFC', x) for x in gain[:40]))
print(" losses:", " ".join(unicodedata.normalize('NFC', x) for x in loss[:40]))
