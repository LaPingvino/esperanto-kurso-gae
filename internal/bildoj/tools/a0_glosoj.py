"""The A0 cards' meanings: checked fixes, and no copies of another language.

usage: python -I a0_glosoj.py SITE_DIR

Rewrites, in place, the definitions of the A0 vocab cards in the seed
(seed/zagr-vortaro.json, seed/ekzercoj-zagr-restructured.json,
seed/zagr-enhavo.json: the cards in SEED_A0) and of every item of
seed/bildvortaro.json (the picture cards and the picture choices, whose
definitions are the picture's alt text). make_seed.py applies the same rules
(clean) when it writes bildvortaro.json, so a regenerated file keeps them.
Run content/builder/bildekzercoj.py afterwards: its items take their meanings
from bildvortaro.json.

Per card, per language:
1. a copy of another language is dropped (except KEEP): the languages and their sources are
   internal/lingvoj's CopiedFrom (read from lingvoj.go), the rule its
   CopySource: the same text as the source language's on the same card.
   The site already treats such a meaning as missing and shows ReVo's;
   dropped, the card no longer lists it as that language's either;
2. text in another script (English in the Lao or Khmer meaning, Khmer in the
   Burmese one) is dropped, the rule of lingvoj.WrongScript;
3. FIXES: (word, lang) -> (the old texts it may replace, the new text),
   checked by hand on 2026-11-29 against ReVo (internal/revo) and an
   independent review (docs/GAPS.md, "A0 meanings"). A fix applies only
   where the card still has one of the old texts, so an edit made since is
   never overwritten. The English fixes also set the flat "definition".

Steps 1 and 2 look at the card as it was, before any fix: a fixed Russian
meaning does not make the Belarusian copy of the old one Belarusian.
"""
import json, os, re, sys, unicodedata

