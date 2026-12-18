"""Scratch: revised ADR 0029 rules, scored against every Wiktionary c/g form."""
import collections
import json
import re
import sys
import unicodedata

DOT = "\u0307"
LONG = {"\u0304", "\u0301", "\u0302"}
FRONT = set("eiyæ")
BACK = set("aou")
VOWELS = FRONT | BACK
SKIP = {"table-tags", "inflection-template", "class", "romanization"}

OPT = {
    "extra_prefixes": True,
    "extra_onsets": True,
    "g_init_y": True,      # g + y at part start dotted
    "c_init_y": False,     # c + y at part start dotted
    "c_consonant_plain": True,
    "ng_consonant": False,  # ng + consonant still dotted (lenġra)
    "liquid": True,         # front vowel + l/r + c/g treated like after front vowel
    "i_vowel_for_ng": True,
}

BASE_PREFIXES = ["ā", "æt", "and", "be", "bī", "for", "fore", "ge", "in", "mid", "mis",
                 "of", "ofer", "on", "oþ", "tō", "un", "under", "ūp", "ūt", "wiþ", "ymb"]
EXTRA_PREFIXES = ["ed", "geond", "þurh", "æf", "or", "sam", "wan", "ūþ"]
ONSETS = {"pl", "pr", "bl", "br", "tr", "dr", "cl", "cr", "gl", "gr", "fl", "fr", "sl",
          "sm", "sn", "sp", "st", "sw", "sc", "þr", "hw", "hl", "hn", "hr", "wr"}
EXTRA_ONSETS = {"gn", "cn", "cw", "tw", "dw", "þw", "wl", "spr", "str", "scr"}


def letters(word):
    out = []
    for ch in unicodedata.normalize("NFD", word.lower().replace("ð", "þ")):
        if unicodedata.combining(ch):
            if out:
                if ch in LONG:
                    out[-1][1] = True
                elif ch == DOT:
                    out[-1][2] = True
            continue
        if ch == "ę":
            ch = "e"
        out.append([ch, False, False])
    return out


def _pkeys():
    ps = BASE_PREFIXES + (EXTRA_PREFIXES if OPT["extra_prefixes"] else [])
    keys = [[(x[0], x[1]) for x in letters(p)] for p in ps]
    return sorted(keys, key=len, reverse=True)


def onset_ok(b):
    if not b:
        return False
    if b[0] in VOWELS:
        return True
    if len(b) > 1 and b[1] in VOWELS:
        return True
    ons = ONSETS | (EXTRA_ONSETS if OPT["extra_onsets"] else set())
    return any("".join(b[:len(o)]) == o and len(b) > len(o) and b[len(o)] in VOWELS
               for o in ons)


def part_starts(ls):
    pk = _pkeys()
    starts, i = [0], 0
    while True:
        for k in pk:
            n = len(k)
            # prefixes match ignoring length when the prefix has no macron
            seg = [(x[0], x[1] if any(l for _, l in k) else False) for x in ls[i:i + n]]
            if seg == k and onset_ok([x[0] for x in ls[i + n:]]):
                i += n
                starts.append(i)
                break
        else:
            return starts


def ng_rule(b, i, j):
    before = b[i - 2] if i > 1 else None
    nxt = b[j + 1] if j + 1 < len(b) else None
    nxt2 = b[j + 2] if j + 2 < len(b) else None
    if before not in {"e", "y", "i"} or (before == "i" and b[i] == "g"):
        return False
    if OPT["i_vowel_for_ng"] and nxt == "i" and nxt2 in VOWELS:
        return False
    if nxt is None or nxt in FRONT:
        return True
    return OPT["ng_consonant"] and nxt not in VOWELS


def after_front(b, i, s):
    prev = b[i - 1] if i > s else None
    if prev in FRONT:
        return True
    if OPT["liquid"] and prev in {"l", "r"} and i - 2 >= s and b[i - 2] in FRONT:
        return True
    return False


def g_rule(b, i, s):
    prev = b[i - 1] if i > 0 else None
    nxt = b[i + 1] if i + 1 < len(b) else None
    nxt2 = b[i + 2] if i + 2 < len(b) else None
    if prev == "c":
        return False, "g1"
    if i == s:
        if nxt == "y":
            return OPT["g_init_y"], "g2y"
        return nxt in {"e", "i", "æ"}, "g2"
    if prev == "n":
        return ng_rule(b, i, i), "g3"
    if after_front(b, i, s):
        blocked = nxt in BACK or (nxt == "i" and nxt2 in VOWELS)
        return not blocked, "g4"
    return False, "g5"


