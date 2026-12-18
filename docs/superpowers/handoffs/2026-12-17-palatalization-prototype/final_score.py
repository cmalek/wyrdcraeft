"""Scratch: held-out score of the retuned pipeline (override > list > compound > rules) on Boethius and Sermo Lupi."""
import collections
import os
import sys
import unicodedata

sys.argv = ["x", "5", "2"]
sys.path.insert(0, "/tmp")
import compound as C  # noqa: E402  adopted rules installed on rules_v4
import compound2 as K  # noqa: E402  known-word set
import latin_final as L  # noqa: E402
import latin_v2  # noqa: E402
import rules_v2 as R  # noqa: E402
import score_texts as T  # noqa: E402

L.sentence_marks = latin_v2.sentence_marks
OVERRIDES = ["gǣst", "iċ", "nicea"]


def rules_mask_ls(ls):
    return C.rules_mask(tuple((a, l) for a, l, _ in ls))


T.rules_mask = rules_mask_ls
snap = T.snapshot()
exact_list, bare_list = T.build_lexicon(snap)
for w in OVERRIDES:
    ls = R.letters(w)
    key = tuple((a, l) for a, l, _ in ls)
    exact_list[key] = tuple(R.gold_mask(ls)[i] for i in T.cg_positions(ls))
    bare_list[tuple(a for a, _ in key)].add(exact_list[key])
snap_bare = collections.defaultdict(set)
for k, v in C.exact.items():
    snap_bare[tuple(a for a, _ in k)].add(v)


def match(key, exact, bare):
    if any(l for _, l in key):
        return exact.get(key)
    found = bare.get(tuple(a for a, _ in key), set())
    return next(iter(found)) if len(found) == 1 else None


def bad_b(b):
    s = "".join(a for a, _ in b)
    return s.startswith("lic") or s in {"cenne", "cende"}


def compound(key):
    for k in range(2, len(key) - 5 + 1):
        a, b = key[:k], key[k:]
        if bad_b(b) or tuple(x for x, _ in a) not in K.known:
            continue
        bm = match(b, C.exact, snap_bare)
        if bm is None:
            continue
        am = match(a, exact_list, bare_list)
        mask = iter((am if am is not None else C.rules_mask(a)) + bm)
        ls = [[x, l, next(mask) if x in "cg" else False] for x, l in key]
        fixed = R.gold_mask(ls)
        return tuple(fixed[i] for i, x in enumerate(ls) if x[0] in "cg"), "compound"
    return None, None


def pipeline(key):
    m = match(key, exact_list, bare_list)
    if m is not None:
        return m, "list"
    m, src = compound(key)
    if m is not None:
        return m, src
    return C.rules_mask(key), "rules"


def score(path):
    n = rules_ok = pipe_ok = 0
    misses = collections.Counter()
    by_src = collections.Counter()
    skipped = []
    for line in open(path, encoding="utf-8").read().splitlines():
        latin = {i for i, (_, _, s) in enumerate(L.line_skips(line)) if s}
        for i, tok in enumerate(T.TOKEN.findall(line)):
            if i in latin:
                skipped.append(tok)
                continue
            ls = R.letters(tok)
            cg = T.cg_positions(ls)
            if not cg:
                continue
            gold = tuple(R.gold_mask(ls)[j] for j in cg)
            key = tuple((a, l) for a, l, _ in ls)
            got, src = pipeline(key)
            n += 1
            rules_ok += C.rules_mask(key) == gold
            pipe_ok += got == gold
            by_src[src] += 1
            if got != gold:
                plain = [[a, l, False] for a, l in key]
                misses[(T.render(plain, gold), T.render(plain, got), src)] += 1
    print(f"\n== {os.path.basename(path)}: c/g words={n} rules-only={rules_ok / n:.1%} pipeline={pipe_ok / n:.1%} sources={dict(by_src)}")
    print(f"   Latin-skipped ({len(skipped)}): {' '.join(skipped)}")
    for (gold, got, src), c in sorted(misses.items(), key=lambda x: (x[0][2], -x[1], x[0])):
        print(f"   {c:2}x editor {gold:22} ours {got:22} ({src})")


if __name__ == "__main__":
    print("list entries:", len(exact_list))
    score(f"{T.REPO}/data/sources/.exclude/boetheus.txt")
    score(f"{T.REPO}/data/sources/.exclude/sermo lupi ad anglos.txt")
    score("/tmp/beowulf_norm.txt")
