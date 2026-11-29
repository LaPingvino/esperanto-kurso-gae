package seedsync

import (
	"strings"
	"testing"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
	"github.com/LaPingvino/esperanto-kurso-gae/seed"
)

// TestEmbeddedWas: every earlier version in seed/was is a real change of a
// seed item that a live copy of it would take cleanly: a patch to exactly
// the current seed, or (an item the seed no longer has) a retire.
func TestEmbeddedWas(t *testing.T) {
	cur, conflicts, err := LoadSeed(seed.FS)
	if err != nil {
		t.Fatal(err)
	}
	prior, err := LoadPrior(seed.Was, "was")
	if err != nil {
		t.Fatal(err)
	}
	bad := map[string]bool{}
	for _, s := range conflicts {
		bad[s] = true
	}
	kinds := map[string]int{}
	for slug, ps := range prior {
		if bad[slug] {
			t.Errorf("%s: the seed files disagree on it", slug)
		}
		for _, p := range ps {
			if p.Rev == "" || p.Type == "" {
				t.Errorf("%s: no rev or type", slug)
			}
			live := &model.ContentItem{Slug: slug, Type: p.Type, Status: status(p.Status), AuthorID: SeedOrigin, Content: p.Content}
			a, done, why := Decide(slug, cur[slug], []Prior{p}, live)
			if a == nil {
				t.Errorf("%s at %s: no action (done %v): %s", slug, p.Rev, done, why)
				continue
			}
			kinds[a.Kind]++
			Apply(live, *a, cur[slug], "ss-test")
			if a.Kind == "patch" && !SameContent(live.Content, cur[slug].Content) {
				t.Errorf("%s: patched, not the seed", slug)
			}
			if Undo(live, "ss-test"); !SameContent(live.Content, p.Content) || status(live.Status) != status(p.Status) || live.Content[UndoKey] != nil {
				t.Errorf("%s: undo did not put it back", slug)
			}
		}
	}
	for _, s := range []string{"frazo-bonvolu", "frazo-dankon"} {
		if cur[s] != nil || len(prior[s]) == 0 {
			t.Errorf("%s: not retired by the seed", s)
		}
	}
	if kinds["retire"] != 2 || kinds["patch"] < 116 {
		t.Errorf("kinds %v", kinds)
	}
}

func TestDecideKeepsOtherKeys(t *testing.T) {
	cur := &model.ContentItem{Type: "vocab", Content: map[string]any{"word": "ami", "definitions": map[string]any{"ru": "любить"}}}
	p := Prior{Rev: "r", Type: "vocab", Content: map[string]any{"word": "ami", "definitions": map[string]any{"ru": "любовь"}}}
	live := &model.ContentItem{Type: "vocab", AuthorID: SeedOrigin, Status: "approved",
		Content: map[string]any{"word": "ami", "hint": "set on the site", "definitions": map[string]any{"ru": "любовь"}}}
	a, _, why := Decide("v", cur, []Prior{p}, live)
	if a == nil || strings.Join(a.Keys, ",") != "definitions" {
		t.Fatalf("%+v %s", a, why)
	}
	Apply(live, *a, cur, "ss-1")
	if live.Content["hint"] != "set on the site" {
		t.Error("a key the seed did not change was dropped")
	}
	if a, done, why := Decide("v", cur, []Prior{p}, live); a != nil || !done {
		t.Errorf("after the patch: %+v done %v %s", a, done, why)
	}
}