FIXES = {
    ("ami", "ru"): (("любовь",), "любить"),
    ("buŝo", "ru"): (("морда",), "рот"),
    ("dek unu", "ru"): (("одинадцать",), "одиннадцать"),
    ("mem kompreneble", "ru"): (("само собой разумеющееся",), "само собой разумеется, конечно"),
    ("ni diru", "ru"): (("давай скажем",), "скажем, допустим"),
    ("rilate al", "ru"): (("отноcящееся к",), "относительно, в отношении"),
    ("temas pri", "ru"): (("это о",), "речь идёт о"),
    ("ami", "pl"): (("miłość",), "kochać"),
    ("cent", "pl"): (("pięćdziesiąt",), "sto"),
    ("piedo", "pl"): (("piedo",), "stopa"),
    ("ami", "cs"): (("láska",), "milovat"),
    ("temas pri", "cs"): (("je to o",), "jde o"),
    ("ami", "sk"): (("láska",), "milovať"),
    ("ami", "sl"): (("ljubezen",), "ljubiti"),
    ("kanti", "sl"): (("pesem",), "peti"),
    ("lundo", "sl"): (("ponedjeljek",), "ponedeljek"),
    ("pensi", "hr"): (("misao; misliti",), "misliti"),
    ("mil", "hr"): (("tisuću",), "tisuća"),
    ("ĉiel", "hr"): (("svakako",), "na sve načine"),
    ("dek kvin", "en"): (("fiveteen",), "fifteen"),
    ("dek ok", "en"): (("eightteen",), "eighteen"),
    ("kvazaŭ", "fr"): (("pratiquement",), "comme si"),
    ("ĉiel", "fr"): (("de toute manière",), "de toutes les manières"),
    ("verŝajne", "es"): (("al parecer",), "probablemente"),
    ("ami", "pt"): (("amor; amar",), "amar"),
    ("pensi", "pt"): (("pensar; pensamento",), "pensar"),
    ("ol", "pt"): (("ou (comparativo)",), "(do) que"),
    ("ami", "it"): (("amore",), "amare"),
    ("mono", "it"): (("donera",), "soldi, denaro"),
    ("dek sep", "it"): (("diciasette",), "diciassette"),
    ("temas pri", "it"): (("it is about",), "si tratta di"),
    ("viro", "hu"): (("ember",), "férfi"),
    ("ami", "da"): (("kærlighed",), "elske"),
    ("kvardek", "da"): (("fjorten",), "fyrre"),
    ("iri", "da"): (("tage til",), "gå"),
    ("ami", "sv"): (("kärlek; älska",), "älska"),
    ("tro", "sv"): (("allför (mycket)",), "alltför (mycket)"),
    ("nur", "ga"): (("an t-aon",), "amháin"),
    ("dek sep", "el"): (("δεκαπτά",), "δεκαεπτά"),
    ("dek kvar", "el"): (("δεκατέσερεις, δεκατέσσερα",), "δεκατέσσερις, δεκατέσσερα"),
    ("griza", "el"): (("γκριζος-α-ο",), "γκρίζος-α-ο"),
    ("tri", "el"): (("τρείς, τρία",), "τρεις, τρία"),
    ("ami", "he"): (("אהבה",), "לאהוב"),
    ("kvankam", "he"): (("אף על פי כן",), "אף על פי ש, למרות ש"),
    ("ĉar", "he"): (("בגלל",), "כי, מפני ש"),
    ("ami", "ar"): (("حب",), "أحبّ"),
    ("letero", "ar"): (("حرف",), "رسالة"),
    ("tro", "ar"): (("كثيرا",), "أكثر من اللازم"),
    ("ĉies", "ar"): (("كل ما يملكه",), "ملك الجميع"),
    ("ĉiel", "ar"): (("في كل الأحوال",), "بكل الطرق"),
    ("tuj", "ar"): (("للتو",), "فورًا"),
    ("dormi", "ar"): (("نوم",), "نام"),
    ("trinki", "ar"): (("شراب",), "شرب"),
    ("pli", "ar"): (("مقارن) أكثر)",), "أكثر (للمقارنة)"),
    ("verŝajne", "fa"): (("انگار, همانا",), "احتمالاً"),
    ("hodiaŭ", "tr"): (("bugüm",), "bugün"),
    ("dormi", "tr"): (("uyku",), "uyumak"),
    ("dek du", "tr"): (("oniki",), "on iki"),
    ("dek kvar", "tr"): (("ondört",), "on dört"),
    ("dek kvin", "tr"): (("onbeş",), "on beş"),
    ("dek naŭ", "tr"): (("ondokuz",), "on dokuz"),
    ("dek ok", "tr"): (("onsekiz",), "on sekiz"),
    ("dek sep", "tr"): (("onyedi",), "on yedi"),
    ("dek ses", "tr"): (("onaltı",), "on altı"),
    ("dek tri", "tr"): (("onüç",), "on üç"),
    ("dek unu", "tr"): (("onbir",), "on bir"),
    ("ducent", "tr"): (("ikiyüz",), "iki yüz"),
    ("dumil", "tr"): (("ikibin",), "iki bin"),
    ("tricent", "tr"): (("üçyüz",), "üç yüz"),
    ("ami", "id"): (("cinta",), "mencintai"),
    ("ridi", "id"): (("tawa",), "tertawa"),
    ("hieraŭ", "ms"): (("kemalrin",), "semalam"),
    ("sep", "ms"): (("tujuk",), "tujuh"),
    ("jes", "ms"): (("ia",), "ya"),
    ("ankoraŭ", "ms"): (("juga, belum",), "masih"),
    ("rilate al", "ms"): (("mengenal",), "mengenai, berkaitan dengan"),
    ("temas pri", "ms"): (("ia mengenali sebagai",), "ia mengenai"),
    ("ĝi", "ms"): (("dia (unutk binatang atau benda tidak bernyawa)",), "ia (untuk binatang atau benda tidak bernyawa)"),
    ("knabo", "ms"): (("lelaki kecil",), "budak lelaki"),
    ("ni diru", "ms"): (("kita berkata",), "katakanlah"),
    ("ami", "ms"): (("sayang; cinta",), "menyayangi, mencintai"),
    ("ami", "vi"): (("yêu dấu",), "yêu"),
    ("dormi", "vi"): (("đi ngủ",), "ngủ"),
    ("ridi", "vi"): (("cười lên",), "cười"),
    ("verŝajne", "vi"): (("hầu như chắc chắn rằng",), "có lẽ"),
    ("ĉiam", "vi"): (("lúc nào, mọi lúc",), "luôn luôn, mọi lúc"),
    ("ami", "ko"): (("사랑",), "사랑하다"),
    ("kuko", "ko"): (("과자",), "케이크"),
    ("verŝajne", "ko"): (("분명히",), "아마, 아마도"),
    ("ni diru", "ko"): (("어디보자",), "말하자면"),
    ("vidi", "ja"): (("見えている",), "見る"),
    ("kuko", "ja"): (("菓子",), "ケーキ, 菓子"),
    ("verda", "zh"): (("青",), "绿"),
    ("knabo", "zh"): (("小孩",), "男孩"),
    ("kuiri", "zh"): (("煮",), "烹饪, 做饭"),
    ("kuiri", "zh-tw"): (("煮",), "烹飪, 做飯"),
    ("lakto", "th"): (("นำ้นม",), "นม, น้ำนม"),
    ("almenaŭ", "ur"): (("آخر کار",), "کم از کم"),
    ("dormi", "ur"): (("sleep",), "سونا"),
    ("ridi", "ur"): (("مسکرانا",), "ہنسنا"),
    ("ami", "ur"): (("محبت",), "محبت کرنا"),
    ("dek", "km"): (("ទាំងដប់",), "ដប់"),
    ("dek du", "km"): (("ទាំងដប់ពីររូប",), "ដប់ពីរ"),
    ("dek unu", "km"): (("សាវ័កដប់មួយរូប",), "ដប់មួយ"),
    ("kvar", "km"): (("បួននាក់",), "បួន"),
    ("kvin", "km"): (("ប្រាំនាក់",), "ប្រាំ"),
    ("sep", "km"): (("ចំនួនប្រាំពីរ",), "ប្រាំពីរ"),
    ("dek naŭ", "km"): (("ដប់របា",), "ដប់ប្រាំបួន"),
    ("mardo", "km"): (("កាលពីថ្ងៃអង្គារ",), "ថ្ងៃអង្គារ"),
    ("somero", "km"): (("នៅរដូវក្តៅ",), "រដូវក្តៅ"),
    ("printempo", "km"): (("និទាឃរដូវ។",), "និទាឃរដូវ"),
    ("eble", "kk"): (("maybe, мүмкін",), "мүмкін"),
    ("unu", "mg"): ((",isa ,iray", "isa ,iray"), "iray, isa"),
    ("arbo", "tok"): (("tree",), "kasi"),
    ("aŭto", "tok"): (("car",), "tomo tawa"),
    ("buŝo", "tok"): (("mouth",), "uta"),
    ("domo", "tok"): (("house",), "tomo"),
    ("dormi", "tok"): (("to sleep",), "lape"),
    ("iri", "tok"): (("to go",), "tawa"),
    ("knabo", "tok"): (("boy",), "mije lili"),
    ("koro", "tok"): (("heart",), "pilin"),
    ("legi", "tok"): (("to read",), "lukin e lipu"),
    ("letero", "tok"): (("letter",), "lipu"),
    ("manĝi", "tok"): (("to eat",), "moku"),
    ("mano", "tok"): (("hand",), "luka"),
    ("mono", "tok"): (("money",), "mani"),
    ("monto", "tok"): (("mountain",), "nena"),
    ("okulo", "tok"): (("eye",), "oko"),
    ("orelo", "tok"): (("ear",), "kute"),
    ("paroli", "tok"): (("to speak",), "toki"),
    ("pensi", "tok"): (("to think",), "pilin, toki insa"),
    ("piedo", "tok"): (("foot",), "noka"),
    ("skribi", "tok"): (("to write",), "sitelen"),
    ("suno", "tok"): (("sun",), "suno"),
    ("ŝipo", "tok"): (("ship",), "tomo tawa telo"),
    ("trinki", "tok"): (("to drink",), "moku e telo"),
    ("vidi", "tok"): (("to see",), "lukin"),
    ("viro", "tok"): (("man",), "mije"),
    ("ami", "tok"): (("to love",), "olin"),
    ("mi", "tok"): (("I",), "mi"),
    ("vi", "tok"): (("you (can be both singular and plural)",), "sina"),
    ("li", "tok"): (("he",), "ona"),
    ("ŝi", "tok"): (("she",), "ona"),
    ("ĝi", "tok"): (("it",), "ona"),
    ("ili", "tok"): (("they",), "ona"),
    ("eble", "tok"): (("maybe, perhaps",), "ken"),
    ("iomete", "tok"): (("a little",), "lili"),
    ("ĉu ne", "tok"): (("isn't it",), "anu seme?"),
    ("okulo", "ja"): (("eye",), "目"),
    ("ami", "kk"): (("love",), "сүю"),
    ("dormi", "kk"): (("sleep",), "ұйықтау"),
    ("ami", "km"): (("love",), "ស្រឡាញ់"),
    ("dormi", "km"): (("sleep",), "គេង"),
    ("ami", "lo"): (("love",), "ຮັກ"),
    ("dormi", "lo"): (("sleep",), "ນອນ"),
    ("kvardek", "lo"): (("fourty",), "ສີ່ສິບ"),
    ("ami", "my"): (("love",), "ချစ်"),
    ("dormi", "my"): (("sleep",), "အိပ်"),
    ("kvardek", "my"): (("fourty",), "လေးဆယ်"),
    ("ami", "hi"): (("love",), "प्यार करना"),
    ("dormi", "hi"): (("sleep",), "सोना"),
}

