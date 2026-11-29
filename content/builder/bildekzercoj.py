"""python content/builder/bildekzercoj.py content/builder

Writes 96-bildekzercoj.json: picture exercises past A0 (docs/GAPS.md, gap 5),
A1-A2, type image. Only the site's own word pictures
(internal/bildoj/vortbildoj.json), each with its source, author and licence
recorded there and credited on /fontoj (OpenMoji CC BY-SA 4.0; the family
tree, our own CC0, is left out: its pictures need their set). An item names
its picture by word (content.bildo, or the words of its options), never by
file, so the picture's URL never spells the answer.

A0 already has the picture with Esperanto words to choose from (the
bildoj-* series of seed/bildvortaro.json). These go on from there:

- bildoj-skribi-a1: the picture; type its word (spelling, ĉ ĝ ĥ ĵ ŝ ŭ);
- bildoj-elekti-a1: a word; choose its picture among four;
- bildoj-frazoj-a2: the picture and a sentence; type the word in the form the
  sentence needs (-n, -j, -as/-is/-os, adjective agreement, per + nominative);
- bildoj-enigmoj-a2: a riddle in Esperanto; choose its picture among four.

Pictures of one `group` (too alike) are never options together. The meanings
(definitions, the verdict's gloss in the learner's language) are the A0
cards' (seed/bildvortaro.json)."""
import hashlib, json, os, sys

OUT = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SELF = "esperanto-kurso.net (konstruanto)"
PICS = {p["word"]: p for p in json.load(open(os.path.join(ROOT, "internal/bildoj/vortbildoj.json"), encoding="utf-8"))}
DEFS = {}
for x in json.load(open(os.path.join(ROOT, "seed/bildvortaro.json"), encoding="utf-8")):
    if x["Type"] == "vocab" and x["Content"].get("definitions"):
        DEFS[x["Content"]["word"]] = x["Content"]["definitions"]

for w, p in PICS.items():
    assert p["license"] in ("CC BY-SA 4.0", "CC0 1.0") and p["source"] and p["author"], w
    assert os.path.exists(os.path.join(ROOT, "static/bildoj", p["file"])), w


def pic(w):
    """The word's picture row; only licensed, non-set pictures are used."""
    p = PICS[w]
    assert not p.get("set"), (w, "a set picture needs its set")
    return p


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest(), 16)


def place(slug, opts):
    """Correct option first in the source; put it at a fixed, slug-derived index."""
    k = h(slug) % len(opts)
    o = opts[1:]
    o.insert(k, opts[0])
    return o, k


def apart(opts):
    """No two options of one group (pictures too alike to tell apart)."""
    groups = [pic(o).get("group") for o in opts]
    groups = [g for g in groups if g]
    return len(groups) == len(set(groups))


items = []


def add(slug, series, label, n, rating, content, tags):
    w = content.get("bildo") or content["answer"]
    if w in DEFS and "definitions" not in content:
        content["definitions"] = DEFS[w]
    items.append({"slug": slug, "type": "image", "rating": rating, "content": content,
                  "tags": ["bildo"] + tags, "source": SELF,
                  "series_slug": series, "series_order": n, "series_label": label})


def choice(slug, series, label, n, rating, q, right, wrong, tags):
    opts = [right] + list(wrong)
    assert len(opts) == 4 and len(set(opts)) == 4 and apart(opts), (slug, opts)
    o, k = place(slug, opts)
    add(slug, series, label, n, rating,
        {"question": q, "options": o, "correct_index": k, "answer": right}, tags)


