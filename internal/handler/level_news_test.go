package handler

import (
	"testing"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
)

// TestLevelNews: the level-up line follows the level the site shows
// (rating − 2·RD), not the raw rating (playtest 2026-11-29: "new level:
// A2" on a learner shown A0, "C1" on one shown B1).
func TestLevelNews(t *testing.T) {
	for _, c := range []struct {
		name          string
		before, after model.User
		up            bool
	}{
		// raw 1199 → 1207 crosses A1/A2; shown 893 → 901 stays A0
		{"raw crossing, shown not", model.User{Rating: 1199, RD: 153}, model.User{Rating: 1207, RD: 153}, false},
		// raw 1795 → 1807 crosses B2/C1; shown stays B1
		{"raw C1, shown B1", model.User{Rating: 1795, RD: 181}, model.User{Rating: 1807, RD: 176}, false},
		// shown 1190 → 1210: A1 → A2
		{"shown crossing", model.User{Rating: 1490, RD: 150}, model.User{Rating: 1500, RD: 145}, true},
		// shown up but not placed (RD ≥ 250): no level shown yet
		{"not placed", model.User{Rating: 1580, RD: 290}, model.User{Rating: 1610, RD: 255}, false},
		// shown down
		{"down", model.User{Rating: 1500, RD: 145}, model.User{Rating: 1480, RD: 150}, false},
	} {
		up, _ := levelNews(&c.before, &c.after)
		if up != c.up {
			t.Errorf("%s: shown %s → %s: up %v, want %v", c.name, c.before.CEFRLevel(), c.after.CEFRLevel(), up, c.up)
		}
	}
	// the crossroads comes on the step that reaches B1, whatever the shown
	// level's step: 1790±200 (not yet) → 1800±190
	b, a := model.User{Rating: 1790, RD: 200}, model.User{Rating: 1800, RD: 190}
	if _, h := levelNews(&b, &a); !h {
		t.Error("the step reaching B1 gave no crossroads")
	}
	if _, h := levelNews(&a, &model.User{Rating: 1810, RD: 185}); h {
		t.Error("the crossroads again after B1")
	}
}

// TestReachedB1Shown: the crossroads' B1 is the shown level's (playtest
// 2026-11-29: "you reached B1" at 1413 ± 192, shown A1).
func TestReachedB1Shown(t *testing.T) {
	for _, c := range []struct {
		u    model.User
		want bool
	}{
		{model.User{Rating: 1413, RD: 192}, false}, // shown A1
		{model.User{Rating: 1722, RD: 164}, false}, // shown A2
		{model.User{Rating: 1800, RD: 190}, true},  // shown 1420: B1
		{model.User{Rating: 1500, RD: 50}, true},   // shown 1400
	} {
		if got := c.u.ReachedB1(); got != c.want {
			t.Errorf("%v ± %v (shown %s): ReachedB1 %v, want %v", c.u.Rating, c.u.RD, c.u.CEFRLevel(), got, c.want)
		}
	}
}
