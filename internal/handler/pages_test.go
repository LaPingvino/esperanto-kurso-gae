package handler

import (
	"strings"
	"testing"
	"time"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
)

func pics() []*model.ContentItem {
	return []*model.ContentItem{
		item("o-1", "bildoj-objektoj", 1, 820), item("o-2", "bildoj-objektoj", 2, 820),
		item("b-1", "bildoj-bestoj", 1, 830),
		item("z-1", "zagr-l01", 1, 1000),
		item("p-1", "participoj", 1, 1500), item("p-2", "participoj", 2, 1520),
	}
}

// A newcomer starts with the A0 picture series in topic order, whatever
// their (unplaced, B1-looking) starting rating says; after it, the spread
// over the levels their unsure rating may be at, low to high (one per
// level), so someone who knows more can skip ahead.
func TestHomeNewcomer(t *testing.T) {
	items := append(pics(), item("z-2", "zagr-l01", 2, 1000), item("z-3", "zagr-l01", 3, 1000), item("p-3", "participoj", 3, 1520))
	hv := buildHome(allSeries(items, nil, time.Now()), false, 1500, 350)
	if !hv.Intro || hv.Next == nil || hv.Next.Slug != "bildoj-objektoj" {
		t.Fatalf("newcomer's next = %+v, want the first picture series", hv.Next)
	}
	if len(hv.Today) != 3 || hv.Today[0].State != "now" || hv.Today[1].Slug != "zagr-l01" || hv.Today[2].Slug != "participoj" || hv.Today[2].State != "new" {
		t.Errorf("newcomer's today = %+v", hv.Today)
	}
}

func TestHomePlaced(t *testing.T) {
	now := time.Now()
	at := []*model.Attempt{
		{ContentItemID: "z-1", Correct: true, Timestamp: now},
		{ContentItemID: "p-1", Correct: true, Timestamp: now},
	}
	hv := buildHome(allSeries(pics(), at, now), true, 1450, 100)
	if hv.Intro || hv.Next == nil || hv.Next.Slug != "participoj" || hv.Next.NextSlug != "p-2" {
		t.Fatalf("next = %+v, want participoj at p-2", hv.Next)
	}
	if hv.Today[0].Slug != "zagr-l01" || hv.Today[0].State != "done" {
		t.Errorf("today starts with %+v, want the series finished today", hv.Today[0])
	}
}

func TestMapStations(t *testing.T) {
	st := buildMap(allSeries(pics(), nil, time.Now()), "A1", nil)
	want := map[string]string{"A0": "done", "A1": "here", "A2": "empty", "B1": "ahead", "C2": "empty"}
	for _, s := range st {
		if w, ok := want[s.Level]; ok && s.State != w {
			t.Errorf("%s is %s, want %s", s.Level, s.State, w)
		}
	}
	if st[1].Here == nil || st[1].Here.Slug != "zagr-l01" {
		t.Errorf("A1 opens into %+v, want zagr-l01", st[1].Here)
	}
}

// Two series of the same readings (literatura / literaturo) show once.
func TestDuplicateSeries(t *testing.T) {
	r := func(slug, series, title string) *model.ContentItem {
		return &model.ContentItem{Slug: slug, SeriesSlug: series, Type: "reading", Content: map[string]interface{}{"title": title}}
	}
	s := allSeries([]*model.ContentItem{r("a", "literatura", "La Eta Princo"), r("b", "literaturo", "La Eta Princo")}, nil, time.Now())
	if len(s) != 1 {
		t.Errorf("got %d series, want 1", len(s))
	}
}

func TestFormatProse(t *testing.T) {
	b := FormatProse("Kvin komencoj.\n\nAntaŭpartoj:\nKI- = demanda\nTI- = montra\n\nEkzemploj: Kiu venis? Neniu venis.\n\nNun-tempo — AS-finaĵo: la ago estas reala.")
	kinds := ""
	for _, x := range b {
		kinds += x.Kind + " "
	}
	if kinds != "p h table h examples p " {
		t.Fatalf("blocks %q", kinds)
	}
	if b[2].Rows[0] != [2]string{"KI-", "demanda"} || len(b[4].Items) != 2 || b[5].Term != "Nun-tempo — AS-finaĵo:" {
		t.Errorf("blocks %+v", b)
	}
}

// An unsure rating spreads the suggestions over A0–B2, low to high; a sure
// one keeps them just above the rating.
func TestPathSpread(t *testing.T) {
	series := allSeries(threeEach(
		item("a-1", "a0-x", 1, 900), item("b-1", "a1-x", 1, 1100), item("c-1", "a1-y", 1, 1150),
		item("d-1", "b1-x", 1, 1500), item("e-1", "b2-x", 1, 1700), item("f-1", "c1-x", 1, 1900),
	), nil, time.Now())
	var got []string
	for _, sp := range pathFrom(series, 1500, 350).Suggested {
		got = append(got, sp.Slug)
	}
	if strings.Join(got, " ") != "a0-x a1-x b1-x b2-x" {
		t.Errorf("unsure: %v, want one per level A0–B2, low to high", got)
	}
	got = nil
	for _, sp := range pathFrom(series, 1500, 80).Suggested {
		got = append(got, sp.Slug)
	}
	if len(got) == 0 || got[0] != "b1-x" {
		t.Errorf("sure: %v, want b1-x first", got)
	}
}