# the seed's own A0 cards (live 2026-11-29: level A0, approved, author seed)
SEED_A0 = {
    "voc-familio-avino", "voc-familio-avo", "voc-familio-edzino", "voc-familio-edzo",
    "voc-familio-filino", "voc-familio-filo", "voc-familio-fratino", "voc-familio-frato",
    "voc-familio-infano", "voc-familio-patrino", "voc-familio-patro", "voc-obj-akvo",
    "voc-obj-fenestro", "voc-obj-komputilo", "voc-obj-lampo", "voc-obj-libro", "voc-obj-pano",
    "voc-obj-pordo", "voc-obj-segxo", "voc-obj-tablo", "voc-obj-telefono",
    "vortaro-adverbo-almenaux", "vortaro-adverbo-ambaux", "vortaro-adverbo-ankaux",
    "vortaro-adverbo-ankoraux", "vortaro-adverbo-baldaux", "vortaro-adverbo-do",
    "vortaro-adverbo-ecx", "vortaro-adverbo-hieraux", "vortaro-adverbo-hodiaux",
    "vortaro-adverbo-jam", "vortaro-adverbo-jes", "vortaro-adverbo-kvazaux",
    "vortaro-adverbo-morgaux", "vortaro-adverbo-nun", "vortaro-adverbo-nur", "vortaro-adverbo-plej",
    "vortaro-adverbo-pli", "vortaro-adverbo-plu", "vortaro-adverbo-preskaux",
    "vortaro-adverbo-tamen", "vortaro-adverbo-tre", "vortaro-adverbo-tro", "vortaro-adverbo-tuj",
    "vortaro-cifero-cent", "vortaro-cifero-dek", "vortaro-cifero-dek-du", "vortaro-cifero-dek-kvar",
    "vortaro-cifero-dek-kvin", "vortaro-cifero-dek-naux", "vortaro-cifero-dek-ok",
    "vortaro-cifero-dek-sep", "vortaro-cifero-dek-ses", "vortaro-cifero-dek-tri",
    "vortaro-cifero-dek-unu", "vortaro-cifero-du", "vortaro-cifero-ducent", "vortaro-cifero-dudek",
    "vortaro-cifero-dumil", "vortaro-cifero-kvar", "vortaro-cifero-kvardek", "vortaro-cifero-kvin",
    "vortaro-cifero-mil", "vortaro-cifero-naux", "vortaro-cifero-ok", "vortaro-cifero-sep",
    "vortaro-cifero-ses", "vortaro-cifero-tri", "vortaro-cifero-tricent", "vortaro-cifero-tridek",
    "vortaro-cifero-unu", "vortaro-grava-cxu-ne", "vortaro-grava-eble",
    "vortaro-grava-iom-post-iom", "vortaro-grava-iomete", "vortaro-grava-mem-kompreneble",
    "vortaro-grava-ni-diru", "vortaro-grava-pli-malpli", "vortaro-grava-rilate-al",
    "vortaro-grava-temas-pri", "vortaro-grava-versxajne", "vortaro-koloro-blanka",
    "vortaro-koloro-blua", "vortaro-koloro-bruna", "vortaro-koloro-flava", "vortaro-koloro-griza",
    "vortaro-koloro-nigra", "vortaro-koloro-rugxa", "vortaro-koloro-verda",
    "vortaro-konjunkcio-aux", "vortaro-konjunkcio-cxar", "vortaro-konjunkcio-kaj",
    "vortaro-konjunkcio-ke", "vortaro-konjunkcio-kvankam", "vortaro-konjunkcio-nek",
    "vortaro-konjunkcio-ol", "vortaro-konjunkcio-se", "vortaro-konjunkcio-sed",
    "vortaro-monato-aprilo", "vortaro-monato-auxgusto", "vortaro-monato-decembro",
    "vortaro-monato-februaro", "vortaro-monato-januaro", "vortaro-monato-julio",
    "vortaro-monato-junio", "vortaro-monato-majo", "vortaro-monato-marto",
    "vortaro-monato-novembro", "vortaro-monato-oktobro", "vortaro-monato-septembro",
    "vortaro-pronomo-gxi", "vortaro-pronomo-ili", "vortaro-pronomo-li", "vortaro-pronomo-lia",
    "vortaro-pronomo-mi", "vortaro-pronomo-mia", "vortaro-pronomo-ni", "vortaro-pronomo-oni",
    "vortaro-pronomo-sxi", "vortaro-pronomo-vi", "vortaro-sezono-auxtuno",
    "vortaro-sezono-printempo", "vortaro-sezono-somero", "vortaro-sezono-vintro",
    "vortaro-tabelvorto-cxiam", "vortaro-tabelvorto-cxie", "vortaro-tabelvorto-cxiel",
    "vortaro-tabelvorto-cxies", "vortaro-tabelvorto-cxiu", "vortaro-tabelvorto-iel",
    "vortaro-tagoj-dimancxo", "vortaro-tagoj-jxauxdo", "vortaro-tagoj-lundo", "vortaro-tagoj-mardo",
    "vortaro-tagoj-merkredo", "vortaro-tagoj-sabato", "vortaro-tagoj-vendredo",
}

