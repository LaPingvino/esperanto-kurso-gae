package stako

import (
	"fmt"
	"testing"
	"time"
)

var t0 = time.Date(2026, 11, 29, 12, 0, 0, 0, time.UTC)

func TestPushRetryTake(t *testing.T) {
	b, ok := Push(nil, Pick{Slug: "a", Guess: 0.25, Score: 1}, t0)
	if !ok || Pending(b, t0) != 1 {
		t.Fatalf("first pick: ok %v, pending %d", ok, Pending(b, t0))
	}
	if _, ok := Push(b, Pick{Slug: "a", Guess: 0.25, Score: 0}, t0.Add(time.Minute)); ok {
		t.Error("a retry of the same item went in")
	}
	b, _ = Push(b, Pick{Slug: "b", Guess: 0.9, Score: 0}, t0.Add(time.Minute))
	b, ps := Take(b, t0.Add(2*time.Minute))
	if len(ps) != 2 || ps[0].Slug != "a" || ps[1].Slug != "b" || ps[1].Guess != MaxGuess {
		t.Fatalf("taken: %+v", ps)
	}
	if Pending(b, t0.Add(2*time.Minute)) != 0 {
		t.Error("taken picks still pending")
	}
	// settled, the item still keeps a retry out until MaxAge
	if _, ok := Push(b, Pick{Slug: "a", Score: 1}, t0.Add(time.Hour)); ok {
		t.Error("a retry after the settle went in")
	}
	if _, ok := Push(b, Pick{Slug: "a", Score: 1}, t0.Add(MaxAge+time.Minute)); !ok {
		t.Error("a pick a day later is a new first answer")
	}
	if _, ps := Take(b, t0.Add(3*time.Minute)); len(ps) != 0 {
		t.Errorf("taken twice: %+v", ps)
	}
}

func TestBounds(t *testing.T) {
	var b []byte
	for i := 0; i < 50; i++ {
		b, _ = Push(b, Pick{Slug: fmt.Sprint("p", i), Guess: 0.25, Score: 1}, t0.Add(time.Duration(i)*time.Second))
	}
	now := t0.Add(time.Minute)
	if n := Pending(b, now); n != MaxPending {
		t.Errorf("pending %d, want the cap %d", n, MaxPending)
	}
	_, ps := Take(b, now)
	if ps[0].Slug != "p30" || ps[len(ps)-1].Slug != "p49" {
		t.Errorf("the oldest should go: %s … %s", ps[0].Slug, ps[len(ps)-1].Slug)
	}
	// settled ones fill up to MaxEntries, never beyond
	b, _ = Take(b, now)
	for i := 0; i < 30; i++ {
		b, _ = Push(b, Pick{Slug: fmt.Sprint("q", i)}, now.Add(time.Duration(i)*time.Second))
	}
	if ps := Decode(b); len(ps) > MaxEntries || Count(ps) != MaxPending {
		t.Errorf("%d entries (%d pending), want at most %d (%d)", len(ps), Count(ps), MaxEntries, MaxPending)
	}
	// a day later all is gone, unapplied
	if n := Pending(b, now.Add(MaxAge+time.Hour)); n != 0 {
		t.Errorf("%d old picks still pending", n)
	}
}

func TestDecodeTolerant(t *testing.T) {
	for _, b := range [][]byte{nil, []byte("x"), []byte(`{"s":1}`), []byte(`[{"s":""}]`)} {
		if ps := Decode(b); len(ps) != 0 {
			t.Errorf("%q: %+v", b, ps)
		}
	}
	// unknown fields of a newer version are no error
	if ps := Decode([]byte(`[{"s":"a","g":0.5,"r":1,"t":1,"x":7}]`)); len(ps) != 1 {
		t.Errorf("newer record: %+v", ps)
	}
}

func TestWeightAndGuess(t *testing.T) {
	if Weight(Pick{Score: 1}, true) != WeightRight || Weight(Pick{Score: 0}, true) != WeightRight {
		t.Error("a right checkpoint: full weight")
	}
	if Weight(Pick{Score: 1}, false) != WeightLuckyGain || Weight(Pick{Score: 0}, false) != WeightMiss {
		t.Error("a wrong checkpoint: the gains shrink, the misses stay")
	}
	if GuessOf(4) != 0.25 || GuessOf(1) != MaxGuess || GuessOf(0) != 0 {
		t.Error("GuessOf")
	}
}

func TestMerge(t *testing.T) {
	a, _ := Push(nil, Pick{Slug: "x", Score: 1}, t0)
	a, _ = Take(a, t0)
	b, _ := Push(nil, Pick{Slug: "x", Score: 0}, t0.Add(time.Minute))
	b, _ = Push(b, Pick{Slug: "y", Score: 0}, t0.Add(time.Minute))
	ps := Decode(Merge(a, b, t0.Add(2*time.Minute)))
	if len(ps) != 2 || ps[0].Slug != "x" || !ps[0].Done || ps[0].Score != 1 || ps[1].Done {
		t.Errorf("merged: %+v", ps)
	}
}
