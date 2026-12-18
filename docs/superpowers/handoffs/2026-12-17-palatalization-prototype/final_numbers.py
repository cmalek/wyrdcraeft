"""Scratch: final snapshot numbers for ADR 0029 (short-e g3, compound exclusions, boundary and prefix fixes)."""
import sys
import unicodedata

sys.path.insert(0, "/tmp")
sys.argv = ["x", "5", "2"]
import compound as C  # noqa: E402
import compound2 as K  # noqa: E402
import rules_v2 as R  # noqa: E402
import rules_v4 as Q  # noqa: E402

og = Q.g_rule


def g_short_e(b, L, i, s, st):
    d, r = og(b, L, i, s, st)
    if r == "g3" and d and L[i - 2]:
        return False, r
    return d, r


Q.g_rule = g_short_e
PREFIXES = {tuple(a for a, _, _ in R.letters(p)) for p in R.BASE_PREFIXES + R.EXTRA_PREFIXES}
exact = C.exact


def bad_b(b):
    s = "".join(a for a, _ in b)
    return s.startswith("lic") or s in {"cenne", "cende"}


def compound(key, lexicon):
    for k in range(2, len(key) - 5 + 1):
        a, b = key[:k], key[k:]
        bare_a = tuple(x for x, _ in a)
        if bad_b(b) or bare_a not in K.known or b not in exact or b == key:
            continue
        am = None if bare_a in PREFIXES else lexicon.get(a)
        mask = iter((am if am is not None else C.rules_mask(a)) + exact[b])
        ls = [[x, l, next(mask) if x in "cg" else False] for x, l in key]
        fixed = R.gold_mask(ls)
        return tuple(fixed[i] for i, x in enumerate(ls) if x[0] in "cg")
    return None


items = [(k, v) for k, v in exact.items() if any(a in "cg" for a, _ in k)]
rules_ok = sum(C.rules_mask(k) == v for k, v in items)
no_list = {}
for k, v in items:
    m = compound(k, {})
    no_list[k] = m if m is not None else C.rules_mask(k)
comp_ok = sum(no_list[k] == v for k, v in items)
word_list = {k: v for k, v in items if no_list[k] != v}
print(f"forms={len(items)} rules={rules_ok / len(items):.2%} rules+compounds={comp_ok / len(items):.2%} list={len(word_list)}")
for w in ["ġesēċanne", "seċganne"]:
    ls = R.letters(w)
    key = tuple((a, l) for a, l, _ in ls)
    m = compound(key, word_list)
    print(w, m, C.rules_mask(key))