# Equal to the copy source on the card, but right in this language too
# (checked by the review): kept, though the site still treats them as copies.
KEEP = {
    ("du", "be"), ("cent", "be"), ("mil", "be"), ("teo", "be"), ("domo", "be"), ("mano", "be"),
    ("mi", "be"), ("ni", "be"),
    ("arbo", "ur"), ("blanka", "ur"), ("verda", "ur"), ("du", "ur"), ("preskaŭ", "ur"), ("tuj", "ur"),
    ("aŭ", "ur"), ("se", "ur"),
}

SCRIPTS = {  # unicodedata name prefixes of the non-Latin meaning languages here (lingvoj.go scripts)
    "el": ("GREEK",), "be": ("CYRILLIC",), "kk": ("CYRILLIC",), "ru": ("CYRILLIC",), "uk": ("CYRILLIC",),
    "ar": ("ARABIC",), "fa": ("ARABIC",), "ur": ("ARABIC",), "ku": ("ARABIC",), "he": ("HEBREW",),
    "hi": ("DEVANAGARI",), "th": ("THAI",), "lo": ("LAO",), "km": ("KHMER",), "my": ("MYANMAR",),
    "zh": ("CJK",), "zh-tw": ("CJK",), "ko": ("HANGUL", "CJK"),
    "ja": ("CJK", "HIRAGANA", "KATAKANA"),
}
PAREN = re.compile(r"\([^)]*\)|\[[^\]]*\]")


