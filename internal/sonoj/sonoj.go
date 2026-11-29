// Package sonoj gives the site's word audio: a recording per word, through
// vortsonoj.json (see README.md), served from static/sonoj/.
//
// The audio source is per row and swappable: each row names its Source
// ("lingua-libre" now; "piper" once the Esperanto Piper voice is out). Where
// a word has rows from several sources, Order decides which one plays; an
// item's own content "audio_url" comes before all of them (ForItem).
package sonoj

import (
	_ "embed"
	"encoding/json"
	"sort"
	"strings"
)

// Base is the URL every audio file is served under (static/sonoj/).
const Base = "/static/sonoj/"

// The sources a row can name.
const (
	LinguaLibre = "lingua-libre" // volunteers' recordings on Wikimedia Commons (cmd/lingualibre)
	Piper       = "piper"        // the Esperanto Piper voice (not yet released)
)

// Order is which source plays when a word has rows from several: the first
// one listed that has the word. Swapping the voice is a change here.
var Order = []string{LinguaLibre, Piper}

// Clip is one row of vortsonoj.json: one recording of one word.
type Clip struct {
	Word       string   `json:"word"`                  // the word as spoken (akvo, ruĝa, manĝi, kiu)
	Roots      []string `json:"roots,omitempty"`       // root cards it also serves (akv → akvo), chosen when the file was made
	File       string   `json:"file"`                  // path under static/sonoj/, named by id, never by the word
	Source     string   `json:"source"`                // LinguaLibre, Piper, …
	Title      string   `json:"title,omitempty"`       // the source's own name for the file (File:LL-Q143 (epo)-…)
	Page       string   `json:"page,omitempty"`        // the file's page at its source (the Commons file page)
	Speaker    string   `json:"speaker,omitempty"`     // who speaks (the Lingua Libre user)
	Author     string   `json:"author,omitempty"`      // the author as the source credits it
	License    string   `json:"license"`               // CC0 1.0, CC BY 4.0, CC BY-SA 4.0, …
	LicenseURL string   `json:"license_url,omitempty"` // the licence's deed
	Seconds    float64  `json:"seconds,omitempty"`     // the served file's length
}

// URL is where the clip is served: under Base, or as given when File is a
// full URL or path (an item's own audio_url).
func (c *Clip) URL() string {
	if strings.HasPrefix(c.File, "/") || strings.Contains(c.File, "://") {
		return c.File
	}
	return Base + c.File
}

//go:embed vortsonoj.json
var data []byte

var (
	all   []*Clip
	words = map[string]*Clip{} // word as spoken → the clip that plays
	roots = map[string]*Clip{} // root card's word → the clip that plays
)

func rank(source string) int {
	for i, s := range Order {
		if s == source {
			return i
		}
	}
	return len(Order)
}

func init() { load(data) }

func load(b []byte) {
	all, words, roots = nil, map[string]*Clip{}, map[string]*Clip{}
	if err := json.Unmarshal(b, &all); err != nil {
		panic("sonoj: vortsonoj.json: " + err.Error())
	}
	better := func(m map[string]*Clip, k string, c *Clip) {
		if old := m[k]; old == nil || rank(c.Source) < rank(old.Source) {
			m[k] = c
		}
	}
	for _, c := range all {
		if rank(c.Source) == len(Order) {
			continue // a source not (yet) in Order never plays
		}
		better(words, norm(c.Word), c)
		for _, r := range c.Roots {
			better(roots, norm(r), c)
		}
	}
}

func norm(w string) string { return strings.ToLower(strings.TrimSpace(w)) }

// All returns the clips that play, by word: what the credits page lists.
func All() []*Clip {
	seen := map[*Clip]bool{}
	var out []*Clip
	for _, m := range []map[string]*Clip{words, roots} {
		for _, c := range m {
			if !seen[c] {
				seen[c] = true
				out = append(out, c)
			}
		}
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Word < out[j].Word })
	return out
}

// ForWord returns the clip of a word exactly as written, or nil: a form
// ("hundoj") never plays another form ("hundo").
func ForWord(word string) *Clip { return words[norm(word)] }

// ForVocab returns the clip of a vocab card's word, or nil. A root card
// (the Zagreb vocabulary keeps roots: akv) plays the word chosen for that
// root when the file was made (akvo); the clip's Word says which.
func ForVocab(word string, root bool) *Clip {
	if root {
		return roots[norm(word)]
	}
	return ForWord(word)
}

// ForItem returns what a vocab item plays: its own content "audio_url"
// when it has one (an item can bring its own recording), else the word's
// clip.
func ForItem(word, audioURL string, root bool) *Clip {
	if u := strings.TrimSpace(audioURL); u != "" {
		return &Clip{Word: word, File: u, Source: "item"}
	}
	return ForVocab(word, root)
}
