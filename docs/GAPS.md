# The course's gaps (2026-11-25)

Measured on the seed files in `seed/` (the export from March 2026 and the older seed files: 1,633 distinct items),
not on the live Datastore, which may have grown since. Once the builder API is
deployed, `scripts/builder.sh read` gives the live outline; re-check this page
against it.

The level of an item is its Glicko rating (`content.go cefrToRatingRange`):
A0 < 1000 ≤ A1 < 1200 ≤ A2 < 1400 ≤ B1 < 1600 ≤ B2 < 1800 ≤ C1 < 2000 ≤ C2. The
series browser files a series under the level of its first item.

**Esperanto first, then English.** esperanto-kurso.net is now step one of a
path: after it comes the English course for Esperanto speakers (angla.org).
That course explains English in Esperanto, so this course must teach every
grammar term and grammar point it relies on. The English course's agent will
write a PREREQS.md; until it arrives, the priority here is the core terminology
and grammar an Esperanto-language grammar of English needs: verb tenses and
moods, participles, the accusative, correlatives, word-building affixes, and
the grammar terms themselves.

## What there is

| Level | Readings | Fill-in | Multiple choice | Vocab | Video | Phrasebook |
|---|---:|---:|---:|---:|---:|---:|
| A0 | 3 | – | – | 141 | 3 | – |
| A1 | 5 | 23 | 2 | 386 | 14 | – |
| A2 | 5 | 21 | 5 | 14 | 16 | 2 |
| B1 | 40 | 20 | – | 693 | – | – |
| B2 | 13 | – | – | 34 | – | – |
| C1 | 5 | – | – | 188 | – | – |
| C2 | **0** | **0** | **0** | **0** | – | – |

(1,633 distinct items: the seed files overlap, so each slug is counted once,
with the rating of the March export, `ekzercoj-zagr-restructured.json`.)

Series: the Zagreb method (12 lessons, 4–8 fill-ins each), vocab lists
(roots, correlatives, prepositions, affixes, numbers, days, months, colours),
the Fundamenta Ekzercaro (31 readings), PMEG excerpts (9), literature
excerpts (8, B1–C1), Mazi and Pasporto videos, two articles (C1).

## The gaps

1. **No C2 at all**, and nothing interactive above B1. B2, C1 and C2 have
   only readings and vocab cards: there is not one exercise with an answer to
   check. 71 interactive items in all (64 fill-ins and 7 multiple choice, A1–B1), against 1,456 vocab cards.
2. **Grammar terminology is missing**, and the English course needs it most.
   Of the ~50 core terms (substantivo, verbo, akuzativo, participo,
   infinitivo, subjekto, objekto, tenso, modo, pasivo, komparativo,
   subfrazo…) only five are in the vocab: sufikso, radiko, finaĵo, silabo,
   ununombro.
3. **Grammar points are explained (PMEG readings) but never practised:**
   - correlatives: 90 vocab cards, no exercise that uses one in a sentence;
   - participles: one PMEG reading (C1), no exercise; nothing on -anta/-inta/
     -onta vs -ata/-ita/-ota, the e-participle (manĝinte), participle nouns
     (lernanto, arestito);
   - the accusative of direction (sur la tablon, hejmen, Parizon): one
     multiple choice (gramatiko-mc-05) touches it;
   - verb tenses and moods, and relative tense in reported speech ("li diris,
     ke li venos"), which an English course for Esperanto speakers leans on;
   - affixes: 54 vocab cards for the affixes, no exercise in forming words.
4. **Nuance and register (C1–C2):** si/lia, ja, de/da, ol/kiel, ju…des,
   kvankam/malgraŭ, aspect with ek- and -ad-, poetic elision — not taught.
5. **Exercise kinds:** ~~no image items, only 2 phrasebook items (and those
   ask in English)~~ (closed 2026-11-29: *Frazaro* and four picture series,
   below; the two old cards are retired from `seed/`, the new series covers
   them); word audio since 2026-11-29 (Lingua Libre recordings on the A0–A1
   vocab cards, *Listening: word audio* below); listening exercises since
   2026-11-29 (160 items, five series, *Listening exercises* below).
6. **Vocab without meanings:** 335 vocab cards have no definition in any
   language (auto-made from literature readings: Zamenhof's speeches 97,
   Privat 87, PMEG 78, Grimm/Kabe 46, others 27). Since the Reta Vortaro
   extract (internal/revo), 327 of them show ReVo's meaning (in the learner's
   language where ReVo has it, else English); 8 only link to ReVo's search.
   Many cards' generated definitions are copies of another language
   (Romanian and Swahili = French, Belarusian = Russian, Kurdish = Persian,
   Hindi, Lao, Burmese, Yoruba, Toki Pona… = English); the site now treats
   those as missing and shows ReVo's translation instead. On the A0 cards
   the copies are now gone altogether (*A0 meanings*, below).
7. **Topics:** ~~no everyday-situation series past A2~~ (closed 2026-11-28:
   *Ĉiutagaj situacioj*, below); ~~no Esperanto culture/history series
   beyond a few readings~~ (closed 2026-11-29: *Kulturo kaj historio*,
   below).

## Prerequisites of the English course (2026-11-26)

`~/Projects/angla-kurso/PREREQS.md` lists the Esperanto words, terms and
constructions the English course (angla.org) uses, each with the level by which
this course should have taught it. Its ~193 rows, deduplicated (prezenco/
pasinteco/futuro appear five times; a row listed at two levels counts at the
lower one), are 157 units: A1 15, A2 35, B1 59, B2 32, C1 16.

