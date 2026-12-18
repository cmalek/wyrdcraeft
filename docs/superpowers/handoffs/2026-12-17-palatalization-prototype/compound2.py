import sys, json, re, unicodedata, pickle, os
sys.path.insert(0, "/tmp")
import compound as C  # sets up rules and exact (prints a line at import; ignore)
import rules_v2 as R
CACHE = "/tmp/known_bare.pkl"
if os.path.exists(CACHE):
    known = pickle.load(open(CACHE, "rb"))
else:
    known = set()
    for line in open("/tmp/kaikki_ang.jsonl"):
        e = json.loads(line)
        for x in [e.get("word", "")] + [f.get("form", "") for f in e.get("forms", []) if not R.SKIP & set(f.get("tags", []))]:
            x = unicodedata.normalize("NFC", x).strip()
            if x and re.fullmatch(r"[^\W\d_]+", x):
                known.add(tuple(a for a, _, _ in R.letters(x)))
    idx = json.load(open("/Users/cmalek/src/personal/wyrdcraeft/wyrdcraeft/etc/diacritic/oe_bt_macron_index.json"))
    for k in list(idx["unique"]) + list(idx["ambiguous"]):
        known.add(tuple(a for a, _, _ in R.letters(k)))
    pickle.dump(known, open(CACHE, "wb"))
MIN_B = int(sys.argv[1]); MIN_A = int(sys.argv[2])

def compound_mask(key):
    n = len(key)
    for k in range(MIN_A, n - MIN_B + 1):
        b = key[k:]
        a = key[:k]
        if b in C.exact and b != key and tuple(x for x, _ in a) in known:
            am = C.exact[a] if a in C.exact else C.rules_mask(a)
            return am + C.exact[b], C.word_of(a) + "|" + C.word_of(b)
    return None, None

ok_r = ok_c = n = split = 0; gain, loss = [], []
for key, gold in C.exact.items():
    if not any(a in "cg" for a, _ in key): continue
    n += 1
    r = C.rules_mask(key); c, how = compound_mask(key)
    got = c if c is not None else r
    split += c is not None; ok_r += r == gold; ok_c += got == gold
    if r != gold and got == gold: gain.append(how)
    if r == gold and got != gold: loss.append(how)
print(f"known-A MIN_B={MIN_B} MIN_A={MIN_A} split={split} rules={ok_r/n:.2%} rules+compounds={ok_c/n:.2%} gains={len(gain)} losses={len(loss)}")
print(" gains:", " ".join(unicodedata.normalize('NFC', x) for x in gain[::max(1, len(gain)//40)][:40]))
print(" losses:", " ".join(unicodedata.normalize('NFC', x) for x in loss[::max(1, len(loss)//40)][:40]))