def wrong_script(text, lang):
    """lingvoj.WrongScript: more than half the letters (outside brackets) not of lang's script."""
    want = SCRIPTS.get(lang, ("LATIN",))
    letters = foreign = 0
    for ch in PAREN.sub("", text):
        if not ch.isalpha():
            continue
        letters += 1
        if not unicodedata.name(ch, "").startswith(want):
            foreign += 1
    return letters > 0 and foreign * 2 > letters


def copied_from(site):
    src = open(os.path.join(site, "internal/lingvoj/lingvoj.go"), encoding="utf-8").read()
    body = re.search(r"var CopiedFrom = map\[string\]\[\]string\{(.*?)\n\}", src, re.S).group(1)
    return {k: re.findall(r'"([^"]+)"', v) for k, v in re.findall(r'"([^"]+)":\s*\{([^}]*)\}', body)}


def clean(word, defs, copies):
    """The card's definitions with copies and wrong-script text dropped and FIXES applied."""
    old = dict(defs)
    out = {}
    for lang, text in old.items():
        t = (text or "").strip()
        if (word, lang) not in KEEP and any(t and t.lower() == (old.get(s) or "").strip().lower() for s in copies.get(lang, [])):
            continue
        if lang != "en" and wrong_script(t, lang):
            continue
        out[lang] = text
    for (w, lang), (olds, new) in FIXES.items():
        if w == word and old.get(lang) in olds:
            out[lang] = new
    return {k: out[k] for k in sorted(out)} if list(old) == sorted(old) else out