Rule: a unit is taught when every word of it has a vocab card, or appears in an
exercise (fill-in or multiple choice), at or below the unit's level. A reading
alone does not count; an incidental hit in an exercise was checked by hand
(e.g. "oni" in gramatiko-mc-01 is not oni-as-passive). Measured on the live
course (`scripts/builder.sh read`, approved items, texts from seed/ and
content/builder/).

| Level | Before | After |
|---|---:|---:|
| A1 | 1/15 | **15/15** |
| A2 | 1/35 | **35/35** |
| B1 | 9/59 | **59/59** |
| B2 | 1/32 | 3/32 |
| C1 | 0/16 | 1/16 |

Before, most of the missing units were not missing altogether: they were
taught too late. The grammar-term cards sat at B1 where the English course
needs them at A1/A2, as did reading-word cards (voc-auto-silabo, -sufikso,
-duono B1; -laciga, -triono, -ĉefverbo B2; -apostrofo, -vorteto C1).

What was added (`content/builder/70-prereqs.json`, made by
`content/builder/prereqs.py`, 174 items, live):

- **112 vocab cards**, each with an Esperanto definition (`definitions.eo`,
  shown on the Esperanto interface where Reta Vortaro has none) and
  en/nl/de/fr/es: everyday words A1/A2/B1 (`vortaro-cxiutagaj-a1/-a2/-b1`: 17,
  22, 36) and language terms (`vortaro-lingvaj-terminoj-a1/-a2/-b1`: 3, 13, 21).
  None of these words has a picture in internal/bildoj; the ones with a
  picture (bebo, buso, biciklo, fiŝo, supo, naĝi, dento, hospitalo) were
  already A0 picture cards.
- **62 exercises** in three series (`gramatiko-prereqs-a1/-a2/-b1-ekz`: 9, 30,
  23): clock time, dates with -n, -ad- for past habits, de + duration, oni for
  the English passive, -n of direction, accusative of measure and time,
  ordinals and fractions, the terms (affix, syllable and stress, question word,
  main clause, word order, apostrophe, voiced/voiceless, present tense);
  tiel/tia…ke, facile + -ebla, -ig- "have it done", estas/estos -inta, Se nur
  …-us!, ĵus + -inta, unu la alian, helper/main verb, particle, direct/indirect
  speech and questions, countable, subordinating conjunction, reflexive,
  stative, false friend, concession. The cards that sat too late but are not
  the builder's (voc-auto-*) are taught at the right level by these exercises.
- **11 grammar-term cards re-rated** to the level PREREQS needs
  (`TERM_RATING` in make.py): prononco, vokalo, konsonanto to A1; afikso,
  prefikso, akcento, akuzativo, demandvorto, vortordo, subfrazo, prezenco to A2.

An independent review checked the Esperanto and the answer ambiguity; its
fixes are in (agreement in the laciga item, malfermita/fermita, tian without an
adjective, "jam de kvin jaroj", the perfekto and akordo definitions, and more).

**Left for later (B2 and C1, 44 units):** B2: akademia/ĵurnalista/oficiala,
aktuale, analizo, tendenco, aserto, demonstrativo, ekstrema, eventuale, fleksii,
forpasi, idiomo (the course has idiomaĵo), IFA, intonacio, kadro, kiel ajn + -u,
kongrui, konsekvenca, estus -inta, latinida, malnovstila, mildigi, perverba
priskribo, prudenta, referenco, rigide, rondigi, seniluziigi, ol lia/sia,
slango, verboj de percepto. C1: kiom ajn, anstataŭigo, inversio, arkaika,
elipso, fonemo, gradigebla, konata/nova informo, kalko, kohero, konverto,
nominaligo, paralelismo/ritmo/retoriko, registro, ŝvao.

## What the builder has added (content/builder/, 218 items, live)

The first 190 items were loaded and published on 2026-11-25; the
Krestomatio set (28) follows. `scripts/builder.sh load content/builder`
reloads everything (updates keep status and learned ratings).

**The old texts are not C2.** Their vocabulary is a century old, and Glicko
would pull them down anyway (Joop). So they sit by kind, not by level, and
start at an honest B2/C1 that the attempts then settle:

- **Fundamentaj dokumentoj pri Esperanto** (`fundamentaj-dokumentoj`):
  Zamenhof's *Antaŭparolo* of the Fundamento (1905, start C1), his *Letero
  pri la deveno de Esperanto* (to Borovko, c. 1895, B2), *Esenco kaj
  estonteco de la ideo de lingvo internacia* (1900, C1), the Bulonja
  Deklaracio (1905, B2) and *La Espero* (B2), with 46 exercises.
- **Klasikaĵoj de la literaturo** (`literaturaj-klasikajxoj`): Gogol's *La
  Revizoro*, transl. Zamenhof (1907, C1), and Mickiewicz's *Sinjoro Tadeo*,
  transl. Grabowski (1918, C1), with 12 exercises.
- **Fundamenta Krestomatio: scienco kaj eseoj** (`krestomatio-scienco`):
  *La loĝejoj de la termitoj* (natural history), L. Einstein's lecture on the
  history of world-language projects (1884), *Kronika katara konjunktivito*
  (ophthalmology, after E. Fuchs) and L.-J. Gruey's *La sunhorloĝo en Dijon*
  (astronomy), B2–C1, with 24 exercises.
