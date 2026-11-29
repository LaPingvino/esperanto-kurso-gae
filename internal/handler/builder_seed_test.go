package handler

import (
	"encoding/json"
	"reflect"
	"strings"
	"testing"
	"testing/fstest"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/seedsync"
)

func seedTestFS() (fstest.MapFS, fstest.MapFS) {
	cur := fstest.MapFS{"vortaro.json": {Data: []byte(`[
 {"Slug": "v-ami", "Type": "vocab", "Content": {"word": "ami", "definition": "to love", "definitions": {"en": "to love", "ru": "любить"}}, "Tags": ["vortaro"]},
 {"Slug": "v-edit", "Type": "vocab", "Content": {"word": "kanti", "definitions": {"sl": "peti"}}},
 {"Slug": "v-builder", "Type": "vocab", "Content": {"word": "libro", "definitions": {"en": "book"}}},
 {"Slug": "v-same", "Type": "vocab", "Content": {"word": "domo"}}
]`)}}
	was := fstest.MapFS{"was/20261129-abc.json": {Data: []byte(`[
 {"slug": "v-ami", "rev": "abc", "type": "vocab", "content": {"word": "ami", "definition": "love", "definitions": {"en": "love", "ru": "любовь", "be": "любовь"}}},
 {"slug": "v-edit", "rev": "abc", "type": "vocab", "content": {"word": "kanti", "definitions": {"sl": "pesem"}}},
 {"slug": "v-builder", "rev": "abc", "type": "vocab", "content": {"word": "libro", "definitions": {"en": "a book"}}},
 {"slug": "v-gone", "rev": "abc", "type": "vocab", "content": {"word": "nenio"}},
 {"slug": "frazo-x", "rev": "abc", "type": "phrasebook", "content": {"question": "How do you say 'please'?", "answer": "bonvolu"}, "status": "approved"},
 {"slug": "frazo-y", "rev": "abc", "type": "phrasebook", "content": {"question": "Thanks?", "answer": "dankon"}}
]`)}}
	return cur, was
}

func seedTestItems() map[string]*model.ContentItem {
	return map[string]*model.ContentItem{
		// live = the earlier seed version, plus a series label and a tag set on the site
		"v-ami": {Slug: "v-ami", Type: "vocab", Status: "approved", AuthorID: "seed", Rating: 930, RD: 120, SeriesLabel: "Verboj",
			Tags: []string{"vortaro", "verbo"}, Content: map[string]any{"word": "ami", "definition": "love",
				"definitions": map[string]any{"en": "love", "ru": "любовь", "be": "любовь"}}},
		// an admin fixed it differently: never overwritten
		"v-edit": {Slug: "v-edit", Type: "vocab", Status: "approved", AuthorID: "seed",
			Content: map[string]any{"word": "kanti", "definitions": map[string]any{"sl": "zapeti"}}},
		"v-builder": {Slug: "v-builder", Type: "vocab", Status: "approved", AuthorID: "builder",
			Content: map[string]any{"word": "libro", "definitions": map[string]any{"en": "a book"}}},
		"v-same": {Slug: "v-same", Type: "vocab", Status: "approved", AuthorID: "seed", Content: map[string]any{"word": "domo"}},
		"frazo-x": {Slug: "frazo-x", Type: "phrasebook", Status: "approved", AuthorID: "seed", Rating: 1200,
			Content: map[string]any{"question": "How do you say 'please'?", "answer": "bonvolu"}},
		// retired only while unedited: an admin changed its answer
		"frazo-y": {Slug: "frazo-y", Type: "phrasebook", Status: "approved", AuthorID: "seed",
			Content: map[string]any{"question": "Thanks?", "answer": "dankon!"}},
	}
}

type seedPlanResp struct {
	Fingerprint string
	Counts      map[string]int
	Actions     []seedsync.Action
	Already     []string
	Skipped     []seedsync.Skip
}

