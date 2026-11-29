package handler

import (
	"context"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"

	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/ripetoj"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/stako"
)

// ratingContent is an in-memory exerciseContent with no recommendations.
type ratingContent struct {
	m   map[string]*model.ContentItem
	err error // returned by UpdateRating
}

func (f *ratingContent) GetBySlug(_ context.Context, slug string) (*model.ContentItem, error) {
	it, ok := f.m[slug]
	if !ok {
		return nil, nil
	}
	c := *it
	return &c, nil
}
func (f *ratingContent) UpdateRating(_ context.Context, slug string, r, rd, vol float64) error {
	if f.err != nil {
		return f.err
	}
	it := f.m[slug]
	it.Rating, it.RD, it.Volatility = r, rd, vol
	return nil
}
func (f *ratingContent) ApprovedShared(context.Context) ([]*model.ContentItem, error) {
	return nil, nil
}
func (f *ratingContent) ListBySeries(context.Context, string) ([]*model.ContentItem, error) {
	return nil, nil
}
func (f *ratingContent) ListApproved(context.Context, int) ([]*model.ContentItem, error) {
	return nil, nil
}
func (f *ratingContent) ListByRatingRange(context.Context, float64, float64, int) ([]*model.ContentItem, error) {
	return nil, nil
}

// ratingUsers is an in-memory exerciseUsers.
type ratingUsers struct {
	m   map[string]*model.User
	err error // returned by UpdateRating
}

func (f *ratingUsers) Create(_ context.Context, u *model.User) error {
	c := *u
	f.m[u.ID] = &c
	return nil
}
func (f *ratingUsers) UpdateRating(_ context.Context, id string, r, rd, vol float64) error {
	if f.err != nil {
		return f.err
	}
	u := f.m[id]
	u.Rating, u.RD, u.Volatility = r, rd, vol
	return nil
}
func (f *ratingUsers) UpdateStreakAndSeen(_ context.Context, id, slug string, grade int) (int, error) {
	if u := f.m[id]; u != nil {
		u.Spuro = ripetoj.Note(u.Spuro, slug, grade, time.Now())
	}
	return 1, nil
}
func (f *ratingUsers) UpdateUILang(context.Context, string, string) error       { return nil }
func (f *ratingUsers) PushPick(_ context.Context, id string, p stako.Pick) (bool, error) {
	if f.err != nil {
		return false, f.err
	}
	var ok bool
	f.m[id].Stako, ok = stako.Push(f.m[id].Stako, p, time.Now())
	return ok, nil
}
func (f *ratingUsers) TakePicks(_ context.Context, id string) ([]stako.Pick, error) {
	if f.err != nil {
		return nil, f.err
	}
	var ps []stako.Pick
	f.m[id].Stako, ps = stako.Take(f.m[id].Stako, time.Now())
	return ps, nil
}

type ratingAttempts struct {
	n   int
	err error
}

func (f *ratingAttempts) Create(context.Context, *model.Attempt) error {
	f.n++
	return f.err
}

type ratingVotes struct{}

func (ratingVotes) GetByUserAndContent(context.Context, string, string) (*model.Vote, error) {
	return nil, nil
}

type nopRenderer struct{}

func (nopRenderer) ExecuteTemplate(io.Writer, string, interface{}) error { return nil }

