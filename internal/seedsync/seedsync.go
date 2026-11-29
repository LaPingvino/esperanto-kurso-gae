// Package seedsync brings live seed items up to the committed seed, where
// nobody has edited them: the path by which a changed or retired seed item
// reaches the site without an admin seed load (docs/BUILDER.md, "Seed
// changes").
//
// Three inputs, two of them in the deployed binary, so the server decides
// both ends and the caller sends only a plan's fingerprint:
//
//   - the current seed (seed.FS, seed/*.json): what an item should be now;
//     an item no longer in it is retired;
//   - the seed's earlier versions (seed.Was, seed/was/*.json, written by
//     cmd/seed-was from a git revision): what an unedited live item can be;
//   - the live item.
//
// The guard is a three-way merge per content key: a patch writes only the
// keys the seed changed, and only where the live item still has, on each of
// them, the value of one earlier seed version. A live item that differs
// there (an admin edit) is skipped and reported, never overwritten; keys and
// fields the seed did not change (tags, series labels set on the site,
// ratings) are left as they are live. Retiring needs the live item to be an
// earlier seed version whole (type, content, status). Only items with
// AuthorID "seed" are touched, and they keep that mark: what the builder
// changed is recorded on the item under UndoKey (by "builder", with the run
// id), and Undo puts it back.
package seedsync

import (
	"encoding/json"
	"fmt"
	"io/fs"
	"path"
	"sort"
	"strings"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
)

const (
	// UndoKey holds, in an item's content, what each run changed (a stack).
	UndoKey = "seed_undo"
	// RetiredStatus hides an item everywhere (public lists filter on
	// "approved"); its page answers 404. Nothing is deleted.
	RetiredStatus = "retired"
	// SeedOrigin is the AuthorID of seed items, the only ones touched.
	SeedOrigin = "seed"
)

// Prior is an earlier seed version of one item (a seed/was/*.json entry).
type Prior struct {
	Slug    string         `json:"slug"`
	Rev     string         `json:"rev"`
	Type    string         `json:"type"`
	Content map[string]any `json:"content"`
	Status  string         `json:"status,omitempty"`
}

// Action is one change of the plan.
type Action struct {
	Slug string   `json:"slug"`
	Kind string   `json:"kind"`           // "patch" | "retire"
	Keys []string `json:"keys,omitempty"` // patch: the content keys written
	Rev  string   `json:"rev"`            // the earlier seed version the live item matched
}

// Skip is a candidate left alone, and why.
type Skip struct {
	Slug string `json:"slug"`
	Why  string `json:"why"`
}

// Report is a plan: the actions, what is already done, what is skipped.
type Report struct {
	Actions []Action `json:"actions"`
	Already []string `json:"already"`
	Skipped []Skip   `json:"skipped"`
}

// Snapshot is what a run changed on one item.
type Snapshot struct {
	Run    string         `json:"run"`
	By     string         `json:"by"` // "builder": the origin mark of the change
	Kind   string         `json:"kind"`
	Status string         `json:"status,omitempty"` // retire: the status before
	Before map[string]any `json:"before,omitempty"` // patch: each written key's value before
	Absent []string       `json:"absent,omitempty"` // patch: written keys that were not there
	After  string         `json:"after"`            // Fingerprint of the item as the run left it
}

// LoadSeed reads every *.json at the top of fsys (the seed's files) into
// slug → item. A slug in two files that disagree on type or content is in
// conflicts (and not in the map): which one is meant is not clear.
func LoadSeed(fsys fs.FS) (map[string]*model.ContentItem, []string, error) {
	names, err := fs.Glob(fsys, "*.json")
	if err != nil {
		return nil, nil, err
	}
	out := map[string]*model.ContentItem{}
	bad := map[string]bool{}
	for _, n := range names {
		raw, err := fs.ReadFile(fsys, n)
		if err != nil {
			return nil, nil, err
		}
		var items []*model.ContentItem
		if err := json.Unmarshal(raw, &items); err != nil {
			return nil, nil, fmt.Errorf("%s: %w", n, err)
		}
		for _, it := range items {
			if it.Slug == "" {
				continue
			}
			if old, ok := out[it.Slug]; ok {
				if old.Type != it.Type || !SameContent(old.Content, it.Content) {
					bad[it.Slug] = true
				}
				continue
			}
			out[it.Slug] = it
		}
	}
	var conflicts []string
	for s := range bad {
		delete(out, s)
		conflicts = append(conflicts, s)
	}
	sort.Strings(conflicts)
	return out, conflicts, nil
}