func TestSeedSyncPlanApplyUndo(t *testing.T) {
	b, fc, mux := newTestBuilder()
	b.seedFS, b.wasFS = seedTestFS()
	fc.m = seedTestItems()
	before := snapshotStore(fc.m)

	if w := call(mux, "GET", "/builder-api/seed", "", ""); w.Code != 401 {
		t.Fatalf("no key: %d", w.Code)
	}
	plan := func() seedPlanResp {
		w := call(mux, "GET", "/builder-api/seed", testKey, "")
		if w.Code != 200 {
			t.Fatalf("plan: %d %s", w.Code, w.Body)
		}
		var p seedPlanResp
		json.Unmarshal(w.Body.Bytes(), &p)
		return p
	}
	p := plan()
	if !reflect.DeepEqual(snapshotStore(fc.m), before) {
		t.Fatal("the plan changed the store")
	}
	if p.Counts["patch"] != 1 || p.Counts["retire"] != 1 || p.Counts["skipped"] != 4 || p.Counts["already"] != 0 {
		t.Fatalf("counts %v: %+v", p.Counts, p)
	}
	if a := p.Actions; a[0].Slug != "frazo-x" || a[0].Kind != "retire" || a[1].Slug != "v-ami" || !reflect.DeepEqual(a[1].Keys, []string{"definition", "definitions"}) {
		t.Fatalf("actions %+v", a)
	}
	why := map[string]string{}
	for _, s := range p.Skipped {
		why[s.Slug] = s.Why
	}
	if !strings.Contains(why["v-edit"], "edited on the site") || !strings.Contains(why["v-builder"], "not a seed item") ||
		why["v-gone"] != "not live" || !strings.Contains(why["frazo-y"], "differs") {
		t.Fatalf("skipped %v", why)
	}

	if w := call(mux, "POST", "/builder-api/seed/apply", testKey, `{"fingerprint":"nope"}`); w.Code != 409 {
		t.Fatalf("a stale fingerprint: %d", w.Code)
	}
	w := call(mux, "POST", "/builder-api/seed/apply", testKey, `{"fingerprint":"`+p.Fingerprint+`"}`)
	if w.Code != 200 {
		t.Fatalf("apply: %d %s", w.Code, w.Body)
	}
	var res struct {
		Run     string
		Changed map[string]int
	}
	json.Unmarshal(w.Body.Bytes(), &res)
	if !strings.HasPrefix(res.Run, "ss-") || res.Changed["patch"] != 1 || res.Changed["retire"] != 1 {
		t.Fatalf("apply: %s", w.Body)
	}
	ami := fc.m["v-ami"]
	defs, _ := json.Marshal(ami.Content["definitions"])
	if string(defs) != `{"en":"to love","ru":"любить"}` || ami.Content["definition"] != "to love" {
		t.Errorf("v-ami not patched: %v", ami.Content)
	}
	if ami.SeriesLabel != "Verboj" || !reflect.DeepEqual(ami.Tags, []string{"vortaro", "verbo"}) || ami.Rating != 930 || ami.AuthorID != "seed" {
		t.Errorf("v-ami: what the seed did not change was changed: %+v", ami)
	}
	if ss := seedsync.Snapshots(ami.Content); len(ss) != 1 || ss[0].By != "builder" || ss[0].Run != res.Run {
		t.Errorf("v-ami: no record of the run: %+v", ss)
	}
	if fc.m["frazo-x"].Status != seedsync.RetiredStatus || fc.m["frazo-x"].AuthorID != "seed" {
		t.Errorf("frazo-x not retired: %+v", fc.m["frazo-x"])
	}
	for _, s := range []string{"v-edit", "v-builder", "frazo-y", "v-same"} {
		if b, _ := json.Marshal(fc.m[s]); string(b) != before[s] {
			t.Errorf("%s changed", s)
		}
	}

	// once more: nothing left to do
	if p := plan(); len(p.Actions) != 0 || p.Counts["already"] != 2 {
		t.Fatalf("after apply: %+v", p)
	}

	// undo: everything back as it was, the record gone
	if w := call(mux, "POST", "/builder-api/seed/undo", testKey, `{"run":"lv-x"}`); w.Code != 400 {
		t.Fatalf("a wrong run id: %d", w.Code)
	}
	w = call(mux, "POST", "/builder-api/seed/undo", testKey, `{"run":"`+res.Run+`"}`)
	if w.Code != 200 || !strings.Contains(w.Body.String(), `"undone":2`) {
		t.Fatalf("undo: %d %s", w.Code, w.Body)
	}
	if !reflect.DeepEqual(snapshotStore(fc.m), before) {
		for k, v := range snapshotStore(fc.m) {
			if v != before[k] {
				t.Errorf("%s after undo:\n%s\nwas\n%s", k, v, before[k])
			}
		}
	}

	// an edit after the run is not undone over
	p = plan()
	w = call(mux, "POST", "/builder-api/seed/apply", testKey, `{"fingerprint":"`+p.Fingerprint+`"}`)
	json.Unmarshal(w.Body.Bytes(), &res)
	fc.m["v-ami"].Content["word"] = "ami (edited)"
	w = call(mux, "POST", "/builder-api/seed/undo", testKey, `{"run":"`+res.Run+`"}`)
	if !strings.Contains(w.Body.String(), `"undone":1`) || !strings.Contains(w.Body.String(), "changed since the run") {
		t.Fatalf("undo over an edit: %s", w.Body)
	}
	if fc.m["v-ami"].Content["word"] != "ami (edited)" {
		t.Error("the edit was undone")
	}
}