func newRatingHandler() (*http.ServeMux, *ratingContent, *ratingUsers, *ratingAttempts) {
	fc := &ratingContent{m: map[string]*model.ContentItem{
		"mc": {Slug: "mc", Type: "multiplechoice", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"question": "?", "options": []string{"jes", "ne"}, "correct_index": 0}},
		"mc4": {Slug: "mc4", Type: "multiplechoice", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"question": "?", "options": []string{"a", "b", "c", "d"}, "correct_index": 0}},
		"fintesto": {Slug: "fintesto", Type: "multiplechoice", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"question": "?", "options": []string{"a", "b", "c"}, "correct_index": 0, "checkpoint": true}},
		"plenigo": {Slug: "plenigo", Type: "fillin", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"question": "La ___ estas granda.", "answers": []string{"domo"}}},
		"karto": {Slug: "karto", Type: "vocab", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"word": "hundo"}},
		"auskulti": {Slug: "auskulti", Type: "listening", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"question": "Kion vi aŭdas?", "sono": "ŝipo", "answer": "ŝipo"}},
		"auskulti-elekti": {Slug: "auskulti-elekti", Type: "listening", Status: "approved", Rating: 1500, RD: 350, Volatility: 0.06,
			Content: map[string]any{"question": "Kion vi aŭdas?", "sono": "ŝipo", "answer": "ŝipo", "options": []string{"ŝipo", "ĉipo"}, "correct_index": 0}},
	}}
	fu := &ratingUsers{m: map[string]*model.User{}}
	fa := &ratingAttempts{}
	h := NewExerciseHandler(nopRenderer{}, fc, fu, fa, ratingVotes{})
	mux := http.NewServeMux()
	mux.HandleFunc("POST /ekzerco/{slug}/provo", h.SubmitAttempt)
	mux.HandleFunc("POST /ekzerco/{slug}/jugxo", h.JudgeExercise)
	return mux, fc, fu, fa
}

// post sends a form as the given user (nil: a new anonymous learner) and
// returns the learner the handler created or used.
func post(t *testing.T, mux *http.ServeMux, fu *ratingUsers, u *model.User, path string, form url.Values) *model.User {
	t.Helper()
	r := httptest.NewRequest(http.MethodPost, path, strings.NewReader(form.Encode()))
	r.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	if u != nil {
		c := *fu.m[u.ID]
		r = r.WithContext(context.WithValue(r.Context(), UserContextKey, &c))
	}
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != http.StatusOK {
		t.Fatalf("%s: status %d: %s", path, w.Code, w.Body)
	}
	if u != nil {
		return fu.m[u.ID]
	}
	if len(fu.m) != 1 {
		t.Fatalf("want one anonymous user, have %d", len(fu.m))
	}
	for _, nu := range fu.m {
		return nu
	}
	return nil
}

// step checks one verdict: the learner moves by userDir, the item the other
// way, and both RDs shrink.
func step(t *testing.T, name string, before, after model.User, itemBefore, itemAfter model.ContentItem, userDir float64) {
	t.Helper()
	if (after.Rating-before.Rating)*userDir <= 0 {
		t.Errorf("%s: user rating %v -> %v, want direction %v", name, before.Rating, after.Rating, userDir)
	}
	if (itemAfter.Rating-itemBefore.Rating)*userDir >= 0 {
		t.Errorf("%s: item rating %v -> %v, want direction %v", name, itemBefore.Rating, itemAfter.Rating, -userDir)
	}
	if after.RD >= before.RD || itemAfter.RD >= itemBefore.RD {
		t.Errorf("%s: RDs must shrink: user %v -> %v, item %v -> %v", name, before.RD, after.RD, itemBefore.RD, itemAfter.RD)
	}
}

func TestVerdictUpdatesBothRatings(t *testing.T) {
	mux, fc, fu, fa := newRatingHandler()

	// A right typed answer from a new learner.
	item0 := *fc.m["plenigo"]
	u := post(t, mux, fu, nil, "/ekzerco/plenigo/provo", url.Values{"answer": {"domo"}})
	start := *model.NewUser("", "")
	u1, item1 := *u, *fc.m["plenigo"]
	step(t, "right answer", start, u1, item0, item1, +1)

	// Then a wrong one.
	post(t, mux, fu, u, "/ekzerco/plenigo/provo", url.Values{"answer": {"dome"}})
	u2, item2 := *fu.m[u.ID], *fc.m["plenigo"]
	step(t, "wrong answer", u1, u2, item1, item2, -1)

	// A flashcard self-judgement: known, then not known.
	card0 := *fc.m["karto"]
	post(t, mux, fu, u, "/ekzerco/karto/jugxo", url.Values{"judgment": {"bone"}})
	u3, card1 := *fu.m[u.ID], *fc.m["karto"]
	step(t, "judged bone", u2, u3, card0, card1, +1)

	post(t, mux, fu, u, "/ekzerco/karto/jugxo", url.Values{"judgment": {"ne-sciis"}})
	u4, card2 := *fu.m[u.ID], *fc.m["karto"]
	step(t, "judged ne-sciis", u3, u4, card1, card2, -1)

	if fa.n != 4 {
		t.Errorf("attempts recorded: %d, want 4", fa.n)
	}
}