- **Nuancoj de la lingvo** (C1): 10 questions (ja, ol, si/lia, de/da,
  kvankam, ek-, ne povas ne, tro…por, poetic elision).

Item slugs stayed as first published (`c2-…`, `c1-…`), so stars are kept;
only series, labels and ratings moved (`rerate`, docs/BUILDER.md).

- **Grammar series (A2–B2), self-written:** correlatives (14), participles
  (10), the accusative of direction (8), tenses and moods with relative tense
  (11), word-building affixes (18), grammar terms in use (12).
- **Vocab:** 54 grammar terms with en/nl/de/fr/es meanings.

### Sources and licences

All from Esperanto Wikisource (eo.wikisource.org), fetched 2026-11-25, as
public domain:

| Text | Author / translator (died) | Page | Revision |
|---|---|---|---|
| Fundamento de Esperanto, Antaŭparolo (1905) | Zamenhof (1917) | Fundamento_de_Esperanto/Antaŭparolo | 65022 |
| Letero pri la deveno de Esperanto | Zamenhof (1917); translated from Russian, translator not named in Lingvaj Respondoj (1925) | Lingvaj_Respondoj_(1925)/Letero_pri_la_deveno_de_Esperanto | 65766 |
| Esenco kaj estonteco… (1900), in Fundamenta Krestomatio (1903) | Zamenhof (1917) | Fundamenta_Krestomatio_(1903)/Esenco_kaj_estonteco_de_la_ideo_de_lingvo_internacia | 65280 |
| La Revizoro, akto unua (1907) | Gogol (1852), transl. Zamenhof (1917) | La_Revizoro/Akto_unua | 89777 |
| Sinjoro Tadeo, Libro I (1918) | Mickiewicz (1855), transl. Antoni Grabowski (1921) | Sinjoro_Tadeo/Libro_I | 58617 |
| Bulonja deklaracio (1905) | Zamenhof and the 1st World Congress | Bulonja_deklaracio | 68280 |
| La Espero, in Fundamenta Krestomatio (1903) | Zamenhof (1917) | Fundamenta_Krestomatio_(1903)/La_espero | 68501 |
| La loĝejoj de la termitoj, in Fundamenta Krestomatio (1903) | author not named | Fundamenta_Krestomatio_(1903)/La_loĝejoj_de_la_termitoj | 65247 |
| Al la historio de la provoj de lingvoj tutmondaj (lecture 1884) | Leopold Einstein (1890); translator not named | Fundamenta_Krestomatio_(1903)/Al_la_historio_de_la_provoj_… | 68536 |
| Kronika katara konjunktivito | after Ernst Fuchs (1930); translator not named | Fundamenta_Krestomatio_(1903)/Kronika_katara_konjunktivito | 65249 |
| La sunhorloĝo en Dijon | L.-J. Gruey (1902) | Fundamenta_Krestomatio_(1903)/La_sunhorloĝo_en_Dijon | 68503 |

Unnamed authors and translators: a work published anonymously is protected
for 70 years from publication (EU term directive, art. 1(3)), so these, all
published by 1903 (the Borovko letter by 1925), are public domain.

(Revision: of the wrapper page; the text itself is transcluded from the scan's Paĝo: pages.)

Each reading's `content.source_url` and `content.license` hold its page and
status; `content.note` says what was cut or changed. Changes: typography
modernised (quotation marks, no space before : ; ! ?), line breaks of the
scan joined, footnote and verse numbers removed, two OCR errors in *Esenco*
fixed (samlempuloj → samtempuloj, "iras. kiel" → "iras, kiel"). The Revizoro
has a one-line introduction and the Letter a note on the two Russian shop
signs, both marked as the site's own. (Grabowski died in 1921, not 1930 as the
brief had it; PD either way. Death dates checked on Esperanto Wikipedia. Hamlet, transl. Zamenhof, would have been a good
C2 text but Wikisource has act III untranscribed.)

## Everyday situations past A2 (2026-11-28, gap 7)

`content/builder/80-ciutage.json`, made by `content/builder/ciutage.py`
(self-written, no copied text), 114 items. The readings are one series,
`ciutagaj-situacioj` ("Ĉiutagaj situacioj (B1–B2)"). Each reading has its
own exercise series, `<slug>-ekz`, hung under it with `series_parent`. These
are fill-ins and multiple choice: comprehension, the words of the situation,
and register (polite and blunt, formal and friendly).

| Topic | Reading (start) | Exercises |
|---|---|---:|
| Health | `ciutage-kuracisto` at the doctor (B1) | 8 |
| | `ciutage-apoteko` pharmacy (B1) | 8 |
| Work | `ciutage-laborintervjuo` job interview (B2) | 9 |
| | `ciutage-oficejo` at the office (B1) | 8 |
| | `ciutage-retletero-kolego` email to a colleague, and the reply (B1) | 8 |
| Travel | `ciutage-stacidomo` station, cancelled train (B1) | 8 |
| | `ciutage-hotelo` hotel (B1) | 8 |
| | `ciutage-perdita-pakajxo` lost luggage (B2) | 9 |
| Official letters | `ciutage-plendo` complaint (B2) | 9 |
| | `ciutage-formala-peto` formal request to the city (B2) | 9 |
| Discussion | `ciutage-diskuto` agreeing and disagreeing politely (B2) | 9 |
| | `ciutage-argumento` an argued opinion: reasons, counter-argument, conclusion (B2) | 9 |

