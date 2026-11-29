# The builder API

Adding to the course from the VPS, by key — modelled on WEquilibrium's
builder API. Code: `internal/handler/builder.go`; client: `scripts/builder.sh`.

## The key

- The key is on the VPS in `~/.config/esperanto-kurso-builder/key` (mode 600).
  It is never in the repo, on a command line or in a log.
- The site knows only its SHA-256: `EK_BUILDER_KEY_SHA256` in `app.yaml`.
  Empty or missing: the API is off (every call 403).
- A new key: write a new random key to that file, put
  `tr -d '\n' < ~/.config/esperanto-kurso-builder/key | sha256sum` in
  `app.yaml`, deploy.
- No key or a wrong one: 401; after 20 wrong keys from one address within
  15 minutes: 429.

## Endpoints

| | |
|---|---|
| `GET /builder-api/content[?status=&type=&series=&level=&origin=builder]` | the outline (slug, type, level, status, series, title) and counts by level, type, status, series |
| `GET /builder-api/content/{slug}` | one item, whole |
| `POST /builder-api/content` | one item or an array (≤ 500): add, or update the builder's own |
| `POST /builder-api/publish` | `{"slugs": […]}`, `{"series": "…"}` or `{"all": true}` → approved |
| `POST /builder-api/unpublish` | the same → pending |
| `POST /builder-api/review` | the same as unpublish ("mark for review") |
| `GET /builder-api/legvortoj` | the plan for the old `voc-auto-*` word cards, and its fingerprint (changes nothing) |
| `POST /builder-api/legvortoj/apply` | `{"fingerprint": "…"}`: carry out exactly that plan → `{"run": "lv-…"}` |
| `POST /builder-api/legvortoj/undo` | `{"run": "lv-…"}`: put back what that run changed |
| `GET /builder-api/seed` | the plan for bringing live seed items up to the deployed seed, and its fingerprint (changes nothing) |
| `POST /builder-api/seed/apply` | `{"fingerprint": "…"}`: carry out exactly that plan → `{"run": "ss-…"}` |
| `POST /builder-api/seed/undo` | `{"run": "ss-…"}`: put back what that run changed |

An item: `{"slug", "type", "content", "tags", "source", "series_slug",
"series_order", "series_label", "series_parent", "level" | "rating", "trusted"}`.
`level` (A0…C2) sets a new item's starting rating at the middle of that level;
an update keeps the rating the item has learned from attempts, unless it
sends `"rerate": true`: then the rating starts again from its `level` or
`rating` (RD 200), for an item first filed at the wrong level. Rerating is a
one-off, so the content files don't carry it: add it when loading, e.g.
`jq 'map(. + {rerate: true})' FILE > /tmp/x.json && scripts/builder.sh add /tmp/x.json`. A batch is
checked whole first, with the site's answer rules (multiple-choice options
differ, `correct_index` is among them; a fill-in has one answer per `___`;
`content.checkpoint` is `true` or `false` and on a multiple choice only: a
checkpoint, an end-of-series test that settles the stack of picks before it,
docs/GAPS.md *Picks stack up*);
one bad item and nothing is written.

## The approval flow, and undo

- Everything the builder writes has `AuthorID: "builder"`. The admin's
  single-item editor keeps that mark; the admin's *series* editor
  (`/admin/serio/…/redakti`) rewrites a series' items as the editing admin's
  (and resets their ratings), so after a save there they are no longer the
  builder's: the builder can't change or unpublish them any more.
- New items go in **pending**: on the admin's list (`/admin/enhavo?status=pending`)
  and the dashboard count, in no public list, series, search or
  recommendation, until an admin approves them there, or the builder
  publishes them (`trusted: true` on add, or `/publish`).
- The builder changes **only its own items**. Adding over a slug that isn't
  the builder's is refused (400), and publishing or unpublishing one is
  refused (409). So it can never overwrite seed, admin or community content,
  or publish someone else's pending item. Two narrow, undoable exceptions,
  below: the old `voc-auto-*` word cards, and seed changes.
- `unpublish --all` also sends back builder items that an admin approved by
  hand; approve them again afterwards if that wasn't meant.
- **Undo in one call:** `scripts/builder.sh unpublish --all` puts every
  builder item back to pending. Use `--series S` or slugs to undo some.
- The limit: like every unapproved item on the site, a pending item still
  opens by its direct URL `/ekzerco/{slug}`, though nothing links to it.

## The script

```sh
scripts/builder.sh read 'level=C2&origin=builder'
scripts/builder.sh get c2-letero-deveno
scripts/builder.sh load content/builder      # the prepared content, all pending
scripts/builder.sh publish c2-letero-deveno           # a reading (its series holds all C2 readings)
scripts/builder.sh publish --series c2-letero-ekz     # and its exercises
scripts/builder.sh unpublish --all           # the undo
```

