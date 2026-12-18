"""Scratch: check Wright's 258 words against the final pipeline (override > list > compound > rules)."""
import collections
import io
import contextlib
import json
import sys
import unicodedata

sys.path.insert(0, "/tmp")
with contextlib.redirect_stdout(io.StringIO()):
    import final_numbers as F  # noqa: E402
import rules_v2 as R  # noqa: E402

C = F.C
OVERRIDES = ["gǣst", "iċ", "cēne", "bæc", "sticca", "nicea", "cicero", "gildas"]


def key_mask(word):
    ls = R.letters(word)
    key = tuple((a, l) for a, l, _ in ls)
    cg = [i for i, x in enumerate(ls) if x[0] in "cg"]
    gm = R.gold_mask(ls)
    return key, tuple(gm[i] for i in cg)


exact = dict(F.word_list)
for w in OVERRIDES:
    k, m = key_mask(w)
    exact[k] = m
bare = collections.defaultdict(set)
for k, v in exact.items():
    bare[tuple(a for a, _ in k)].add(v)


def match(key):
    if any(l for _, l in key):
        return exact.get(key)
    found = bare.get(tuple(a for a, _ in key), set())
    return next(iter(found)) if len(found) == 1 else None


def pipeline(key):
    m = match(key)
    if m is not None:
        return m, "list"
    m = F.compound(key, F.word_list)
    if m is not None:
        return m, "compound"
    return C.rules_mask(key), "rules"


def render(key, mask):
    it = iter(mask)
    return unicodedata.normalize(
        "NFC", "".join(a + ("\u0304" if l else "") + ("\u0307" if a in "cg" and next(it) else "") for a, l in key)
    )


d = json.load(open("/Users/cmalek/src/personal/wyrdcraeft/docs/superpowers/handoffs/2026-12-17-wright-wiktionary-forms.json"))
bad = []
for word, v in d.items():
    key, _ = key_mask(word)
    if v["match"] is not None:
        _, gold = key_mask(v["match"])
        gkey, _ = key_mask(v["match"])
        if gkey != key:
            key = gkey
    else:
        palatal = "palatal" in v["group"]
        ls = R.letters(word)
        cg = [i for i, x in enumerate(ls) if x[0] in "cg"]
        tmp = [[a, l, palatal] for a, l, _ in ls]
        gm = R.gold_mask(tmp)
        gold = tuple(gm[i] for i in cg)
    got, src = pipeline(key)
    if got != gold:
        bad.append((word, v["group"], render(key, gold), render(key, got), src))
print(f"words={len(d)} failing={len(bad)}")
for b in bad:
    print("  ", *b)


print("\n== expected = snapshot form if present, else Wright's class")
bad2 = []
src_count = collections.Counter()
for word, v in d.items():
    key, _ = key_mask(word)
    if key in C.exact:
        gold = C.exact[key]
        src_count["snapshot"] += 1
    else:
        palatal = "palatal" in v["group"]
        ls = R.letters(word)
        cg = [i for i, x in enumerate(ls) if x[0] in "cg"]
        gm = R.gold_mask([[a, l, palatal] for a, l, _ in ls])
        gold = tuple(gm[i] for i in cg)
        src_count["wright"] += 1
    got, src = pipeline(key)
    if got != gold:
        bad2.append((word, v["group"], render(key, gold), render(key, got), src))
print(dict(src_count), f"failing={len(bad2)}")
for b in bad2:
    print("  ", *b)


def wright_gold(word, group):
    ls = R.letters(word)
    cg = [i for i, x in enumerate(ls) if x[0] in "cg"]
    gm = R.gold_mask([[a, l, "palatal" in group] for a, l, _ in ls])
    return tuple(gm[i] for i in cg)


def both_ways(word, heads):
    key, _ = key_mask(word)
    bare_key = tuple(a for a, _ in key)
    masks = set()
    for h in heads:
        if not h.isalpha():
            continue
        hk, hm = key_mask(h)
        if tuple(a for a, _ in hk) == bare_key:
            masks.add(hm)
    return len(masks) > 1


print("\n== ADR rule: snapshot form, else Wright's class; Wright also where Wiktionary heads have both ways")
bad3, why = [], collections.Counter()
for word, v in d.items():
    key, _ = key_mask(word)
    if key in C.exact and not both_ways(word, v["heads"]):
        gold = C.exact[key]
        why["snapshot"] += 1
    else:
        gold = wright_gold(word, v["group"])
        why["wright"] += 1
    got, src = pipeline(key)
    if got != gold:
        bad3.append((word, v["group"], render(key, gold), render(key, got), src))
print(dict(why), f"failing={len(bad3)}")
for b in bad3:
    print("  ", *b)