The starting ratings are the middle of B1 (1500) or B2 (1700), and each
series opens at its level. Glicko settles them. Every word was checked with
`legvortoj.Valid` (ReVo). An independent review checked the Esperanto, answer
ambiguity and the answer keys, and its fixes are in. Among them: pagas la
kostojn, pruntedoni (not the two-way prunti), mezgranda, "Mi esperas baldaŭ
ricevi vian respondon" (not the "aŭdi de vi" calque), the formal request kept
in -us throughout, and four A1–A2 items lifted to B1.

## Esperanto culture and history (2026-11-29, gap 7)

`content/builder/90-kulturo.json`, made by `content/builder/kulturo.py`
(self-written, no copied text), 107 items. The readings are one series,
`kulturo-kaj-historio` ("Kulturo kaj historio de Esperanto (B1–C1)"), each
with its own exercise series `<slug>-ekz` under it (`series_parent`):
comprehension multiple choice and one-word fill-ins.

| Reading (start) | Topic | Exercises |
|---|---|---:|
| `kulturo-zamenhof` (B1) | Zamenhof and the Unua Libro (1887) | 8 |
| `kulturo-bulonjo` (B1) | Boulogne 1905 and the congress tradition | 9 |
| `kulturo-fundamento` (B2) | the Fundamento, the Lingva Komitato and the Akademio | 9 |
| `kulturo-uea-tejo` (B2) | UEA, delegitoj, TEJO, IJK | 9 |
| `kulturo-persekutoj` (C1) | persecution under Hitler and Stalin | 9 |
| `kulturo-unesko` (C1) | the UNESCO resolutions of 1954 and 1985 | 9 |
| `kulturo-literaturo` (C1) | Kalocsay, Baghy, Schwartz, Auld | 9 |
| `kulturo-muziko-vojagxoj` (B1) | Vinilkosmo and Pasporta Servo | 8 |
| `kulturo-komunumoj` (B2) | Brazil (the spiritists) and China (El Popola Ĉinio) | 9 |
| `kulturo-reto` (B1) | Vikipedio, lernu!, Duolingo | 8 |
| `kulturo-denaskuloj` (B2) | native speakers | 9 |

Facts were checked on 2026-11-28/29 against the sources named in comments
above each reading in `kulturo.py`: mostly English and Esperanto Wikipedia
(the articles on Zamenhof, the Unua Libro, the first and later congresses,
the Fundamento, the Lingva Komitato and Akademio, UEA, TEJO, Drezen, SEU,
Adam and Lidia Zamenhof, the Montevideo Resolution, Lapenna, the four
writers, Vinilkosmo, Pasporta Servo, the Brazilian Spiritist Federation, El
Popola Ĉinio, Esperanto Wikipedia, lernu!, native speakers), plus the UNESCO
resolution texts (unesdoc 114586e, 068427e), Lins's *La danĝera lingvo* as
summarised on libcom.org, Esperanto-USA's bulletin and Harvard Magazine
(Duolingo, 2015), and Pardue (2001) on Brazil. A fact no source confirmed
was left out. One point is disputed: whether the German Esperanto
Association dissolved itself in 1936 (Lins) or the police dissolved the last
associations (de.wikipedia). The reading tells only the common ground. The
literary works are named, never quoted.

The starting ratings are the middle of B1, B2 or C1. Glicko settles them.
Every word was checked with `legvortoj.Valid`; the only failures were proper
names, acronyms and numerals. An independent review of the JSON found no
wrong keys, and its fixes are in. These were Drezen as SEU's general
secretary (not president), the Lingva Komitato founded at Boulogne itself
(its Akademio in 1908), the 2020–21 congresses as virtual replacements, 40
pages for the Unua Libro, *transponti* (not *pontigi*), *ekregado*, and C1
hints that no longer spell out the answer.

## Exercise kinds: phrasebook and pictures (2026-11-29, gap 5)

Two generators, self-written content, both live.