// TestVerdictSurvivesStoreErrors: failing stores are logged, and the learner
// still gets the verdict.
func TestVerdictSurvivesStoreErrors(t *testing.T) {
	mux, fc, fu, fa := newRatingHandler()
	fa.err = errors.New("attempt store down")
	fc.err = errors.New("content store down")
	fu.err = errors.New("user store down")
	u := post(t, mux, fu, nil, "/ekzerco/plenigo/provo", url.Values{"answer": {"domo"}})
	post(t, mux, fu, u, "/ekzerco/mc/provo", url.Values{"answer": {"jes"}})
	if fc.m["plenigo"].Rating != 1500 || fc.m["mc"].Rating != 1500 {
		t.Errorf("item rating changed despite the store error")
	}
}

// TestListeningRatings: a typed listening answer moves both ratings, in the
// x- and h-systems too; a listening item answered by choosing moves
// neither at once (it waits on the stack, internal/stako; "Mi ne scias" on
// it too), though its attempt and the trace still count.
func TestListeningRatings(t *testing.T) {
	mux, fc, fu, fa := newRatingHandler()
	it0 := *fc.m["auskulti"]
	u := post(t, mux, fu, nil, "/ekzerco/auskulti/provo", url.Values{"answer": {"shipo"}})
	start := *model.NewUser("", "")
	u1, it1 := *u, *fc.m["auskulti"]
	step(t, "typed in the h-system", start, u1, it0, it1, +1)
	post(t, mux, fu, u, "/ekzerco/auskulti/provo", url.Values{"answer": {"sxipo"}})
	u2, it2 := *fu.m[u.ID], *fc.m["auskulti"]
	step(t, "typed in the x-system", u1, u2, it1, it2, +1)
	post(t, mux, fu, u, "/ekzerco/auskulti/provo", url.Values{"answer": {"sipo"}})
	u3, it3 := *fu.m[u.ID], *fc.m["auskulti"]
	step(t, "typed wrong", u2, u3, it2, it3, -1)

	for _, form := range []url.Values{{"answer": {"ŝipo"}}, {"answer": {"ĉipo"}}} {
		post(t, mux, fu, u, "/ekzerco/auskulti-elekti/provo", form)
	}
	post(t, mux, fu, u, "/ekzerco/auskulti-elekti/jugxo", url.Values{"judgment": {"ne-sciis"}})
	u4, pick := *fu.m[u.ID], *fc.m["auskulti-elekti"]
	if u4.Rating != u3.Rating || u4.RD != u3.RD || pick.Rating != 1500 || pick.RD != 350 {
		t.Errorf("a pick moved the ratings: user %v/%v -> %v/%v, item %v/%v", u3.Rating, u3.RD, u4.Rating, u4.RD, pick.Rating, pick.RD)
	}
	if fa.n != 6 {
		t.Errorf("attempts recorded: %d, want 6", fa.n)
	}
	if len(u4.Spuro) <= len(u3.Spuro) {
		t.Errorf("the pick is not in the repetition trace (%d -> %d bytes)", len(u3.Spuro), len(u4.Spuro))
	}
}

