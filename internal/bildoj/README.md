# Word pictures: the format

`vortbildoj.json` maps Esperanto words to pictures. It is embedded in the
binary (package `bildoj`), so a change ships with the next deploy; the content
in Datastore needs no change, unless `make_seed.py` changed `seed/bildvortaro.json`
(new words, other options): then load that file in patch mode (`/admin`, seed). Every vocab item, reading text and picture
exercise with a word in it shows that word's picture.

Each row:

```json
{"word": "hundo", "topic": "bestoj", "file": "vortoj/1f415.svg",
 "source": "OpenMoji 17.0.0: 1F415 dog", "author": "…", "license": "CC BY-SA 4.0",
 "group": "…", "exact": true}
```

| Field | Meaning |
|---|---|
| `word` | the word in its dictionary form: `hundo`, `ruĝa`, `manĝi`. One row per word. |
| `topic` | the A0 topic: `objektoj`, `bestoj`, `mangxajxoj`, `familio`, `koloroj`, `nombroj`, `agoj`, `korpo`, `naturo`. The A0 picture series `bildoj-<topic>` (seed/bildvortaro.json) takes its card picture from its topic's first row. |
| `file` | the file under `static/bildoj/`. Name it by the picture's code point or id, never by the word: a picture exercise must not give its answer away in the picture's URL (the test checks this). |
| `source`, `author`, `license` | where the picture comes from; shown on the credits page (`/fontoj`). |
| `exact` | optional: the word matches only as written. For words with no grammatical ending (numbers): without it `tri` would also match `tre`. |
| `group` | optional: pictures too alike to tell apart (man / boy, the bowls and cups). Two words of one group are never options of the same picture exercise. |
| `set` | optional: pictures of one drawing, the family tree (`parencoj`). A picture exercise for a word of a set takes its options only from that set: the tree's highlighted father is also a man, so `viro` must not be an option there. (The other way is fine: `patro` is a wrong answer under the picture of a man.) |

How a word finds its picture (`ForToken`, `ForVocab`):

1. the word as written (`du`, `hundo`);
2. else its root, when it carries a grammatical ending (`hundojn` → `hund` → `hundo`;
   `manĝis` → `manĝ` → `manĝi`); a word with no ending is never cut, so
   `vin` (you) does not show wine;
3. a vocab item's bare root (the Zagreb vocabulary keeps roots: `akv`) matches
   the root of a row. Affixes and correlatives (tags `sufikso`, `prefikso`,
   `tabelvorto`) get no picture.

## Picture exercises

A `multiplechoice` item whose content has `"bildo": "<word>"` shows that
word's picture above its options (the A0 series in `seed/bildvortaro.json`
are built so). Its `definitions` (as on a vocab item) give the picture's alt
text in the learner's language; without them the alt is a generic "a picture
of the word to find". The answer rules are the site's own: the chosen option
against `correct_index`. The site's content editor (`/admin/enhavo/…/redakti`)
rebuilds an item's content from its form, which has no `bildo` field yet:
saving such an item there drops its picture.

## Tools

`tools/` has the scripts that made the files (Python 3 with Pillow;
`rsvg-convert`/ImageMagick only for checking):

- `make_words.py words.txt OPENMOJI_DIR .` — `words.txt` lists word, topic,
  emoji and flags; writes `static/bildoj/vortoj/` and `vortbildoj.json` from the
  OpenMoji release: OPENMOJI_DIR holds `svg/` (`openmoji-svg-color.zip`
  unzipped) and `openmoji.json` (the release's `data/openmoji.json`).
- `make_site_icons.py KENNEY_DIR .` — the lesson places and kind icons.
- `make_seed.py .` — `seed/bildvortaro.json` from `vortbildoj.json`; its meanings pass through `a0_glosoj.py` (fixes, no copies; docs/GAPS.md "A0 meanings"), which also runs alone: `python -I a0_glosoj.py .`.
- `familytree.py` — the family words' pictures (`static/bildoj/parencoj/`):
  one five-generation tree, the same in every picture, "me" in a blue ring,
  the word's person(s) in yellow with a black outline, everyone else faint;
  gender by the body's shape (men square shoulders, women a dress, "me" and
  an unnamed spouse rounded). Standard library only, drawn from primitives
  (our own work, CC0). `make_words.py` calls it for refs written `%relation`
  (`patro|familio|%father|set=parencoj`). Relations have English keys
  (`familytree.py --list`) and the file names are slot numbers, so it serves
  any language: for angla.org, `python -I familytree.py OUT_DIR father mother
  …` writes the pictures and prints `{relation: file}`.

To give a new word a picture: add the file under `static/bildoj/vortoj/`, add
its row, add its credit to `static/bildoj/ASSETS.md` if it comes from a new
source, and run `go test ./internal/bildoj/`.