// threeEach makes each item a series of three (the spread offers no
// shorter one, spreadMin), the copies after it at its rating.
func threeEach(its ...*model.ContentItem) []*model.ContentItem {
	var out []*model.ContentItem
	for _, it := range its {
		out = append(out, it)
		for k := 2; k <= 3; k++ {
			c := item(it.Slug+"-"+itoa(k), it.SeriesSlug, k, it.Rating)
			c.Type = it.Type
			out = append(out, c)
		}
	}
	return out
}

// The spread places a learner: a course is offered at its first lesson
// not done (never at a later one because its level is in range), and not
// while a lesson of it is under way; video series and series of fewer
// than three items are left out (a playtest got Mazi, Pasporto, one-item
// series and Zagreba metodo leciono 9).
func TestSpreadPlaces(t *testing.T) {
	video := func(slug, series string, order int, rating float64) *model.ContentItem {
		it := item(slug, series, order, rating)
		it.Type = "video"
		return it
	}
	its := threeEach(
		item("l1", "zagr-l01", 1, 950), item("l2", "zagr-l02", 1, 1000), item("l9", "zagr-l09", 1, 1450),
		item("l12", "zagr-l12", 1, 1650), item("r", "legado-b2", 1, 1700),
		video("m", "mazi", 1, 1100), video("ps", "pasporto", 1, 1300),
	)
	its = append(its, item("e1", "lit-eta-princo", 1, 1200), item("v1", "zagr-vok", 1, 1250), item("v2", "zagr-vok", 2, 1250))
	slugs := func(p learningPath) string {
		var s []string
		for _, sp := range p.Suggested {
			s = append(s, sp.Slug)
		}
		return strings.Join(s, " ")
	}
	// rd 350 at 1500: the window is 800–1800 (B2 at most)
	if got := slugs(spreadFrom(allSeries(its, nil, time.Now()), 1500, 350)); got != "zagr-l01 legado-b2" {
		t.Errorf("fresh: %q, want zagr-l01 (not l09, l12; no mazi, pasporto, lit-eta-princo, zagr-vok) and legado-b2", got)
	}
	// lessons 1 and 2 done: lesson 3 is not there, so lesson 9 is the next
	var done []*model.Attempt
	for _, s := range []string{"l1", "l1-2", "l1-3", "l2", "l2-2", "l2-3"} {
		done = append(done, &model.Attempt{ContentItemID: s, Correct: true})
	}
	if got := slugs(spreadFrom(allSeries(its, done, time.Now()), 1500, 350)); got != "zagr-l09 legado-b2" {
		t.Errorf("two lessons done: %q, want zagr-l09 then legado-b2", got)
	}
	// a lesson under way: the course is in Continue, not offered again
	p := spreadFrom(allSeries(its, append(done, &model.Attempt{ContentItemID: "l9", Correct: true}), time.Now()), 1500, 350)
	if got := slugs(p); got != "legado-b2" || len(p.Continue) != 1 || p.Continue[0].Slug != "zagr-l09" {
		t.Errorf("lesson 9 under way: suggested %q, continue %d", got, len(p.Continue))
	}
}

// The level shown is cautious: a new account is A0, not the B1 its 1500
// would say; a settled one shows its own.
func TestShownLevel(t *testing.T) {
	if l := (&model.User{Rating: 1500, RD: 350}).CEFRLevel(); l != "A0" {
		t.Errorf("new account: %s", l)
	}
	if l := (&model.User{Rating: 1500, RD: 40}).CEFRLevel(); l != "A2" && l != "B1" {
		t.Errorf("settled at 1500: %s", l)
	}
}

// A started collection (a literature block) doesn't hold "next" while a
// course is there to follow.
func TestHomeCourseBeforeCollection(t *testing.T) {
	now := time.Now()
	items := []*model.ContentItem{
		item("l-1", "literaturo", 1, 1500), item("l-2", "literaturo", 2, 1500),
		item("g-1", "gramatiko-participoj-ekz", 1, 1450), item("g-2", "gramatiko-participoj-ekz", 2, 1460),
	}
	at := []*model.Attempt{{ContentItemID: "l-1", Correct: true, Timestamp: now}}
	hv := buildHome(allSeries(items, at, now), true, 1480, 80)
	if hv.Next == nil || hv.Next.Slug != "gramatiko-participoj-ekz" {
		t.Fatalf("next = %+v, want the course", hv.Next)
	}
}
