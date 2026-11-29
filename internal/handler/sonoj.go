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

// ListenClip is what a listening item plays: its own content "audio_url",
// else the recording of its content "sono" (a word, looked up in
// internal/sonoj when the page is made, so a new voice reaches the items
// without touching them); nil for anything else. The file's URL is named
// by id, never by the word. Before the answer the page shows only the
// clip's URL, speaker and licence: the source's title and page name the
// word, so they wait for the verdict.
func ListenClip(item *model.ContentItem) *sonoj.Clip {
	if item == nil || item.Type != "listening" {
		return nil
	}
	if u := item.AudioURL(); u != "" {
		return sonoj.ForItem(item.Answer(), u, false)
	}
	return sonoj.ForWord(item.Sono())
}

// ItemClip is what the verdict plays, now that the word is on screen: a
// vocab card's word or a listening item's recording.
func ItemClip(item *model.ContentItem) *sonoj.Clip {
	if c := VocabClip(item); c != nil {
		return c
	}
	return ListenClip(item)
}