**The phrasebook** (`content/builder/95-frazaro.json`, made by
`content/builder/frazaro.py`, 63 items, A1–A2). The phrasebook no longer
asks in English. Each item gives a situation in simple Esperanto ("Vi
foriras de amiko. Kion vi diras?"), and the learner chooses the phrase to
say from three or four. That is a `phrasebook` item with `options`,
`correct_index` and `answer` (the right option). The site judges it like a
multiple choice (`model.ContentItem.IsChoice`, `checkAnswer`), so it is
checkable, and counts for Glicko as a pick (the stack, below). The game asks it as a multiple choice. A phrasebook item without options stays the
self-judged flip card. Every item may carry `content.questions` (the
situation in the learner's languages): the page shows it beside the
Esperanto, never in its place. The new series don't use it (the two old
seed cards `frazo-bonvolu` and `frazo-dankon` did; they are retired: the
series *Ĝentilaj vortoj* asks for bonvolu and dankon in context). The dialogues are one series, `frazaro`,
and each has its phrases under it (`<slug>-ekz`, `series_parent`):

| Topic | Dialogue (start) | Phrases |
|---|---|---:|
| Greetings, getting acquainted | `frazaro-salutoj` (A1) | 8 |
| Polite words (bonvolu, dankon, pardonu, ne dankinde…) | `frazaro-gxentilaj-vortoj` (A1) | 9 |
| Shop | `frazaro-vendejo` (A1) | 8 |
| Café | `frazaro-kafejo` (A1) | 8 |
| Asking the way | `frazaro-vojo` (A2) | 8 |
| Ticket and train | `frazaro-trajno` (A2) | 7 |
| Help, illness, emergency (112) | `frazaro-helpo` (A2) | 8 |

**Pictures** (`content/builder/96-bildekzercoj.json`, made by
`content/builder/bildekzercoj.py`, 118 `image` items, A1–A2). Only the site's
own word pictures are used (`internal/bildoj/vortbildoj.json`): 103 distinct
OpenMoji 17.0.0 pictures, CC BY-SA 4.0, each with its source and author
recorded in its row and credited on `/fontoj` (`static/bildoj/ASSETS.md`).
The generator refuses a row without a licence, source or author, or without
its file. The CC0 family tree is left out, because its pictures only make
sense within their set. An item names its picture by word (`content.bildo`, or the words of
its `options`), never by file, so no URL or alt text spells the answer (the
render test checks this). Words of one `group` are never options together.
The meanings (the verdict's gloss in the learner's language) are the A0
cards'. A0 already has picture → choose the word (`bildoj-*`); these go on
from there:

| Series | Shows → asks | Items |
|---|---|---:|
| `bildoj-skribi-a1` | picture → type its word (ĉ ĝ ŝ ŭ; synonyms the picture also shows accepted) | 40 |
| `bildoj-elekti-a1` | word → choose its picture among four | 24 |
| `bildoj-frazoj-a2` | picture + sentence → type the word in the form the sentence needs (-n, -j, -jn, -as/-is/-os, adjective agreement, per + nominative, location vs direction) | 34 |
| `bildoj-enigmoj-a2` | an Esperanto riddle → choose its picture among four | 20 |

Code (small, tested): `IsChoice` and `QuestionIn` (model), `checkAnswer` and
the verdict for choices (handler), the builder's checks (an image item has a
picture: a `bildo` word with a picture, options that all have one, or an
`image_url`; a choice's `answer` is its right option), the template
(phrasebook tiles, picture tiles, the word picture of an image item), and
the game (`gamedata.exerciseOf`: a phrasebook choice is an `M`; image items
are left out, since the game draws no pictures). Every word was checked with
`legvortoj.Valid`; the only misses were hint fragments (-jn, pluv-) and
words it does not know but that are right (ion, tridek). An independent
review checked the answer keys and the Esperanto, and its fixes are in. Among them:
sentences that now force one form ("De la planko la kato saltas sur la ___",
"Nun, somere, …"), more accepted answers (vekilo, flamo, duonluno, pluvos, 3/5),
no laughing-with-tears face beside plori, no buildings beside domo, "Kio
doloras al vi?", and the hint now shown before answering on typed picture
items. ~~Left as found: some A0 cards' translations that the picture items
reuse as glosses are wrong (ru/be buŝo "морда", pl piedo, sl kanti, ko kuko;
ro/sw copies of French)~~ (fixed 2026-11-29: *A0 meanings*, below).

## A0 meanings (2026-11-29)

Every meaning of the 306 A0 vocab cards (169 picture cards `bildo-*`, 116
`vortaro-*`, 21 `voc-*`) was checked, in each of the 45 languages that have
any: each against ReVo's translation where the extract has the language
(`internal/revo`), and read by hand. An independent review went over every
change and the dropped copies. Code: `internal/bildoj/tools/a0_glosoj.py`
(its FIXES table: word, language, the old text a fix may replace, the new
one), which rewrites the A0 cards in `seed/` in place and which `make_seed.py`
applies too, so the picture choices (alt text) and `96-bildekzercoj.json`
(the verdict's gloss) carry the same meanings.

- **161 fixes in 36 languages.** Most are a noun given for a verb or a sense
  mix-up from the generator's root fallback: ami as "love" the noun (ru, pl,
  cs, sk, sl, da, sv, he, ar, id, it, pt, ko, vi, ms, ur), buŝo ru "морда"
  (snout) → "рот", pl piedo "piedo" → "stopa", pl cent "pięćdziesiąt" (50) →
  "sto", da kvardek "fjorten" (14) → "fyrre", sl kanti "pesem" (song) →
  "peti", ko/ja kuko "과자"/"菓子" (snack) → "케이크"/"ケーキ", ar letero
  "حرف" (a letter of the alphabet) → "رسالة", hu viro "ember" (person) →
  "férfi", fr kvazaŭ "pratiquement" → "comme si", ur ridi "مسکرانا" (smile)
  → "ہنسنا", zh verda "青" → "绿", zh knabo "小孩" → "男孩", it mono
  "donera" → "soldi, denaro", Khmer numbers taken from Bible verses
  ("ដប់មួយ" for 11, not "the eleven disciples"). The rest: spelling (en
  "fiveteen"/"eightteen", ru "одинадцать", it "diciasette", ms "tujuk",
  "kemalrin", tr "bugüm", Turkish numbers written apart, Greek accents),
  weak phrases (temas pri, ni diru), and 35 Toki Pona meanings where there
  was English.
- **Copies dropped: 1,655** (card by card) — a meaning equal to its copy source on the same
  card (lingvoj.CopiedFrom: ro, sw, frp = French; be = Russian; ku = Persian;
  hi, lo, my, yo, km, tok, kk, ur = English, ur also Persian), and 29 in the
  wrong script (English in the Hindi, Lao, Khmer, Kazakh, Urdu, Japanese
  slot; Khmer in the Burmese one). The site already showed ReVo's for them;
  now the card no longer lists them as that language's either. Kept (KEEP),
  being right in both languages: be du, cent, mil, teo, domo, mano, mi, ni;
  ur arbo, blanka, verda, du, preskaŭ, tuj, aŭ, se. ro, sw, ku and yo are
  left with no course meaning on these cards: ReVo's shows (where it has the
  language; else English).

