"""Scratch: ADR 0030 Latin detection as specified, run on OE fixtures and the Institutes."""
import json
import lzma
import re
import sqlite3
import sys
import unicodedata

DB = "file:/Users/cmalek/Library/Application%20Support/wyrdcraeft/wyrdcraeft.sqlite3?immutable=1"
REPO = "/Users/cmalek/src/personal/wyrdcraeft"
con = sqlite3.connect(DB, uri=True)
idx = json.load(open(f"{REPO}/wyrdcraeft/etc/diacritic/oe_bt_macron_index.json"))
INDEX_KEYS = set(idx["unique"]) | set(idx["ambiguous"])
LATIN = set(lzma.open("/tmp/latin_forms.txt.xz", "rt").read().split())
TOKEN = re.compile(r"(?:[^\W\d_][\u0300-\u036f]*)+")
SENTENCE_BREAK = re.compile(r"(?<=[.;:!?])\s+|[()]")


def base(w):
    return "".join(c for c in unicodedata.normalize("NFD", w.lower()) if not unicodedata.combining(c))


def index_key(w):
    return unicodedata.normalize("NFC", base(w).replace("ð", "þ"))


def form_key(w):
    return index_key(w).replace("y", "i")


def latin_keys(w):
    k = base(w).replace("j", "i").replace("v", "u")
    m = k.replace("ae", "e").replace("oe", "e")
    return {k, m, re.sub(r"ti(?=[aeiou])", "ci", m)}


def known_oe(w):
    if index_key(w) in INDEX_KEYS:
        return True
    return con.execute("select 1 from forms where form_key=? limit 1", (form_key(w),)).fetchone() is not None


def classify(w):
    if len(base(w)) == 1:
        return "?"
    b = base(w)
    nfc = unicodedata.normalize("NFC", w.lower())
    if set(b) & set("þðæƿ") or "ä" in nfc or "\u0307" in unicodedata.normalize("NFD", w):
        return "OE"
    if known_oe(w):
        return "oe"
    return "LAT" if latin_keys(w) & LATIN else "?"


def sentence_marks(tokens):
    cls = [classify(t) for t in tokens]
    out = list(cls)
    for i, c in enumerate(cls):
        if c in {"?", "oe"}:
            left = next((cls[j] for j in range(i - 1, -1, -1) if cls[j] != "?"), None)
            right = next((cls[j] for j in range(i + 1, len(cls)) if cls[j] != "?"), None)
            if left == "LAT" and right == "LAT":
                out[i] = "LAT"
    if cls.count("LAT") >= 2 and "OE" not in cls:
        out = ["LAT"] * len(cls)
    skip = [False] * len(out)
    for i, o in enumerate(out):
        if o != "LAT":
            continue
        run_left = i > 0 and out[i - 1] == "LAT"
        run_right = i + 1 < len(out) and out[i + 1] == "LAT"
        skip[i] = run_left or run_right
    return cls, skip


def line_skips(line):
    res = []
    for sentence in SENTENCE_BREAK.split(line):
        if not sentence:
            continue
        toks = TOKEN.findall(sentence)
        cls, skip = sentence_marks(toks)
        res.extend(zip(toks, cls, skip))
    return res


if __name__ == "__main__":
    for name in ["beowulf.txt", "seafarer.txt", "caedmon.txt", "alfred-gregory-pastoral-care.txt"]:
        text = open(f"{REPO}/tests/fixtures/{name}", encoding="utf-8").read()
        n = 0
        skipped = []
        for line in text.splitlines():
            for t, _, s in line_skips(line):
                n += 1
                if s:
                    skipped.append(t)
        print(f"{name}: tokens={n} skipped={len(skipped)} {skipped[:20]}")
    text = open(f"{REPO}/The_Institutes_of_Polity_(2)-oe.txt", encoding="utf-8").read()
    allskip = []
    for line in text.splitlines():
        allskip.extend(t for t, _, s in line_skips(line) if s)
    print("institutes skipped:", len(allskip))
    print(" ".join(allskip))
