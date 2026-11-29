package handler

// Seed changes, through the builder API: the second path by which it changes
// items that are not its own, and only seed items (AuthorID "seed") that a
// committed seed change covers (internal/seedsync). The server decides both
// ends: the target is the deployed seed (seed/*.json), the original an
// earlier seed version embedded beside it (seed/was/*.json); the builder
// sends only the fingerprint of the plan it read. A patch writes only the
// content keys the seed changed, and only where the live item still has the
// seed's earlier values there (an admin edit is skipped and reported, never
// overwritten); a retire hides an item the seed no longer has (status
// "retired"; nothing is deleted). Each check and write is one transaction.
// The items keep AuthorID "seed" (so no other builder call can touch them);
// what a run changed is kept on the item (content.seed_undo, by "builder",
// with the run id) and /undo puts it back where nothing changed since.
//
//	GET  /builder-api/seed          the plan and its fingerprint; changes nothing
//	POST /builder-api/seed/apply    {"fingerprint": "…"}: carry out that plan → {"run": "ss-…", …}
//	POST /builder-api/seed/undo     {"run": "ss-…"}: put back what that run changed

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"regexp"
	"slices"
	"time"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/seedsync"
)

var ssRunRE = regexp.MustCompile(`^ss-[0-9]{8}T[0-9]{6}-[0-9a-f]{6}$`)

func (b *BuilderAPI) seedRoutes(mux *http.ServeMux) {
	mux.HandleFunc("GET /builder-api/seed", b.seedPlan)
	mux.HandleFunc("POST /builder-api/seed/apply", b.seedApply)
	mux.HandleFunc("POST /builder-api/seed/undo", b.seedUndo)
}

type seedState struct {
	cur       map[string]*model.ContentItem
	conflicts []string
	prior     map[string][]seedsync.Prior
	report    seedsync.Report
	fp        string
}

func (b *BuilderAPI) seedCurrent(r *http.Request) (*seedState, error) {
	cur, conflicts, err := seedsync.LoadSeed(b.seedFS)
	if err != nil {
		return nil, err
	}
	prior, err := seedsync.LoadPrior(b.wasFS, "was")
	if err != nil {
		return nil, err
	}
	live := map[string]*model.ContentItem{}
	for slug := range prior {
		it, err := b.content.GetBySlug(r.Context(), slug)
		if err != nil {
			return nil, err
		}
		if it != nil {
			live[slug] = it
		}
	}
	rep := seedsync.Plan(cur, conflicts, prior, live)
	raw, _ := json.Marshal(rep.Actions)
	sum := sha256.Sum256(raw)
	return &seedState{cur, conflicts, prior, rep, hex.EncodeToString(sum[:8])}, nil
}

func seedCounts(rep seedsync.Report) map[string]int {
	c := map[string]int{"already": len(rep.Already), "skipped": len(rep.Skipped)}
	for _, a := range rep.Actions {
		c[a.Kind]++
	}
	return c
}

func (b *BuilderAPI) seedPlan(w http.ResponseWriter, r *http.Request) {
	if !b.allowed(w, r) {
		return
	}
	st, err := b.seedCurrent(r)
	if err != nil {
		builderJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
		return
	}
	builderJSON(w, http.StatusOK, map[string]any{"fingerprint": st.fp, "counts": seedCounts(st.report),
		"actions": st.report.Actions, "already": st.report.Already, "skipped": st.report.Skipped})
}

// errSeedSkip: the item changed between the plan and its transaction.
type errSeedSkip struct{ why string }

func (e errSeedSkip) Error() string { return e.why }