**Live:** the builder's items (61 picture cards, 61 picture choices, 32
picture exercises) were updated one by one through the builder API, from
their live state with only the meanings changed. The 116 seed cards
(`vortaro-*`) are the seed's: they go live through the builder's seed
sync (docs/BUILDER.md, "Seed changes"; earlier versions in
`seed/was/20261129-d967ce5.json`), which writes only their meanings and
skips any card edited on the site since. Applied 2026-11-29, run `ss-20261129T143158-7c48af`:
116 patched, none skipped (`scripts/builder.sh seed-undo ss-20261129T143158-7c48af` undoes it).

**For a native check** (left as they are):

| Lang | Word | Now | Doubt |
|---|---|---|---|
| ga | ami | grá | a noun; the verb is "grá a bheith agat do" / "gráigh"? |
| mg | ĉiel, eĉ, iel | ihany; mitovy, ihany; toa | look like other words ("only", "equal", "seems") |
| fa | temas pri; ni diru; jam | هست درباره‌ی; باید بگوییم, بگذارید بگوییم; دیگر | word order; "we must say"; "already"? |
| ar | plu | إضافة | "an addition", not "further, any more" |
| kk | onklo; tuj | ағай; тез | "elder brother"? "quickly", not "at once" |
| sl | pli-malpli; kuko | več-manj; pecivo | "bolj ali manj"? "pastry" for the cake picture |
| he | knabo; ĉu ne | נער; האם לא | "lad" (ילד?); "נכון?" more natural |
| el | oni; kvar | κάποιος-α-ο; τέσσερεις, τέσσερα | "someone"; τέσσερις |
| hu | mia | enyém | "mine", not "my" |
| nl | ni diru | laat ons zeggen | Flemish; "laten we zeggen" / "zeg maar" |
| cs | colours | bílá, modrá … | feminine; masculine is the citation form |
| frp | (dropped copies) | — | some Arpitan words equal French ones (dormir, rire, gris, vin…); none left on these cards now |
| be, ro, sw, ku, yo, hi, lo, my | (copies dropped) | — | a native writer could give these cards real meanings |

## Listening: options (2026-11-29, gap 5, for Joop)

(Superseded: see *Listening exercises* above.) Nothing to build on yet then. The `listening` type renders and checks (an
`audio_url`, a typed answer), but every `audio_url` in the course is empty.
The code has no TTS or audio path, and the voice game/DESIGN.md waits for
(the esperanto-voice Piper voice) is not released. So there are no listening
items. The options, roughly by cost (licence facts marked *unverified* were
not checked at their source):

1. **Wait for the Piper voice** (our own, so a clean licence). Generate the
   audio offline (a `content/builder` step, like the pictures), store small
   Opus files under `static/sono/` or in Cloud Storage, and fill `audio_url`.
   Cost: a build step; about 5–15 kB per sentence, so a few MB for some
   hundred items; no running cost. Quality depends on the voice. This is the
   natural first choice.
2. **Recorded words from Lingua Libre** (Wikimedia Commons, Esperanto word
   recordings by volunteers, CC BY-SA *unverified*: per-file licence and
   speaker credit must be recorded, like the pictures). Good for word-level
   items (hear → type the word, hear → choose the picture). Cost: an honest
   fetch plus a credits table; no sentences.
3. **eSpeak NG's Esperanto voice**: free and offline today (GPL program; the
   status of its audio output *unverified*). It is robotic, so better for single
   words than for sentences. It could be a stopgap until (1), with a
   switch to replace the files later.
4. **Our own recordings**: Joop, or learners through the site, with an
   explicit CC0/CC BY grant per recording. The best quality, but it needs a
   recording page, storage, moderation and consent text.
5. **Not viable:** the browser's `speechSynthesis` (most systems have no
   Esperanto voice, and the result would differ per device), cloud TTS (no
   Esperanto voice at the large providers *unverified*, per-character cost),
   and Tatoeba audio without a per-file licence check (some is NC, which the
   course excludes).

To decide: (1) only, or (2)/(3) as a stopgap for word-level items now.

**Decided (Joop, 2026-11-29): (2) now, (1) later; no eSpeak.**

### Listening: word audio (2026-11-29)

Built: `internal/sonoj` (format and rules in its README), `cmd/lingualibre`
(the fetch), a play button on vocab cards. Lingua Libre's Esperanto category on
Commons holds 36,447 recordings. For the words the course teaches at A0–A1
(vocab cards of the seed and `content/builder`, affixes left out; 651 distinct
words: 357 full words, 294 Zagreb roots):

- **346 of 357 full words** have a recording, and **293 of 294 roots** (the
  root plays its main word from Reta Vortaro: `akv` → akvo; the card shows
  which). 588 files, about 4 kB each.
- **Licences, checked per file** (Commons extmetadata, not the category): 587
  CC BY-SA 4.0, 1 CC0. Nothing had to be skipped. Each row keeps its speaker,
  licence, deed and Commons page; the card shows the speaker and licence
  linked, `/fontoj` lists them all.
- **One voice, mostly:** the speaker who covers most words is preferred, so
  585 files are Lepticed7's (2 Robin van der Vliet, 1 Golmore).
