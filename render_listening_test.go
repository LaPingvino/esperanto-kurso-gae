package main

import (
	"bytes"
	"encoding/json"
	"os"
	"strings"
	"testing"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/handler"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
)

// TestRenderListening: every listening item of content/builder renders with
// its recording, the play and slow buttons and no autoplay; picture tiles,
// word tiles or a text field by its kind; and before the answer the page
// never names the word heard (no Commons title or page, which spell it, no
// title or word in the markup of a typed item). The verdict plays it again
// with the full credit, and the word's meaning.
func TestRenderListening(t *testing.T) {
	tmpl, err := parseTemplates()
	if err != nil {
		t.Fatal(err)
	}
	raw, err := os.ReadFile("content/builder/97-auskultado.json")
	if err != nil {
		t.Fatal(err)
	}
	var items []*model.ContentItem
	if err := json.Unmarshal(raw, &items); err != nil {
		t.Fatal(err)
	}
	kinds := map[string]int{}
	for _, it := range items {
		it.Status = "approved"
		clip := handler.ListenClip(it)
		if clip == nil {
			t.Fatalf("%s: no recording for %q", it.Slug, it.Sono())
		}
		w := it.Answer()
		u := &model.User{ID: "test-user-7", Lang: "en", UILang: "eo", Rating: 1000, RD: 200}
		var b bytes.Buffer
		if err := tmpl.ExecuteTemplate(&b, "ekzerco.html", map[string]interface{}{"User": u, "Item": it, "UILang": "eo", "CommentCount": 0, "CommentCountMyLang": 0,
			"TradukData": map[string]interface{}{"ContentID": it.Slug, "UserLang": "en", "UILang": "eo", "TranslationVotes": map[string]int{},
				"MyLangTranslations": []*model.Translation{}, "OtherTranslations": []*model.Translation{}}}); err != nil {
			t.Fatalf("%s: %v", it.Slug, err)
		}
		page := b.String()
		if !strings.Contains(page, `<audio id="sono" src="`+clip.URL()+`"`) || !strings.Contains(page, `data-play="1"`) || !strings.Contains(page, `data-play="0.7"`) {
			t.Errorf("%s: no recording or no play buttons", it.Slug)
		}
		if strings.Contains(page, "autoplay") {
			t.Errorf("%s: autoplay", it.Slug)
		}
		if strings.Contains(clip.File, w) {
			t.Errorf("%s: the file name spells %q", it.Slug, w)
		}
		for _, leak := range []string{clip.Title, clip.Page, strings.TrimPrefix(clip.Title, "File:"), "commons.wikimedia.org", "LL-Q143"} {
			if strings.Contains(page, leak) {
				t.Errorf("%s: the page shows the recording's title or page before the answer", it.Slug)
			}
		}
		title := page[strings.Index(page, "<title>"):strings.Index(page, "</title>")]
		if title != "<title>Aŭskulti — Esperanto-kurso" {
			t.Errorf("%s: the title names the word: %s", it.Slug, title)
		}
		switch {
		case it.IsChoice() && it.Content["bildoj"] == true:
			kinds["bildoj"]++
			if strings.Count(page, `class="tile pic"`) != len(it.Options()) {
				t.Errorf("%s: not %d picture tiles", it.Slug, len(it.Options()))
			}
			for _, img := range strings.Split(page, "<img")[1:] {
				tag := img[:strings.Index(img, ">")]
				for _, o := range it.Options() {
					if strings.Contains(tag, o) {
						t.Errorf("%s: a picture spells %q: %s", it.Slug, o, tag)
					}
				}
			}
		case it.IsChoice():
			kinds["vortoj"]++
			if strings.Count(page, `<label class="tile">`) != len(it.Options()) {
				t.Errorf("%s: not %d word tiles", it.Slug, len(it.Options()))
			}
		default:
			kinds["skribi"]++
			if !strings.Contains(page, `name="answer" class="answer-input"`) {
				t.Errorf("%s: no text field", it.Slug)
			}
			for _, leak := range []string{">" + w + "<", `"` + w + `"`, ": " + w + `"`, " " + w + "<"} {
				if strings.Contains(page, leak) {
					t.Errorf("%s: the page shows %q before it is heard (%q)", it.Slug, w, leak)
				}
			}
		}

		// The verdict: the word, its meaning, the play button and the credit.
		b.Reset()
		if err := tmpl.ExecuteTemplate(&b, "rezulto.html", map[string]interface{}{
			"Item": it, "Correct": false, "CorrectAnswer": w, "Gloss": handler.DefinitionFor(it, "en"), "UILang": "eo", "ContinueHref": "/",
		}); err != nil {
			t.Fatal(err)
		}
		v := b.String()
		if !strings.Contains(v, clip.URL()) || !strings.Contains(v, `href="https://commons.wikimedia.org/wiki/File:LL-Q143_`) || !strings.Contains(v, ">"+w+"<") {
			t.Errorf("%s: the verdict lacks the word, its recording or its credit", it.Slug)
		}
		if handler.DefinitionFor(it, "en") == "" {
			t.Errorf("%s: no meaning for the verdict", it.Slug)
		}
	}
	if kinds["bildoj"] == 0 || kinds["vortoj"] == 0 || kinds["skribi"] == 0 {
		t.Errorf("kinds %v", kinds)
	}
	t.Logf("%d listening items: %v", len(items), kinds)
}