// TestStackSettles: picks move nothing until a checkpoint; a retry adds
// nothing; the checkpoint settles them (both sides), and a learner whose
// picks were right ends higher than one who only typed; a wrong checkpoint
// shrinks what right picks gain.
func TestStackSettles(t *testing.T) {
	mux, fc, fu, _ := newRatingHandler()
	u := post(t, mux, fu, nil, "/ekzerco/mc/provo", url.Values{"answer": {"jes"}})
	post(t, mux, fu, u, "/ekzerco/mc4/provo", url.Values{"answer": {"a"}})
	post(t, mux, fu, u, "/ekzerco/mc/provo", url.Values{"answer": {"ne"}}) // a retry: nothing
	u1 := *fu.m[u.ID]
	if u1.Rating != 1500 || u1.RD != 350 || fc.m["mc"].Rating != 1500 || fc.m["mc4"].Rating != 1500 {
		t.Fatalf("picks moved the ratings at once: user %v/%v, items %v %v", u1.Rating, u1.RD, fc.m["mc"].Rating, fc.m["mc4"].Rating)
	}
	if ps := stako.Decode(u1.Stako); stako.Count(ps) != 2 || ps[0].Guess != 0.5 || ps[1].Guess != 0.25 || ps[0].Score != 1 {
		t.Fatalf("the stack: %+v", ps)
	}
	post(t, mux, fu, u, "/ekzerco/plenigo/provo", url.Values{"answer": {"domo"}})
	u2 := *fu.m[u.ID]
	if stako.Pending(u2.Stako, time.Now()) != 0 {
		t.Error("the checkpoint left picks pending")
	}
	if fc.m["mc"].Rating >= 1500 || fc.m["mc4"].Rating >= 1500 || fc.m["mc4"].Rating >= fc.m["mc"].Rating {
		t.Errorf("picked items after the settle: mc %v, mc4 %v (want both down, the four-option one more)", fc.m["mc"].Rating, fc.m["mc4"].Rating)
	}

	// the same typed answer alone
	mux2, _, fu2, _ := newRatingHandler()
	alone := post(t, mux2, fu2, nil, "/ekzerco/plenigo/provo", url.Values{"answer": {"domo"}})
	if u2.Rating <= alone.Rating || u2.RD >= alone.RD {
		t.Errorf("with right picks %v/%v, typed alone %v/%v: the picks should add", u2.Rating, u2.RD, alone.Rating, alone.RD)
	}
	// a second checkpoint applies nothing again
	before := *fc.m["mc4"]
	post(t, mux, fu, u, "/ekzerco/karto/provo", url.Values{"answer": {"hundo"}})
	if fc.m["mc4"].Rating != before.Rating {
		t.Error("a pick applied twice")
	}

	// a wrong checkpoint: the right pick's item drops less than after a right one
	drop := func(answer string) float64 {
		mux, fc, fu, _ := newRatingHandler()
		u := post(t, mux, fu, nil, "/ekzerco/mc4/provo", url.Values{"answer": {"a"}})
		post(t, mux, fu, u, "/ekzerco/plenigo/provo", url.Values{"answer": {answer}})
		return 1500 - fc.m["mc4"].Rating
	}
	right, wrong := drop("domo"), drop("dome")
	if !(wrong > 0 && wrong < right/2) {
		t.Errorf("the item's drop: %v after a right checkpoint, %v after a wrong one (want a fraction)", right, wrong)
	}
}

// TestCheckpointChoice: a multiple choice marked as a checkpoint moves the
// ratings at once and settles the stack; the game's answer built from
// tiles (elektoj) is a pick.
func TestCheckpointChoice(t *testing.T) {
	mux, fc, fu, _ := newRatingHandler()
	u := post(t, mux, fu, nil, "/ekzerco/plenigo/provo", url.Values{"answer": {"domo"}, "elektoj": {"4"}})
	if g := stako.Decode(fu.m[u.ID].Stako); len(g) != 1 || g[0].Guess != 0.25 || fc.m["plenigo"].Rating != 1500 {
		t.Fatalf("a tiled fill-in: stack %+v, item %v", g, fc.m["plenigo"].Rating)
	}
	post(t, mux, fu, u, "/ekzerco/fintesto/provo", url.Values{"answer": {"a"}})
	u1 := *fu.m[u.ID]
	if u1.Rating <= 1500 || fc.m["fintesto"].Rating >= 1500 || fc.m["plenigo"].Rating >= 1500 || stako.Pending(u1.Stako, time.Now()) != 0 {
		t.Errorf("after the checkpoint: user %v, fintesto %v, plenigo %v, pending %d", u1.Rating, fc.m["fintesto"].Rating, fc.m["plenigo"].Rating, stako.Pending(u1.Stako, time.Now()))
	}
	if c := answerCounting(fc.m["plenigo"], "4, 5"); !c.pick || c.guess != 0.05 {
		t.Errorf("two tiled gaps: %+v", c)
	}
	if c := answerCounting(fc.m["plenigo"], ""); c.pick || !c.checkpoint {
		t.Errorf("typed: %+v", c)
	}
}
