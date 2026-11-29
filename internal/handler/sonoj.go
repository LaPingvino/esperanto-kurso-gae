package handler

import (
	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/sonoj"
)

// VocabClip is what a vocab card plays (internal/sonoj): the item's own
// content "audio_url", else its word's recording; nil for anything else
// and for affixes (they are not spoken alone). Templates show it only
// where the Esperanto word is already on screen: a play button where the
// word is still to be typed would give the answer away.
func VocabClip(item *model.ContentItem) *sonoj.Clip {
	if item == nil || item.Type != "vocab" {
		return nil
	}
	root := false
	for _, t := range item.Tags {
		switch t {
		case "sufikso", "prefikso":
			return nil
		case "radiko":
			root = true
		}
	}
	own, _ := item.Content["audio_url"].(string)
	return sonoj.ForItem(item.Word(), own, root)
}