# ---------------------------------------------------------------- A1: write the word
# word, other accepted answers (synonyms the picture also shows)
SKRIBI = [
    ("seĝo", []), ("fenestro", []), ("pordo", []), ("horloĝo", ["vekhorloĝo", "vekilo"]),
    ("ŝlosilo", []), ("aŭto", ["aŭtomobilo"]), ("biciklo", []), ("ŝipo", []),
    ("trajno", []), ("aviadilo", []), ("buso", ["aŭtobuso"]), ("ŝuo", []),
    ("ĉapelo", []), ("pilko", ["piedpilko", "futbalpilko"]), ("kulero", []), ("tranĉilo", []),
    ("hundo", []), ("kato", []), ("ĉevalo", []), ("ŝafo", ["ŝafino"]),
    ("porko", []), ("muso", []), ("urso", []), ("fiŝo", []),
    ("pomo", []), ("banano", []), ("fromaĝo", []), ("ovo", []),
    ("kuko", ["torto"]), ("glaciaĵo", []), ("arbo", []), ("nubo", []),
    ("luno", ["duonluno"]), ("stelo", []), ("fajro", ["flamo"]), ("ŝtono", ["roko"]),
    ("nazo", []), ("buŝo", ["lipoj"]), ("dento", []), ("piedo", []),
]
S, L = "bildoj-skribi-a1", "Bildoj: skribu la vorton (A1)"
for n, (w, alts) in enumerate(SKRIBI, 1):
    pic(w)
    add(f"{S}-{n:02d}", S, L, n, 1080 + (n % 5) * 20,
        {"question": "Kio estas sur la bildo? Skribu la vorton.", "bildo": w, "answer": w,
         "alternatives": ["la " + w] + alts + ["la " + a for a in alts]},
        ["skribi", pic(w)["topic"]])

# ---------------------------------------------------------------- A1: choose the picture
# word, three others of its topic to choose from
ELEKTI = [
    ("kato", ["hundo", "muso", "kuniklo"]), ("birdo", ["fiŝo", "abelo", "rano"]),
    ("bovino", ["ĉevalo", "porko", "ŝafo"]), ("leono", ["urso", "simio", "elefanto"]),
    ("serpento", ["testudo", "rano", "papilio"]), ("kokino", ["porko", "ŝafo", "kato"]),
    ("pano", ["kuko", "fromaĝo", "ovo"]), ("frago", ["tomato", "pomo", "vinbero"]),
    ("citrono", ["banano", "oranĝo", "pomo"]), ("karoto", ["terpomo", "tomato", "banano"]),
    ("viando", ["fromaĝo", "pano", "ovo"]), ("libro", ["letero", "komputilo", "telefono"]),
    ("domo", ["pordo", "arbo", "aŭto"]), ("ombrelo", ["ĉapelo", "ŝuo", "robo"]),
    ("ĉemizo", ["robo", "ĉapelo", "ŝuo"]), ("krajono", ["kulero", "tranĉilo", "ŝlosilo"]),
    ("mano", ["piedo", "kruro", "nazo"]), ("okulo", ["orelo", "buŝo", "nazo"]),
    ("suno", ["luno", "stelo", "nubo"]), ("monto", ["maro", "arbo", "ŝtono"]),
    ("ruĝa", ["blua", "verda", "flava"]), ("verda", ["bruna", "viola", "griza"]),
    ("naĝi", ["kuri", "danci", "kuiri"]), ("plori", ["dormi", "pensi", "kanti"]),
]
S, L = "bildoj-elekti-a1", "Bildoj: elektu la bildon (A1)"
for n, (w, others) in enumerate(ELEKTI, 1):
    choice(f"{S}-{n:02d}", S, L, n, 1030 + (n % 5) * 20,
           f"Kiu bildo estas „{w}“?", w, others, ["elekti", pic(w)["topic"]])