- **Missing** (no recording): dumil, ferioj, geavoj, gefiloj, gekuzoj,
  genepoj, and the phrases mem kompreneble, ni diru, rilate al, temas pri, ĉu
  ne.
- Converted to mono MP3 40 kbit/s, otherwise unchanged; served from
  `static/sonoj/` (no hotlinking), outside the service worker's caches.
- Where it plays: the vocab card's Esperanto side (the front of
  *karto-def*, the back of *karto-eo*), the verdict after the answer, the
  dictionary list (`/vortaro`), `/fontoj`. Never in the typing mode before the
  answer (it would give the word away). Nothing autoplays.

Open: the game (`/ludo/`): GameViber has only bundled sounds (`sound_play`)
and the wasm is near App Engine's 32 MB cap, so word audio there needs a
streaming call in GameViber first. Listening exercises (hear → type, hear →
picture) can now be built from these files (named by page id, so the URL
doesn't give the word away). A2+ words: `go run ./cmd/lingualibre -levels
A0,A1,A2`. The Piper voice: rows with `"source": "piper"`, and `sonoj.Order`
decides which plays.

### Listening exercises (2026-11-29)

Built on the word audio, in angla.org's *Aŭskulti* shape (a big play button
and a 0,7× one; tiles when there are options, else a text field; nothing
plays before a press). `content/builder/auskultado.py` writes
`97-auskultado.json`, type `listening`, 160 items in five series:

| Series | Kind | Items |
|---|---|---:|
| `auskulti-bildoj-a0` | hear a word, choose its picture among four (one topic, no look-alike group) | 36 |
| `auskulti-vortoj-a0` | hear a word, choose it among four that sound alike (tie / ĉie / ie / tre) | 30 |
| `auskulti-vortoj-a1` | the same, longer words (atendi / atenti / vendi / sendi) | 24 |
| `auskulti-skribi-a0` | hear a word, type it (3–5 letters) | 30 |
| `auskulti-skribi-a1` | hear a word, type it (longer, or with ĉ ĝ ĥ ĵ ŝ ŭ) | 40 |

- **No answer before the answer.** An item names its recording by word
  (`content.sono`), and the page looks it up in `internal/sonoj`
  (`handler.ListenClip`), so the file plays by its Commons id, and a new
  voice (`sonoj.Order`) reaches the items untouched. Before the answer the
  credit is only the speaker and licence (the Commons title and page spell
  the word); the verdict plays it again with the full linked credit and the
  word's meaning (from the course's vocab cards). The builder refuses a
  listening item with `content.word` or `title`, or a `sono` without a
  recording; `TestRenderListening` checks every item's page.
- **Ratings:** a typed answer moves both Glicko ratings at once; a pick
  waits on the stack (*Picks stack up*, below), its attempt, streak and
  repetition grade counting at once. Distractor words are whole words of the course's vocab cards (no
  bare Zagreb roots).
- **Typing:** every typed answer of the site (fill-ins, vocab, listening,
  typed pictures, alternatives) is now judged in the x- and h-systems too
  (`eo.TypedEqual`: sxipo, shipo and ŝipo are one word; flughaveno stays
  flughaveno), as the game already did.
- **Keys:** the play button is focused on a choice item (Enter/Space play
  it), `0` replays anywhere on a listening stage (no word has a digit; 1–4
  choose tiles), Space replays where it types nothing.
- The game (`/ludo/`) leaves listening items out until GameViber can play a
  streamed sound.

Settled: picks stack up (below). More listening needs more words recorded (A2: `go run
./cmd/lingualibre -levels A0,A1,A2`), or sentences (the Piper voice).

## Picks stack up (2026-11-29)

Every answer chosen among options moves the Glicko ratings only at the next
**checkpoint**, together, guess-corrected (`internal/stako`, Joop's design).
Before, picks among listening options moved nothing, the older choice kinds
moved the ratings at once, and the game sent typed answers only.

- **A pick** is any answer chosen among options, on the site and in the
  game: multiple choice (reading comprehension too), picture choice,
  phrasebook choice, a listening choice, the reading's word practice
  (`/legado/…/vortoj`), "Mi ne scias" on a choice item, and in the game a
  multiple choice or a gap filled from tiles (`?elektoj=4,5`: the tiles per
  tiled gap). A **self-judgement** is one too: a reading's, a video's or a
  card's "bone", "facile", "malfacile", "ne sciis", and "Mi ne scias" on a
  typed item (`handler.selfJudged`). It is recorded on the account's stack with its guess chance
  *g* = 1/n among n options (the product over tiled gaps; at most ½). Only
  an item's first answer counts: a retry of an item on the stack, pending or
  settled in the last 24 h, adds nothing.
- **The guideline (Joop):** does the question rely on knowledge, or can
  it be faked? Knowledge: a checkpoint. Fakeable: semi-trusted, it stacks
  until a checkpoint. Judge each kind by that, not by the answer's form.
- **A checkpoint** settles the stack: a typed answer, a multiple choice, a
  picture choice (multiple choice in essence; a cognate is a valid way to
  guess), a listening pick (sound-alikes, or the picture). A checkpoint's
  own answer moves the ratings at once (a choice's guess-corrected). The
  picks that stack: a phrasebook choice, the game's tiles, a reading's word
  practice (`model.IsCheckpoint`), every self-judgement.
- **Settling:** the learner gets one Glicko-2 rating period with the
  checkpoint and every pending pick; each pick's item is updated against the
  learner as they were. A pick counts with the expected score
  *g* + (1−*g*)·*E* (the 3PL-style correction; `glicko.Result.Guess`, the
  item's side `OpponentGuess`), so a right pick among two says less than one
  among six, and guessing at random loses rating on average. **Weights**
  (`glicko.Result.Weight`, scaling both the pull and the information):
  checkpoint right, every pick 1; checkpoint wrong, a right pick ¼ (likely
  luck: guessing through tiles gains next to nothing), a wrong pick still 1.
- **Bounds:** the stack lives on the account (Datastore `User.pick_stack`,
  JSON, noindex), the same for a signed-out visitor, whose progress is an
  anonymous account already. At most 20 picks wait (a settle reads and
  writes at most 20 items), 40 entries in all; a pick older than 24 h is
  dropped unapplied. Signing in merges the stacks (per item the earlier
  pick). A version that knows no stack keeps the property as it was
  (`internal/tolerant`) and simply doesn't use it.
- **Self-judgements** (2026-11-29, from the persona runs: one "bone" on a
  B2 reading moved a newcomer +190 at once) stack like any pick and settle
  nothing themselves. Saying "bone" or "facile" costs nothing, so it waits
  with the guess chance ½ (`stako.MaxGuess`): it says less than a right
  answer among two, and before a wrong checkpoint it gains a quarter of
  that (a "bone" on a 1700 reading: about +50 after a right typed answer,
  +20 after a wrong one). "Malfacile" (score ½) and "ne sciis" (0) are
  honest admissions, no luck in them (guess 0), full weight either way.
  A card judged again within 24 h (Ripetoj brings a wrong card back) is a
  retry and adds nothing, as for any pick.

Open: a learner who only ever picks or judges (a reader who never types)
never moves until a typed answer or a multiple choice.

## Modern C1–C2 vocabulary: Esperanto Wikipedia

The old texts don't carry modern C1–C2 vocabulary (science, politics,
technology, economics). Good Esperanto Wikipedia articles (the "elstaraj" and
"legindaj" ones) do, under **CC BY-SA 4.0**. The licence fits the site if
each excerpt carries:

- the article's title, a link to it and its revision (`content.source_url`
  pointing at `?oldid=…`, which also leads to the authors through its
  history);
- the licence by name and link (`content.license`: "CC BY-SA 4.0");
- a note that it is an excerpt and what was changed (`content.note`);
- ShareAlike: the excerpt, and the exercises built on it, are offered under
  CC BY-SA 4.0 too. That is fine for a course that wants to be reused, but
  it means those items can't later be relicensed more narrowly.

The reading page shows "Fonto: <source> · <licence>" with the link since
dfac599. Not added yet: wait until that template change is deployed, so
no CC BY-SA text is live without its attribution. Then pick 4–6 featured
articles in different fields (e.g. medicine, economics, climate, computing,
law) for C1–C2, with vocab cards for their key terms.

## Copyright: already on the site, worth a look

These are on the live site now, from before the builder:

- *Vivo de Zamenhof*, **Edmond Privat** (died 1962): in copyright until
  2032, plus 87 vocab cards made from it.
- *La sep kapridoj*, Grimm, transl. **Kabe** (Kazimierz Bein, died 15 June 1959): in
  copyright until 2029.
- *1984*, Orwell (d. 1950), transl. **Donald Broadribb** (d. 2012), and *La
  eta princo*, Saint-Exupéry (d. 1944), in a modern translation: both in
  copyright.
- *Pinokjo* (Collodi) and *Reĝo Maĉjo Unua* (Korczak, d. 1942): it depends on
  the translator. Check who translated them.
- PMEG excerpts: PMEG (Bertilo Wennergren) has its own terms of use. Check
  them.

## drop?

Candidates only: nothing is deleted yet. A redesign pass comes after the
current branches land.

- ~~**The 335 vocab cards without definitions**~~ — the `voc-auto-*` cards: restructured (internal/legvortoj): one card per word, a reading's words glossed in the reading, shown on their own only after the text is read; the old cards fold away through `scripts/builder.sh legvortoj` (docs/BUILDER.md).
- **The Privat and Kabe excerpts and their auto-vocab** — in copyright (above); replace with Zamenhof/Grabowski PD texts.
- **The duplicate series `literatura` / `literaturo`** — one is enough (8 + 8 readings, overlapping).
- **Duplicate tags** (`grava-esprimo`/`grava_esprimo`, `tago-en-la-semajno`/`tago_en_la_semajno`) — one spelling.
- ~~**The phrasebook items that ask in English**~~ — `frazo-bonvolu` and `frazo-dankon`: retired from `seed/bazaj-ekzercoj.json` (the phrasebook series `frazaro-gxentilaj-vortoj` covers them, gap 5). They were never live (the file was never loaded), so the seed sync found nothing to hide; were they ever loaded from an old copy, `scripts/builder.sh seed` retires them (status `retired`, undoable).
- **The legacy `question`/`answer` keys on readings** (21 readings, mostly empty) — dead data.
- **The Honorlisto (hall of fame)** — a rating leaderboard serves neither the course nor the path to English.
- **Video items without exercises** (Mazi 24, Pasporto 32, music 8) — they are passive; keep them only if they get comprehension questions, and check that the YouTube embeds still play.
- ~~**`voc-auto-*` cards from literature excerpts in general**~~ — done as above: no card per word per text any more.