def card_word(c):
    return c.get("word") or c.get("bildo") or ""


def main(site):
    copies = copied_from(site)
    changed = 0
    for name, only in (("zagr-vortaro.json", SEED_A0), ("ekzercoj-zagr-restructured.json", SEED_A0),
                       ("zagr-enhavo.json", SEED_A0), ("bildvortaro.json", None)):
        path = os.path.join(site, "seed", name)
        items = json.load(open(path, encoding="utf-8"))
        n = 0
        for x in items:
            c = x.get("Content") or {}
            if (only is not None and x.get("Slug") not in only) or not isinstance(c.get("definitions"), dict):
                continue
            new = clean(card_word(c), c["definitions"], copies)
            if new != c["definitions"]:
                if c.get("definition") and c["definition"] == c["definitions"].get("en") and new.get("en"):
                    c["definition"] = new["en"]
                c["definitions"] = new
                n += 1
        if n:
            # written as it was: the indent, Go's escapes of < > & (the
            # files from cmd/export-seed), the final newline
            raw = open(path, encoding="utf-8").read()
            out = json.dumps(items, ensure_ascii=False, indent=1 if raw.startswith("[\n {") else 2)
            if not any(ch in raw for ch in "<>&"):
                out = out.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            with open(path, "w", encoding="utf-8") as f:
                f.write(out + ("\n" if raw.endswith("\n") else ""))
        print(name, n, "cards changed")
        changed += n
    return changed


if __name__ == "__main__":
    main(sys.argv[1])
