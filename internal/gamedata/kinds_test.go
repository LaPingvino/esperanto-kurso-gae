package gamedata

import (
	"encoding/json"
	"os"
	"testing"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
)

// TestPhrasebookAndImageItems: the game asks a phrasebook item with options
// as a multiple choice, and leaves image items out (it draws no pictures, so
// the word would stand beside its own answer), and listening items (it plays
// no word audio yet); content/builder's files.
func TestPhrasebookAndImageItems(t *testing.T) {
	n := map[string]int{}
	for _, f := range []string{"../../content/builder/95-frazaro.json", "../../content/builder/96-bildekzercoj.json", "../../content/builder/97-auskultado.json"} {
		raw, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		var items []*model.ContentItem
		if err := json.Unmarshal(raw, &items); err != nil {
			t.Fatal(err)
		}
		for _, it := range items {
			e := exerciseOf(it)
			switch it.Type {
			case "image", "listening":
				if e != nil {
					t.Errorf("%s: the game asks a %s item (%c)", it.Slug, it.Type, e.Kind)
				}
			case "phrasebook":
				if e == nil || e.Kind != 'M' || e.Options[e.Correct] != it.Answer() {
					t.Errorf("%s: %+v, want a multiple choice with %q", it.Slug, e, it.Answer())
				}
			}
			n[it.Type]++
		}
	}
	if n["image"] == 0 || n["phrasebook"] == 0 || n["listening"] == 0 {
		t.Errorf("kinds %v", n)
	}
}
