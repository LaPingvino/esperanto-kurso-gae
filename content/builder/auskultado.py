"""python content/builder/auskultado.py content/builder

Writes 97-auskultado.json: listening exercises on the word audio
(internal/sonoj, docs/GAPS.md "Listening: word audio"), type listening, in
the kinds of angla.org's Aŭskulti (the play button and the slow one; tiles
when there are options, else a text field):

- auskulti-bildoj-a0: hear a word, choose its picture among four;
- auskulti-vortoj-a0, -a1: hear a word, choose it among four written words
  that sound alike (angla.org's minimal pairs: kato / kapo / kafo);
- auskulti-skribi-a0, -a1: hear a word, type it (x- and h-system accepted,
  eo.TypedEqual).

An item names its recording by word (content.sono), never by file: the site
looks the word up in vortsonoj.json when it makes the page and plays the
file by its Commons id, so neither the page nor the URL gives the answer
away, and a new voice (sonoj.Order) reaches the items untouched. No
content.word or title (the page would show them). The meanings (the
verdict's gloss in the learner's language) are the course's vocab cards'.
Choosing moves no Glicko rating, typing does (handler.MovesRatings)."""
import hashlib, json, os, re, sys, glob

OUT = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SELF = "esperanto-kurso.net (konstruanto)"
CLIPS = json.load(open(os.path.join(ROOT, "internal/sonoj/vortsonoj.json"), encoding="utf-8"))
CLIPS = {c["word"]: c for c in CLIPS if c["source"] == "lingua-libre"}
PICS = {p["word"]: p for p in json.load(open(os.path.join(ROOT, "internal/bildoj/vortbildoj.json"), encoding="utf-8"))}
WORD = re.compile(r"^[a-zĉĝĥĵŝŭ]+$")


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest(), 16)


# ------------------------------------------------------------ the course's words
DEFS, POOL = {}, set()
for f in sorted(glob.glob(os.path.join(ROOT, "seed/*.json")) + glob.glob(os.path.join(ROOT, "content/builder/[0-9]*.json"))):
    if os.path.basename(f).startswith("97-"):
        continue
    try:
        data = json.load(open(f, encoding="utf-8"))
    except ValueError:
        continue
    for x in data if isinstance(data, list) else []:
        if not isinstance(x, dict) or (x.get("Type") or x.get("type")) != "vocab":
            continue
        c = x.get("Content") or x.get("content") or {}
        w = (c.get("word") or "").strip()
        if not w:
            continue
        tags = set(x.get("Tags") or x.get("tags") or [])
        if WORD.match(w) and not tags & {"radiko", "sufikso", "prefikso"}:
            POOL.add(w)  # whole words only: a bare root (flank) is no word to hear
        d = c.get("definitions")
        if isinstance(d, dict) and d and w not in DEFS:
            DEFS[w] = {k: v for k, v in d.items() if isinstance(v, str) and v.strip()}
POOL |= {w for w in CLIPS if WORD.match(w)}


def defs(w):
    """The meanings of the word heard: its card's, else its root card's."""
    if w in DEFS:
        return DEFS[w]
    for r in CLIPS[w].get("roots") or []:
        if r in DEFS:
            return DEFS[r]
    return None


def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1):
            q.append(min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]


# Letters easily heard for one another: a distractor that swaps one of these
# is the minimal pair the ear has to tell apart (angla.org's ship / sheep).
NEAR = [set("cĉŝsz"), set("ĝĵjz"), set("hĥk"), set("bp"), set("dt"), set("gk"), set("vf"),
        set("mn"), set("lr"), set("uŭo"), set("ie"), set("ao")]


def near(a, b):
    if len(a) != len(b):
        return False
    diff = [(x, y) for x, y in zip(a, b) if x != y]
    return len(diff) == 1 and any(diff[0][0] in g and diff[0][1] in g for g in NEAR)


def alike(w):
    """Three real words of the course that sound like w, closest first."""
    cands = []
    for o in POOL:
        if o == w or abs(len(o) - len(w)) > 1:
            continue
        d = lev(o, w)
        if d == 0 or d > 2 or (d == 2 and len(w) < 5):
            continue
        same_end = o[-1] == w[-1]
        cands.append((0 if near(o, w) else d, 0 if same_end else 1, h(w + o), o))
    cands.sort()
    out = [c[3] for c in cands[:3]]
    # Short words: each differs in one sound; longer ones in at most two.
    return out if len(out) == 3 and cands[2][0] <= (1 if len(w) <= 5 else 2) else None