// LoadPrior reads every *.json under dir in fsys (seed/was) into slug → its
// earlier versions, newest file first (files are named so that a later one
// sorts later).
func LoadPrior(fsys fs.FS, dir string) (map[string][]Prior, error) {
	names, err := fs.Glob(fsys, path.Join(dir, "*.json"))
	if err != nil {
		return nil, err
	}
	sort.Sort(sort.Reverse(sort.StringSlice(names)))
	out := map[string][]Prior{}
	for _, n := range names {
		raw, err := fs.ReadFile(fsys, n)
		if err != nil {
			return nil, err
		}
		var ps []Prior
		if err := json.Unmarshal(raw, &ps); err != nil {
			return nil, fmt.Errorf("%s: %w", n, err)
		}
		for _, p := range ps {
			out[p.Slug] = append(out[p.Slug], p)
		}
	}
	return out, nil
}

// strip is the content without the undo record.
func strip(c map[string]any) map[string]any {
	if _, ok := c[UndoKey]; !ok {
		return c
	}
	out := make(map[string]any, len(c))
	for k, v := range c {
		if k != UndoKey {
			out[k] = v
		}
	}
	return out
}

func norm(v any) string {
	b, _ := json.Marshal(v)
	return string(b)
}

// SameContent: equal content, the undo record aside (nil and {} alike).
func SameContent(a, b map[string]any) bool {
	a, b = strip(a), strip(b)
	if len(a) == 0 && len(b) == 0 {
		return true
	}
	return norm(a) == norm(b)
}

func sameValue(a, b any) bool { return norm(a) == norm(b) }

func status(s string) string {
	if s == "" {
		return "approved" // what a seed load makes of a seed item without one
	}
	return s
}

// Fingerprint of an item's state as a run sees it (type, status, content
// without the undo record): undo puts back only what is still so.
func Fingerprint(it *model.ContentItem) string {
	return norm([]any{it.Type, status(it.Status), strip(it.Content)})
}

// changedKeys are the content keys whose value differs between a and b.
func changedKeys(a, b map[string]any) []string {
	var keys []string
	seen := map[string]bool{}
	for _, m := range []map[string]any{a, b} {
		for k := range m {
			if k == UndoKey || seen[k] {
				continue
			}
			seen[k] = true
			va, oka := a[k]
			vb, okb := b[k]
			if oka != okb || !sameValue(va, vb) {
				keys = append(keys, k)
			}
		}
	}
	sort.Strings(keys)
	return keys
}

// offKeys are those of keys on which a and b differ (or one lacks it).
func offKeys(keys []string, a, b map[string]any) []string {
	var off []string
	for _, k := range keys {
		va, oka := a[k]
		vb, okb := b[k]
		if oka != okb || !sameValue(va, vb) {
			off = append(off, k)
		}
	}
	return off
}

// Decide is the plan for one candidate: an action, already (true), or a
// reason to skip. live may be nil.
func Decide(slug string, cur *model.ContentItem, prior []Prior, live *model.ContentItem) (*Action, bool, string) {
	if live == nil {
		return nil, false, "not live"
	}
	if cur != nil && live.Type == cur.Type && SameContent(live.Content, cur.Content) {
		return nil, true, ""
	}
	if cur == nil && live.Status == RetiredStatus {
		return nil, true, ""
	}
	if live.AuthorID != SeedOrigin {
		return nil, false, fmt.Sprintf("not a seed item (author %q)", live.AuthorID)
	}
	if cur == nil {
		for _, p := range prior {
			if live.Type == p.Type && status(live.Status) == status(p.Status) && SameContent(live.Content, p.Content) {
				return &Action{Slug: slug, Kind: "retire", Rev: p.Rev}, false, ""
			}
		}
		return nil, false, "differs from every earlier seed version (an edit on the site?): left as it is"
	}
	if live.Type != cur.Type {
		return nil, false, fmt.Sprintf("type %q live, %q in the seed: left as it is", live.Type, cur.Type)
	}
	var differ []string
	for _, p := range prior {
		if p.Type != cur.Type {
			continue
		}
		keys := changedKeys(p.Content, cur.Content)
		if len(keys) == 0 {
			continue
		}
		if len(offKeys(keys, cur.Content, live.Content)) == 0 {
			return nil, true, "" // the seed's change is live (keys it did not change may differ)
		}
		off := offKeys(keys, p.Content, live.Content)
		if len(off) == 0 {
			return &Action{Slug: slug, Kind: "patch", Keys: keys, Rev: p.Rev}, false, ""
		}
		differ = append(differ, p.Rev+": "+strings.Join(off, ", "))
	}
	if len(differ) == 0 {
		return nil, false, "no earlier seed version to compare with"
	}
	return nil, false, "edited on the site since the seed (" + strings.Join(differ, "; ") + "): left as it is"
}

