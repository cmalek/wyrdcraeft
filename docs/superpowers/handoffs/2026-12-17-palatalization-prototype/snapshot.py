"""Scratch: dotted-entry Wiktionary snapshot (consensus forms) and scoring of the final rules."""
import collections
import io
import contextlib
import json
import re
import sys
import unicodedata

sys.path.insert(0, "/tmp")
import rules_final as F  # noqa: E402
import rules_v2 as R  # noqa: E402


def load_snapshot():
    masks = collections.defaultdict(set)
    for line in open("/tmp/kaikki_ang.jsonl"):
        e = json.loads(line)
        fs = [unicodedata.normalize("NFC", f.get("form", "")).strip()
              for f in e.get("forms", []) if not R.SKIP & set(f.get("tags", []))]
        fs = [x for x in fs if x and re.fullmatch(r"[^\W\d_]+", x) and re.search("[cgċġCGĊĠ]", x)]
        if not any(c in x.lower() for x in fs for c in "ċġ"):
            continue
        for x in fs:
            ls = R.letters(x)
            key = tuple((a, l) for a, l, _ in ls)
            cg = [i for i, (a, _, _) in enumerate(ls) if a in "cg"]
            masks[key].add(tuple(R.gold_mask(ls)[i] for i in cg))
    return masks


def score(forms):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        wrong = R.score(forms, show=6)
    return buf.getvalue(), wrong


if __name__ == "__main__":
    snap = load_snapshot()
    out, wrong = score(snap)
    print(out)