def place(slug, opts):
    """Correct option first in the source; put it at a fixed, slug-derived index."""
    k = h(slug) % len(opts)
    o = opts[1:]
    o.insert(k, opts[0])
    return o, k


items = []


def add(slug, series, label, n, rating, w, content, tags):
    content = dict({"question": content.pop("question"), "sono": w}, **content)
    d = defs(w)
    if d:
        content["definitions"] = d
    items.append({"slug": slug, "type": "listening", "rating": rating, "content": content,
                  "tags": ["auskulti"] + tags, "source": SELF,
                  "series_slug": series, "series_order": n, "series_label": label})


def by_hash(ws, salt):
    return sorted(ws, key=lambda w: h(salt + w))


used = set()

# ---------------------------------------------------------------- A0: the picture
PICTURED = [w for w in CLIPS if w in PICS and not PICS[w].get("set")]


def apart(opts):
    groups = [PICS[o].get("group") for o in opts]
    groups = [g for g in groups if g]
    return len(groups) == len(set(groups))


S, L = "auskulti-bildoj-a0", "Aŭskultu: elektu la bildon (A0)"
n = 0
for w in by_hash(PICTURED, "bildoj"):
    if n == 36:
        break
    topic = PICS[w]["topic"]
    others = [o for o in by_hash([p for p in PICTURED if PICS[p]["topic"] == topic and p != w], w)]
    pick = []
    for o in others:
        if apart([w] + pick + [o]) and lev(o, w) > 1:
            pick.append(o)
        if len(pick) == 3:
            break
    if len(pick) < 3:
        continue
    n += 1
    slug = f"{S}-{n:02d}"
    o, k = place(slug, [w] + pick)
    add(slug, S, L, n, 860 + (n % 5) * 20, w,
        {"question": "Kion vi aŭdas? Elektu la bildon.", "options": o, "correct_index": k, "answer": w, "bildoj": True},
        ["elekti", "bildo", topic])

# ---------------------------------------------------------------- the word among words that sound alike
def vortoj(S, L, count, base, short):
    n = 0
    for w in by_hash([w for w in CLIPS if WORD.match(w) and w not in used and (len(w) <= 5) == short], S):
        if n == count:
            break
        others = alike(w)
        if not others:
            continue
        n += 1
        used.add(w)
        slug = f"{S}-{n:02d}"
        o, k = place(slug, [w] + others)
        add(slug, S, L, n, base + (n % 5) * 20, w,
            {"question": "Kion vi aŭdas? Elektu la vorton.", "options": o, "correct_index": k, "answer": w},
            ["elekti", "sonoj"])
    assert n == count, (S, n)


vortoj("auskulti-vortoj-a0", "Aŭskultu: kiun vorton vi aŭdas? (A0)", 30, 900, True)
vortoj("auskulti-vortoj-a1", "Aŭskultu: kiun vorton vi aŭdas? (A1)", 24, 1060, False)


# ---------------------------------------------------------------- type what you hear
def skribi(S, L, count, base, ok):
    n = 0
    for w in by_hash([w for w in CLIPS if WORD.match(w) and w not in used and ok(w)], S):
        if n == count:
            break
        n += 1
        used.add(w)
        add(f"{S}-{n:02d}", S, L, n, base + (n % 5) * 20, w,
            {"question": "Kion vi aŭdas? Skribu la vorton.", "answer": w}, ["skribi"])
    assert n == count, (S, n)


SUPER = set("ĉĝĥĵŝŭ")
skribi("auskulti-skribi-a0", "Aŭskultu kaj skribu (A0)", 30, 940,
       lambda w: 3 <= len(w) <= 5 and defs(w))
skribi("auskulti-skribi-a1", "Aŭskultu kaj skribu (A1)", 40, 1080,
       lambda w: (len(w) >= 6 or SUPER & set(w)) and len(w) <= 11 and defs(w))

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "97-auskultado.json"), "w", encoding="utf-8") as fh:
    json.dump(items, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
by = {}
for it in items:
    by[it["series_slug"]] = by.get(it["series_slug"], 0) + 1
for k, v in by.items():
    print(f"  {k}: {v}")
print("  no meaning:", sum(1 for it in items if "definitions" not in it["content"]))
print("97-auskultado.json", len(items))