`EK_SITE` (default https://esperanto-kurso.net) and `EK_BUILDER_KEY_FILE`
override the site and key file. The script needs `curl` and `jq`.

## Prepared content

`content/builder/*.json` is in the API's format. Standalone generators write
it (sources, licences and what each one covers in `docs/GAPS.md`):

| Generator | Writes | Run |
|---|---|---|
| `make.py` | `10-`…`50-*.json`, from the Wikisource texts | `content/builder/sources/fetch.sh DIR` (fetches and converts them), then `python content/builder/make.py DIR content/builder` |
| `cmd/bonalingvo` (Go) | `60-bona-lingvo.json`, word pairs from La Bona Lingvo (C1–C2) | see the command's doc comment (`go run ./cmd/bonalingvo bl.json > content/builder/60-bona-lingvo.json`) |
| `prereqs.py` | `70-prereqs.json`, what the English course needs (A1–B1) | `python content/builder/prereqs.py content/builder` |
| `ciutage.py` | `80-ciutage.json`, everyday situations (B1–B2) | `python content/builder/ciutage.py content/builder` |
| `kulturo.py` | `90-kulturo.json`, Esperanto culture and history (B1–C1) | `python content/builder/kulturo.py content/builder` |
| `frazaro.py` | `95-frazaro.json`, the phrasebook: situations and phrases to choose (A1–A2) | `python content/builder/frazaro.py content/builder` |
| `bildekzercoj.py` | `96-bildekzercoj.json`, picture exercises from `internal/bildoj` (A1–A2) | `python content/builder/bildekzercoj.py content/builder` |

Fix content in the generator and regenerate; don't hand-edit the JSON.
`TestBuilderContentFiles` runs the files through the API's own checks and
makes sure no slug collides with the seed. A new file goes up with
`scripts/builder.sh add FILE` (pending), then `publish --series …`.

## The reading-word cleanup (`voc-auto-*`)

The one path by which the builder changes items that are not its own, and
only the old per-text word cards (`voc-auto-*`; code:
`internal/handler/builder_legvortoj.go`, plan: `legvortoj.Plan`). Each card
is kept as the one shared card of its word (re-rated by the word, tagged
`vortaro`, `legvorto` and the readings it occurs in), folded into the core
card of its word (`core`), folded into the card of its dictionary form
(`lemma`; the card is made when missing: `create`), or retired as no word
(`junk`: "ami→malami", "dek-dua"). Folding hides the card (status `merged`,
`content.merged_into`); its page leads to the card it folded into. Nothing is
deleted: each card keeps what the run changed under `content.legvortoj_undo`.

```sh
scripts/builder.sh legvortoj                 # the plan: counts, actions, fingerprint
scripts/builder.sh legvortoj-apply FP        # carry it out; prints the run id (also in the App Engine log)
scripts/builder.sh legvortoj-undo lv-…       # the undo
```

## Seed changes (`seed`)

A changed seed file reaches the site without an admin seed load. Code:
`internal/seedsync` (the plan), `internal/handler/builder_seed.go`.

- **Both ends are in the deployed binary.** The target is the seed
  (`seed/*.json`); the original is the seed's earlier version, in
  `seed/was/*.json`, written by `cmd/seed-was` from the git revision before
  the change. The builder sends only the fingerprint of the plan it read.
- **A patch** writes only the content keys the seed changed, and only where
  the live item still has, on each of them, an earlier seed version's
  value. Everything else stays as it is live (tags, series labels set on the
  site, the rating learned from attempts).
- **An admin edit is never overwritten.** A live item that differs on those
  keys is skipped and reported ("edited on the site since the seed"); fix
  it by hand, or leave it.
- **A retire** hides an item the seed no longer has (status `retired`: in no
  list, its page 404s; nothing is deleted). It only does so while the live
  item is an earlier seed version whole.
- **Only seed items are touched** (`AuthorID` `seed`), and they keep that
  mark, so no other builder call can change them. Each check and write is
  one Datastore transaction.
- **Each item records what the run changed**, under `content.seed_undo`:
  the run id, `"by": "builder"`, the values before, and the state after.
  Undo puts these back only where nothing changed since the run.

```sh
# with the seed change, before the commit:
go run ./cmd/seed-was REV^ > seed/was/YYYYMMDD-REV.json   # REV^: the revision before the change
# after the deploy:
scripts/builder.sh seed                      # the plan: counts, actions, skipped (and why), fingerprint
scripts/builder.sh seed-apply FP             # carry it out; prints the run id (also in the App Engine log)
scripts/builder.sh seed-undo ss-…            # the undo
```

Runs: `ss-20261129T143158-7c48af`: the 116 A0 meanings (GAPS.md, "A0 meanings").
