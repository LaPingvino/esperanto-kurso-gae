# Word audio: the format

`vortsonoj.json` maps Esperanto words to recordings. It is embedded in the
binary (package `sonoj`), and the files are under `static/sonoj/`, so a change
ships with the next deploy and Datastore needs no change. The undo is a revert
and a redeploy.

Each row (one per line):

```json
{"word": "afero", "roots": ["afer"], "file": "vortoj/75504365.mp3",
 "source": "lingua-libre", "title": "File:LL-Q143 (epo)-Lepticed7-afero.wav",
 "page": "https://commons.wikimedia.org/wiki/File:…", "speaker": "Lepticed7",
 "author": "Speaker: Lepticed7 Recorder: Lepticed7",
 "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
 "seconds": 0.72}
```

| Field | Meaning |
|---|---|
| `word` | the word as spoken, exactly: `hundo` never plays for `hundoj`. |
| `roots` | root cards it also serves (the Zagreb vocabulary keeps roots: `afer`); the command picks the root's main word from Reta Vortaro (`revo.Lookup(root, true)`). The card then shows the word it plays beside the button. |
| `file` | under `static/sonoj/`, named by the Commons page id, never by the word, so a later listening exercise doesn't show its answer in the URL (the test checks this). |
| `source` | `lingua-libre` now; `piper` for the Esperanto Piper voice once it is out. `sonoj.Order` decides which source plays where a word has both; a source not in `Order` never plays. |
| `title`, `page`, `speaker`, `author`, `license`, `license_url` | the credit: shown beside the button and on `/fontoj`. Only CC0, CC BY and CC BY-SA (any version). |

What plays on a vocab card (`handler.VocabClip`): the item's own content
`audio_url` first, else its word's row. Affixes get none. The button shows only
where the Esperanto word is already on screen (the card's Esperanto side, the
verdict), never where the word is still to be typed. A listening item
(`content.sono`: the word; `handler.ListenClip`) plays it before the answer,
by file id, with only the speaker and licence beside it. Nothing loads or plays
before a click (`static/eo.js`, `data-sono`); the service worker leaves
`/static/sonoj/` to the network.

## Making it

`cmd/lingualibre` fetches Lingua Libre's Esperanto recordings
(Category:Lingua Libre pronunciation-epo) through the Commons API, with the
User-Agent `esperanto-kurso-builder/1 (+https://esperanto-kurso.net)`, one
request a second, and caches everything in `~/Projects/.cache/lingualibre`
(the listing, the metadata, the WAVs). For each word taught at the given levels
(seed and `content/builder`, vocab cards, affixes left out) it takes one free
recording, preferring the speaker who covers the most words, and transcodes it
to mono MP3 at 40 kbit/s (ffmpeg). Rows of other sources are kept.

```sh
go run ./cmd/lingualibre -dry          # coverage only
go run ./cmd/lingualibre -limit 10     # a pilot
go run ./cmd/lingualibre               # A0–A1
go run ./cmd/lingualibre -levels A0,A1,A2
go test ./internal/sonoj/
```

The Piper voice later: write its rows with `"source": "piper"` (a generator of
its own, files under `static/sonoj/`), and put `Piper` first in `sonoj.Order`
to replace the recordings, or leave it second to fill in only where Lingua
Libre has no recording.