def c_rule(b, i, j, s):
    prev = b[i - 1] if i > 0 else None
    nxt = b[j + 1] if j + 1 < len(b) else None
    nxt2 = b[j + 2] if j + 2 < len(b) else None
    if prev == "s":
        return False, "c1"
    if nxt == "g":
        return False, "c1g"
    if i == s:
        if nxt == "i":
            return True, "c2"
        if nxt == "y":
            return OPT["c_init_y"], "c2y"
        if nxt == "e":
            return nxt2 in {"a", "o"}, "c2"
        return False, "c2"
    if prev == "n":
        return ng_rule(b, i, j), "c3"
    if OPT["c_consonant_plain"] and nxt is not None and nxt not in VOWELS:
        return False, "c-cons"
    if nxt == "i" and nxt2 in VOWELS:
        return False, "c4"
    if after_front(b, i, s) and (nxt is None or nxt in FRONT):
        return True, "c5"
    if prev == "i":
        return nxt not in BACK, "c6"
    return False, "c7"


def palatalize(word):
    ls = letters(word)
    b = [x[0] for x in ls]
    starts = part_starts(ls)
    dots, why = [False] * len(b), {}
    k = 0
    while k < len(b):
        s = max(x for x in starts if x <= k)
        if b[k] == "g":
            j = k + 1 if k + 1 < len(b) and b[k + 1] == "g" else k
            d, r = g_rule(b, k, s) if j == k else g_rule(b[:k + 1] + b[j + 1:], k, s)
            for m in range(k, j + 1):
                dots[m], why[m] = d, r
            k = j
        elif b[k] == "c":
            j = k + 1 if k + 1 < len(b) and b[k + 1] == "c" else k
            d, r = c_rule(b, k, j, s)
            for m in range(k, j + 1):
                dots[m], why[m] = d, r
            k = j
        k += 1
    return ls, dots, why


def gold_mask(ls):
    b = [x[0] for x in ls]
    d = [x[2] for x in ls]
    for i in range(len(b)):
        if b[i] == "c" and i and b[i - 1] == "s":
            d[i] = False
        if b[i] == "c" and i + 1 < len(b) and b[i + 1] == "g":
            d[i] = d[i + 1] = False
    return d


def load_forms():
    """key (letters+length, no dots) -> set of gold dot tuples."""
    forms = collections.defaultdict(set)
    for line in open("/tmp/kaikki_ang.jsonl"):
        e = json.loads(line)
        for f in e.get("forms", []):
            if SKIP & set(f.get("tags", [])):
                continue
            x = unicodedata.normalize("NFC", f.get("form", "")).strip()
            if not x or not re.fullmatch(r"[^\W\d_]+", x) or not re.search("[cgCG]", x):
                continue
            ls = letters(x)
            key = tuple((a, l) for a, l, _ in ls)
            cg = tuple(i for i, (a, _, _) in enumerate(ls) if a in "cg")
            forms[key].add(tuple(gold_mask(ls)[i] for i in cg))
    return forms


def score(forms, show=0):
    ok = bad = amb = 0
    errs = collections.Counter()
    samples = collections.defaultdict(list)
    wrong_forms = []
    for key, golds in forms.items():
        if len(golds) > 1:
            amb += 1
            continue
        gold = next(iter(golds))
        word = "".join(a + ("\u0304" if l else "") for a, l in key)
        ls, dots, why = palatalize(word)
        cg = [i for i, x in enumerate(ls) if x[0] in "cg"]
        got = tuple(dots[i] for i in cg)
        if got == gold:
            ok += 1
        else:
            bad += 1
            wrong_forms.append(word)
            for i, g, w in zip(cg, got, gold):
                if g != w:
                    tag = f"{why[i]}{'+' if g else '-'}"
                    errs[tag] += 1
                    if len(samples[tag]) < show:
                        samples[tag].append(word)
    total = ok + bad
    print(f"forms={total} ok={ok} ({ok / total:.1%}) wrong={bad} ambiguous_skipped={amb}")
    for tag, n in errs.most_common(25):
        print(f"  {tag:8} {n:6}  {' '.join(samples[tag])}")
    return wrong_forms


if __name__ == "__main__":
    forms = load_forms()
    if "--baseline" in sys.argv:
        for k in OPT:
            OPT[k] = False
        OPT["i_vowel_for_ng"] = False
    for arg in sys.argv[1:]:
        if "=" in arg:
            k, v = arg.split("=")
            OPT[k] = v == "1"
    score(forms, show=8)
