"""Scratch: ADR 0029 rules in one module, with switchable variants, scored on the corrected snapshot."""
import collections
import pickle
import sys
import unicodedata

sys.path.insert(0, "/tmp")
import rules_v2 as R  # noqa: E402  (letters, part_starts, gold_mask)

FRONT, BACK = set("eiyæ"), set("aou")
VOWELS = FRONT | BACK
V = {
    "g_long_plain": True,     # g5: long front vowel + anything following -> plain
    "liquid_g": False,        # front vowel + l/r + g -> like after front vowel
    "liquid_c": False,        # front vowel + l/r + c -> like after front vowel
    "c_final_short": False,   # final c after short front vowel -> dot
    "cc_front": False,        # cc after front vowel -> dot before any vowel
    "g_init_y": False,        # part-initial g + y -> dot
    "g_init_e": False,        # part-initial g + e/æ -> dot (not only prefix ge)
    "c_init_e": False,        # part-initial c + e -> dot
    "c_back_after_i": False,  # placeholder
}


def part_starts(ls):
    return R.part_starts(ls)


def g_rule(b, L, i, s, starts):
    prev = b[i - 1] if i > 0 else None
    nxt = b[i + 1] if i + 1 < len(b) else None
    nxt2 = b[i + 2] if i + 2 < len(b) else None
    if prev == "c":
        return False, "g1"
    if i == s:
        if nxt == "i" or (nxt == "e" and nxt2 in {"a", "o"}):
            return True, "g2"
        if nxt in {"e", "æ"}:
            part_is_ge = b[s:s + 2] == ["g", "e"] and (s + 2 == len(b) or s + 2 in starts)
            return part_is_ge or V["g_init_e"], "g2e"
        if nxt == "y":
            return V["g_init_y"], "g2y"
        return False, "g2"
    if prev == "n":
        before = b[i - 2] if i > 1 else None
        ok = before == "e" and (nxt is None or nxt in FRONT) and not (nxt == "i" and nxt2 in VOWELS)
        return ok, "g3"
    if prev not in VOWELS and prev not in {"n", "c", "g", "l", "r"} and nxt == "e" and nxt2 is not None and nxt2 not in VOWELS:
        return True, "g4"
    front = prev in FRONT and i - 1 >= s
    liquid = V["liquid_g"] and prev in {"l", "r"} and i - 2 >= s and b[i - 2] in FRONT
    if front or liquid:
        if nxt in BACK or (nxt == "i" and nxt2 in VOWELS):
            return False, "g5"
        if V["g_long_plain"] and front and L[i - 1] and nxt is not None:
            return False, "g5long"
        return True, "g5"
    return False, "g6"


def c_rule(b, L, i, j, s, starts):
    prev = b[i - 1] if i > 0 else None
    nxt = b[j + 1] if j + 1 < len(b) else None
    nxt2 = b[j + 2] if j + 2 < len(b) else None
    nxt3 = b[j + 3] if j + 3 < len(b) else None
    if prev == "s" or nxt == "g":
        return False, "c1"
    if i == s:
        if nxt == "i" or (nxt == "e" and nxt2 in {"a", "o"}):
            return True, "c2"
        if nxt == "e":
            return V["c_init_e"], "c2e"
        return False, "c2"
    if prev == "n":
        before = b[i - 2] if i > 1 else None
        ok = before in {"e", "y"} and (nxt is None or nxt in FRONT) and not (nxt == "i" and nxt2 in VOWELS)
        return ok, "c3"
    if nxt is not None and nxt not in VOWELS:
        return False, "c4"
    if nxt == "i" and (nxt2 in VOWELS or (nxt2 == "g" and nxt3 in VOWELS)):
        return False, "c5"
    if j == i and prev == "i" and i >= 2 and b[i - 2] == "l":
        return True, "c6"
    front = prev in FRONT and i - 1 >= s
    liquid = V["liquid_c"] and prev in {"l", "r"} and i - 2 >= s and b[i - 2] in FRONT
    if front or liquid:
        if V["cc_front"] and front and j > i and nxt is not None:
            return True, "c7cc"
        vowel_long = L[i - 1] if front else L[i - 2]
        vowel = prev if front else b[i - 2]
        if nxt == "i" or (vowel == "i" and nxt in FRONT):
            return True, "c7"
        if nxt is None:
            return vowel_long or V["c_final_short"], "c7end"
        return False, "c7"
    return False, "c8"


def palatalize(word):
    ls = R.letters(word)
    b = [x[0] for x in ls]
    L = [x[1] for x in ls]
    starts = part_starts(ls)
    sset = set(starts)
    dots, why = [False] * len(b), {}
    k = 0
    while k < len(b):
        s = max(x for x in starts if x <= k)
        if b[k] in "cg":
            j = k + 1 if k + 1 < len(b) and b[k + 1] == b[k] else k
            if b[k] == "g":
                bb = b[:k + 1] + b[j + 1:]
                LL = L[:k + 1] + L[j + 1:]
                d, r = g_rule(bb, LL, k, s, {x - (j - k) if x > k else x for x in sset})
            else:
                d, r = c_rule(b, L, k, j, s, sset)
            for m in range(k, j + 1):
                dots[m], why[m] = d, r
            k = j
        k += 1
    return ls, dots, why


def load():
    return pickle.load(open("/tmp/snapshot_masks.pkl", "rb"))


def score(forms, show=0, quiet=False):
    ok = bad = 0
    errs = collections.Counter()
    samples = collections.defaultdict(list)
    for key, golds in forms.items():
        if len(golds) > 1:
            continue
        gold = next(iter(golds))
        word = "".join(a + ("\u0304" if l else "") for a, l in key)
        ls, dots, why = palatalize(word)
        cg = [i for i, x in enumerate(ls) if x[0] in "cg"]
        got = tuple(dots[i] for i in cg)
        if got == gold:
            ok += 1
            continue
        bad += 1
        for i, g, w in zip(cg, got, gold):
            if g != w:
                tag = f"{why[i]}{'+' if g else '-'}"
                errs[tag] += 1
                if len(samples[tag]) < show:
                    samples[tag].append(unicodedata.normalize("NFC", word))
    total = ok + bad
    if not quiet:
        print(f"forms={total} ok={ok} ({ok / total:.2%}) wrong={bad}")
        for tag, n in errs.most_common(30):
            print(f"  {tag:8} {n:6}  {' '.join(samples[tag])}")
    return ok / total


if __name__ == "__main__":
    forms = load()
    for arg in sys.argv[1:]:
        k, v = arg.split("=")
        V[k] = v == "1"
    score(forms, show=10)