// Plan decides every candidate (each slug with an earlier seed version).
func Plan(cur map[string]*model.ContentItem, conflicts []string, prior map[string][]Prior, live map[string]*model.ContentItem) Report {
	r := Report{Actions: []Action{}, Already: []string{}, Skipped: []Skip{}}
	bad := map[string]bool{}
	for _, s := range conflicts {
		bad[s] = true
	}
	slugs := make([]string, 0, len(prior))
	for s := range prior {
		slugs = append(slugs, s)
	}
	sort.Strings(slugs)
	for _, s := range slugs {
		if bad[s] {
			r.Skipped = append(r.Skipped, Skip{s, "the seed files disagree on it"})
			continue
		}
		a, done, why := Decide(s, cur[s], prior[s], live[s])
		switch {
		case a != nil:
			r.Actions = append(r.Actions, *a)
		case done:
			r.Already = append(r.Already, s)
		default:
			r.Skipped = append(r.Skipped, Skip{s, why})
		}
	}
	return r
}

// Snapshots reads an item's undo stack.
func Snapshots(c map[string]any) []Snapshot {
	var out []Snapshot
	if raw, ok := c[UndoKey]; ok {
		b, _ := json.Marshal(raw)
		_ = json.Unmarshal(b, &out)
	}
	return out
}

func setSnapshots(c map[string]any, ss []Snapshot) {
	if len(ss) == 0 {
		delete(c, UndoKey)
		return
	}
	b, _ := json.Marshal(ss)
	var v any
	_ = json.Unmarshal(b, &v)
	c[UndoKey] = v
}

func copyMap(c map[string]any) map[string]any {
	out := make(map[string]any, len(c)+1)
	for k, v := range c {
		out[k] = v
	}
	return out
}

// Apply carries out a on it (the live item, changed in place) for run,
// recording the snapshot. cur is the current seed item (nil for a retire).
func Apply(it *model.ContentItem, a Action, cur *model.ContentItem, run string) {
	c := copyMap(it.Content)
	snap := Snapshot{Run: run, By: "builder", Kind: a.Kind}
	switch a.Kind {
	case "retire":
		snap.Status = it.Status
		it.Status = RetiredStatus
	case "patch":
		snap.Before = map[string]any{}
		for _, k := range a.Keys {
			if v, ok := c[k]; ok {
				snap.Before[k] = v
			} else {
				snap.Absent = append(snap.Absent, k)
			}
			if v, ok := cur.Content[k]; ok {
				c[k] = v
			} else {
				delete(c, k)
			}
		}
	}
	it.Content = c
	snap.After = Fingerprint(it)
	setSnapshots(c, append(Snapshots(c), snap))
}

// Undo puts back what run changed on it, in place. "" when undone; else why
// not: nothing of that run on top of its record, or changed since.
func Undo(it *model.ContentItem, run string) string {
	ss := Snapshots(it.Content)
	if len(ss) == 0 || ss[len(ss)-1].Run != run {
		for _, s := range ss {
			if s.Run == run {
				return "a later run changed it: undo that one first"
			}
		}
		return "nothing of this run"
	}
	top := ss[len(ss)-1]
	if Fingerprint(it) != top.After {
		return "changed since the run: left as it is"
	}
	c := copyMap(it.Content)
	switch top.Kind {
	case "retire":
		it.Status = top.Status
	case "patch":
		for k, v := range top.Before {
			c[k] = v
		}
		for _, k := range top.Absent {
			delete(c, k)
		}
	}
	setSnapshots(c, ss[:len(ss)-1])
	it.Content = c
	return ""
}