func (b *BuilderAPI) seedApply(w http.ResponseWriter, r *http.Request) {
	if !b.allowed(w, r) {
		return
	}
	var body struct {
		Fingerprint string `json:"fingerprint"`
	}
	if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<16)).Decode(&body); err != nil || body.Fingerprint == "" {
		builderJSON(w, http.StatusBadRequest, map[string]string{"error": `want {"fingerprint": "…"} from GET /builder-api/seed`})
		return
	}
	st, err := b.seedCurrent(r)
	if err != nil {
		builderJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
		return
	}
	if st.fp != body.Fingerprint {
		builderJSON(w, http.StatusConflict, map[string]any{"error": "the plan changed since; read it again", "fingerprint": st.fp})
		return
	}
	if len(st.report.Actions) == 0 {
		builderJSON(w, http.StatusOK, map[string]any{"run": "", "changed": 0})
		return
	}
	run := "ss-" + time.Now().UTC().Format("20060102T150405") + "-" + st.fp[:6]
	changed := map[string]int{}
	skipped := []seedsync.Skip{}
	for _, a := range st.report.Actions {
		err := b.content.UpdateInTx(r.Context(), a.Slug, func(it *model.ContentItem) error {
			// checked again on the item as the transaction reads it
			now, done, why := seedsync.Decide(a.Slug, st.cur[a.Slug], st.prior[a.Slug], it)
			if now == nil || now.Kind != a.Kind || !slices.Equal(now.Keys, a.Keys) {
				if done {
					why = "already done"
				}
				return errSeedSkip{"changed since the plan: " + why}
			}
			seedsync.Apply(it, a, st.cur[a.Slug], run)
			return nil
		})
		var sk errSeedSkip
		switch {
		case errors.As(err, &sk):
			skipped = append(skipped, seedsync.Skip{Slug: a.Slug, Why: sk.why})
			continue
		case err != nil:
			log.Printf("seed %s: stopped at %s: %v (undo with this run)", run, a.Slug, err)
			builderJSON(w, http.StatusInternalServerError, map[string]any{"error": err.Error(), "run": run, "changed": changed})
			return
		}
		log.Printf("seed %s: %s %s %v (was the seed at %s)", run, a.Kind, a.Slug, a.Keys, a.Rev)
		changed[a.Kind]++
	}
	log.Printf("seed %s: %v, %d skipped", run, changed, len(skipped))
	builderJSON(w, http.StatusOK, map[string]any{"run": run, "changed": changed, "skipped": skipped,
		"skipped_in_plan": st.report.Skipped})
}

func (b *BuilderAPI) seedUndo(w http.ResponseWriter, r *http.Request) {
	if !b.allowed(w, r) {
		return
	}
	var body struct {
		Run string `json:"run"`
	}
	if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<16)).Decode(&body); err != nil || !ssRunRE.MatchString(body.Run) {
		builderJSON(w, http.StatusBadRequest, map[string]string{"error": `want {"run": "ss-…"}`})
		return
	}
	prior, err := seedsync.LoadPrior(b.wasFS, "was")
	if err != nil {
		builderJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
		return
	}
	undone, left := 0, []seedsync.Skip{}
	for slug := range prior {
		it, err := b.content.GetBySlug(r.Context(), slug)
		if err != nil {
			builderJSON(w, http.StatusInternalServerError, map[string]any{"error": err.Error(), "undone": undone})
			return
		}
		if it == nil || !slices.ContainsFunc(seedsync.Snapshots(it.Content), func(s seedsync.Snapshot) bool { return s.Run == body.Run }) {
			continue
		}
		err = b.content.UpdateInTx(r.Context(), slug, func(it *model.ContentItem) error {
			if why := seedsync.Undo(it, body.Run); why != "" {
				return errSeedSkip{why}
			}
			return nil
		})
		var sk errSeedSkip
		switch {
		case errors.As(err, &sk):
			left = append(left, seedsync.Skip{Slug: slug, Why: sk.why})
			continue
		case err != nil:
			builderJSON(w, http.StatusInternalServerError, map[string]any{"error": err.Error(), "undone": undone})
			return
		}
		log.Printf("seed undo %s: %s", body.Run, slug)
		undone++
	}
	builderJSON(w, http.StatusOK, map[string]any{"run": body.Run, "undone": undone, "left": left})
}