# ---------------------------------------------------------------- A2: the word in a sentence
# picture, sentence (one ___), answer, other accepted answers, hint
FRAZOJ = [
    ("hundo", "Mi vidas ___.", "hundon", ["la hundon"], "objekto: -n"),
    ("pomo", "Mi manĝas ___.", "pomon", ["la pomon"], "objekto: -n"),
    ("kafo", "Matene mi trinkas ___.", "kafon", ["teon"], "objekto: -n"),
    ("biciklo", "Mia frato havas novan ___.", "biciklon", [], "objekto: -n, kiel „novan“"),
    ("ŝlosilo", "Mi ne trovas mian ___!", "ŝlosilon", [], "objekto: -n, kiel „mian“"),
    ("libro", "Ŝi legas interesan ___.", "libron", [], "objekto: -n, kiel „interesan“"),
    ("floro", "En la ĝardeno estas multaj ___.", "floroj", [], "pluralo: -j"),
    ("stelo", "Nokte oni vidas multajn ___.", "stelojn", [], "pluralo kaj objekto: -jn"),
    ("ovo", "Por la kuko mi bezonas tri ___.", "ovojn", [], "pluralo kaj objekto: -jn"),
    ("banano", "La simio manĝas du ___.", "bananojn", [], "pluralo kaj objekto: -jn"),
    ("arbo", "Apud nia domo kreskas du altaj ___.", "arboj", [], "pluralo: -j (subjekto, sen -n)"),
    ("ŝuo", "Miaj ___ estas malpuraj.", "ŝuoj", [], "pluralo: -j, kiel „miaj“"),
    ("naĝi", "Nun, somere, mi ofte ___ en la maro.", "naĝas", [], "kutimo, nun: -as"),
    ("kuri", "Li ___ al la buso, ĉar li malfruas.", "kuras", [], "nun: -as"),
    ("dormi", "Silentu! La bebo nun ___.", "dormas", [], "nun: -as"),
    ("kanti", "Hieraŭ ŝi ___ en la koncerto.", "kantis", [], "pasinteco: -is"),
    ("danci", "Ĉe la festo hieraŭ ni ___ la tutan nokton.", "dancis", [], "pasinteco: -is"),
    ("kuiri", "Morgaŭ mi ___ la vespermanĝon.", "kuiros", ["preparos"], "estonteco: -os"),
    ("plori", "Kial la infano ___ nun?", "ploras", [], "nun: -as"),
    ("ridi", "La ŝerco estis tre amuza, kaj ĉiuj ___.", "ridis", ["ridegis"], "pasinteco: -is"),
    ("skribi", "Nun mi ___ leteron al mia avino.", "skribas", [], "nun: -as"),
    ("pluvo", "Hodiaŭ ___, do prenu ombrelon!", "pluvas", ["pluvos"], "verbo el pluv-: -as"),
    ("neĝo", "Vintre en Finnlando ofte ___.", "neĝas", ["neĝis"], "verbo el neĝ-: -as"),
    ("ruĝa", "Mi aĉetis ___ ĉemizon.", "ruĝan", [], "a-vorto kiel „ĉemizon“: -n"),
    ("verda", "Printempe la arboj estas ___.", "verdaj", [], "a-vorto kiel „arboj“: -j"),
    ("blua", "Ŝi havas ___ okulojn.", "bluajn", [], "a-vorto kiel „okulojn“: -jn"),
    ("flava", "La citrono estas ___.", "flava", [], "a-vorto post „estas“: sen -n"),
    ("nigra", "Mia kato estas tute ___.", "nigra", [], "a-vorto post „estas“: sen -n"),
    ("tri", "En la ĉambro estas ___ seĝoj.", "tri", ["3"], "nombro: sen finaĵo"),
    ("kvin", "Ĉiu mano havas ___ fingrojn.", "kvin", ["5"], "nombro: sen finaĵo"),
    ("aŭto", "Ni veturas al la maro per ___.", "aŭto", ["la aŭto", "aŭtomobilo", "la aŭtomobilo"], "post prepozicio: sen -n"),
    ("trajno", "Mi vojaĝas al Berlino per ___.", "trajno", ["la trajno"], "post prepozicio: sen -n"),
    ("lito", "La kato dormas sur la ___.", "lito", [], "loko: sen -n"),
    ("seĝo", "De la planko la kato saltas sur la ___.", "seĝon", [], "direkto: -n"),
]
S, L = "bildoj-frazoj-a2", "Bildoj en frazoj (A2)"
for n, (w, q, a, alts, hint) in enumerate(FRAZOJ, 1):
    pic(w)
    assert q.count("___") == 1 and "____" not in q, q
    c = {"question": q, "bildo": w, "answer": a, "hint": hint}
    if alts:
        c["alternatives"] = alts
    add(f"{S}-{n:02d}", S, L, n, 1260 + (n % 5) * 20, c, ["gramatiko", pic(w)["topic"]])

