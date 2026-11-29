package sonoj

import (
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

var free = regexp.MustCompile(`^(CC0( 1\.0)?|CC BY(-SA)? [0-9.]+)$`)

// TestTable: every row names a served file, a free licence, and (for
// Lingua Libre) its speaker, Commons page and licence deed; no file name
// gives its word away (a listening exercise must not show its answer in the
// URL).
func TestTable(t *testing.T) {
	if len(all) == 0 {
		t.Skip("no rows yet")
	}
	files := map[string]bool{}
	for _, c := range all {
		if c.Word == "" || c.File == "" || c.Source == "" {
			t.Errorf("row %+v: word, file and source are required", c)
			continue
		}
		if !free.MatchString(c.License) {
			t.Errorf("%s: licence %q is not CC0, CC BY or CC BY-SA", c.Word, c.License)
		}
		if files[c.File] {
			t.Errorf("%s: file %s named twice", c.Word, c.File)
		}
		files[c.File] = true
		if strings.Contains(strings.ToLower(filepath.Base(c.File)), strings.ToLower(c.Word)) {
			t.Errorf("%s: file name %s gives the word away", c.Word, c.File)
		}
		st, err := os.Stat(filepath.Join("..", "..", "static", "sonoj", c.File))
		if err != nil {
			t.Errorf("%s: %v", c.Word, err)
		} else if st.Size() > 64<<10 {
			t.Errorf("%s: %s is %d bytes; a word should be a few kB", c.Word, c.File, st.Size())
		}
		if c.Source == LinguaLibre && !strings.EqualFold(c.Title, "File:LL-Q143 (epo)-"+c.Speaker+"-"+c.Word+".wav") {
			t.Errorf("%s: the recording %q is not of this word by %s", c.Word, c.Title, c.Speaker)
		}
		if c.Source == LinguaLibre {
			if c.Speaker == "" || !strings.HasPrefix(c.Page, "https://commons.wikimedia.org/wiki/File:") || !strings.Contains(c.LicenseURL, "://creativecommons.org/") {
				t.Errorf("%s: a Lingua Libre row needs its speaker, Commons page and licence deed: %+v", c.Word, c)
			}
		}
	}
	// No file on disk without a row.
	ents, _ := os.ReadDir(filepath.Join("..", "..", "static", "sonoj", "vortoj"))
	for _, e := range ents {
		if !files["vortoj/"+e.Name()] {
			t.Errorf("static/sonoj/vortoj/%s has no row in vortsonoj.json", e.Name())
		}
	}
}

func TestLookup(t *testing.T) {
	defer load(data)
	load([]byte(`[
{"word":"hundo","file":"vortoj/1.mp3","source":"lingua-libre","license":"CC BY-SA 4.0"},
{"word":"akvo","roots":["akv"],"file":"vortoj/2.mp3","source":"lingua-libre","license":"CC0"},
{"word":"akvo","file":"vortoj/3.mp3","source":"piper","license":"CC0"},
{"word":"kato","file":"vortoj/4.mp3","source":"piper","license":"CC0"},
{"word":"bovo","file":"vortoj/5.mp3","source":"eSpeak","license":"CC0"}
]`))
	file := func(c *Clip) string {
		if c == nil {
			return ""
		}
		return c.File
	}
	cases := []struct {
		word string
		root bool
		want string
	}{
		{"hundo", false, "vortoj/1.mp3"},
		{"Hundo", false, "vortoj/1.mp3"},
		{"hundoj", false, ""}, // a form never plays another form
		{"hund", true, ""},    // no root chosen for it
		{"akv", true, "vortoj/2.mp3"},
		{"akv", false, ""},
		{"akvo", false, "vortoj/2.mp3"}, // Lingua Libre before Piper (Order)
		{"kato", false, "vortoj/4.mp3"}, // Piper where Lingua Libre has none
		{"bovo", false, ""},             // a source not in Order never plays
	}
	for _, c := range cases {
		if got := file(ForVocab(c.word, c.root)); got != c.want {
			t.Errorf("ForVocab(%q, %v) = %q, want %q", c.word, c.root, got, c.want)
		}
	}
	if got := ForItem("hundo", "/static/x.mp3", false); got == nil || got.URL() != "/static/x.mp3" {
		t.Errorf("an item's own audio_url comes first: %+v", got)
	}
	if got := ForVocab("hundo", false).URL(); got != "/static/sonoj/vortoj/1.mp3" {
		t.Errorf("URL = %q", got)
	}
	if n := len(All()); n != 3 {
		t.Errorf("All() = %d clips, want the 3 that play", n)
	}
}