# ---------------------------------------------------------------- A2: riddles
ENIGMOJ = [
    ("Ĝi estas besto. Ĝi diras „miaŭ“ kaj ŝatas lakton.", "kato", ["hundo", "muso", "birdo"]),
    ("Ĝi estas granda griza besto kun tre longa nazo.", "elefanto", ["urso", "ĉevalo", "porko"]),
    ("Ĝi estas flava kaj longa frukto. Simioj ŝatas ĝin.", "banano", ["citrono", "pomo", "frago"]),
    ("Per ĝi oni malfermas kaj ŝlosas pordon.", "ŝlosilo", ["kulero", "krajono", "telefono"]),
    ("Ĝi estas blanka kaj falas el la ĉielo, kiam estas tre malvarme.", "neĝo", ["pluvo", "suno", "stelo"]),
    ("Per ĝi oni manĝas supon.", "kulero", ["tranĉilo", "krajono", "ŝlosilo"]),
    ("Ĝi havas du radojn, kaj oni veturas per ĝi sen motoro.", "biciklo", ["aŭto", "buso", "trajno"]),
    ("Ĝi flugas alte en la ĉielo kaj portas homojn al aliaj landoj.", "aviadilo", ["ŝipo", "trajno", "buso"]),
    ("Ĝi brilas nokte en la ĉielo. Foje ĝi estas ronda, foje ne.", "luno", ["suno", "fajro", "nubo"]),
    ("Per ĝi oni aŭdas.", "orelo", ["okulo", "nazo", "buŝo"]),
    ("Ĝi estas tre varma kaj donas lumon. Ne tuŝu ĝin!", "fajro", ["ŝtono", "arbo", "monto"]),
    ("Ĝi kreskas en la tero kaj estas oranĝkolora. Kunikloj ŝatas ĝin.", "karoto", ["tomato", "terpomo", "pomo"]),
    ("En ĝi oni dormas nokte.", "lito", ["seĝo", "fenestro", "pordo"]),
    ("Ĝi estas malgranda, flava kaj nigra besto, kiu faras mielon.", "abelo", ["papilio", "rano", "muso"]),
    ("Ĝi vivas en la akvo kaj ne havas krurojn.", "fiŝo", ["testudo", "rano", "kato"]),
    ("Oni portas ĝin sur la kapo.", "ĉapelo", ["ŝuo", "ĉemizo", "robo"]),
    ("Ĝi estas blanka trinkaĵo, kaj ĝi venas de bovino.", "lakto", ["pano", "pomo", "ovo"]),
    ("Ĝi estas la koloro de la ĉielo, kiam la vetero estas bela.", "blua", ["ruĝa", "verda", "nigra"]),
    ("Oni tenas ĝin super la kapo, kiam pluvas, por resti seka.", "ombrelo", ["libro", "pilko", "kulero"]),
    ("Ĝi montras, kioma horo estas.", "horloĝo", ["libro", "seĝo", "pilko"]),
]
S, L = "bildoj-enigmoj-a2", "Bildoj: enigmoj (A2)"
for n, (q, w, others) in enumerate(ENIGMOJ, 1):
    choice(f"{S}-{n:02d}", S, L, n, 1260 + (n % 5) * 20, q, w, others, ["enigmo", "kompreno", pic(w)["topic"]])

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "96-bildekzercoj.json"), "w", encoding="utf-8") as fh:
    json.dump(items, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
by = {}
for it in items:
    by[it["series_slug"]] = by.get(it["series_slug"], 0) + 1
for k, v in by.items():
    print(f"  {k}: {v}")
lic = {}
for it in items:
    for w in it["content"].get("options") or [it["content"]["bildo"]]:
        lic[PICS[w]["license"]] = lic.get(PICS[w]["license"], set()) | {w}
print("  pictures:", {k: len(v) for k, v in lic.items()})
print("96-bildekzercoj.json", len(items))
