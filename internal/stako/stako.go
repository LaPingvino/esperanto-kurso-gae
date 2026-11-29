// Package stako is the stack of picks (la stako): answers given by choosing
// among options (a multiple choice, a picture, a phrase, a word heard, the
// game's tiles), and self-judgements (a card's or a reading's "bone": they
// can be faked), wait here instead of moving the Glicko-2 ratings at once,
// and apply together at the next checkpoint (a typed answer, or a
// multiple choice marked as a checkpoint), guess-corrected and weighed by how
// the checkpoint went:
//
//   - every pick carries its guess chance g (1/n among n options, the
//     product over the gaps for the game's tiles); on settling it counts
//     with the expected score g + (1-g)·E (glicko.Result.Guess), so a right
//     pick among two options says less than a right one among six, and
//     pure guessing loses rating on average;
//   - checkpoint right: every pick at full weight (WeightRight);
//   - checkpoint wrong: a right pick at WeightLuckyGain (it was probably
//     luck: guessing through the tiles gains next to nothing), a wrong one
//     still at full weight (a wrong pick is real evidence either way).
//
// Only an item's first answer counts: a pick on an item already in the
// stack, pending or settled within MaxAge, adds nothing (the site and the
// game bring a wrong item back until it is right, and a retry after seeing
// the answer measures nothing). Settled picks stay as such markers until
// they age out.
//
// The stack lives on the learner's account (User.Stako, the Datastore
// property pick_stack), the same for a signed-in learner and an anonymous
// one (every visitor has an account, AuthMiddleware). It is bounded: picks
// older than MaxAge are dropped (a pending one unapplied: no checkpoint
// came to vouch for it), at most MaxPending wait (the oldest go first), and
// MaxEntries in all. Encoded as JSON; Decode never fails (bad bytes: an
// empty stack), so a version that knows no stack, or a broken one, costs
// nothing but the picks.
package stako

import (
	"encoding/json"
	"sort"
	"time"
)

const (
	// MaxAge is how long a pick waits for a checkpoint, and how long a
	// settled one keeps a retry of its item out.
	MaxAge = 24 * time.Hour
	// MaxPending is how many picks wait at most: a settle then updates at
	// most this many items (a read and a write each) on one request.
	MaxPending = 20
	// MaxEntries is the stack's size in all, pending and settled.
	MaxEntries = 40
	// MaxGuess caps a pick's guess chance (a choice of one is no question).
	MaxGuess = 0.5

	// WeightRight is a pick's weight when the checkpoint was right.
	WeightRight = 1.0
	// WeightLuckyGain is a right pick's weight when the checkpoint was
	// wrong: shrunk to a quarter, so right guesses before a failed
	// checkpoint gain next to nothing.
	WeightLuckyGain = 0.25
	// WeightMiss is a wrong pick's weight when the checkpoint was wrong.
	WeightMiss = 1.0
)

// Pick is one choice answer.
type Pick struct {
	Slug  string  `json:"s"`
	Guess float64 `json:"g"`           // the chance of picking right by luck
	Score float64 `json:"r"`           // 1 right, 0 wrong
	At    int64   `json:"t"`           // when, Unix seconds
	Done  bool    `json:"d,omitempty"` // settled: kept as a marker against retries
}

// GuessOf is the guess chance among n options, capped at MaxGuess; 0 for
// n < 1.
func GuessOf(n int) float64 {
	if n < 1 {
		return 0
	}
	g := 1 / float64(n)
	if g > MaxGuess {
		g = MaxGuess
	}
	return g
}

// Weight is a settled pick's weight, by whether the checkpoint was right.
func Weight(p Pick, checkpointRight bool) float64 {
	switch {
	case checkpointRight:
		return WeightRight
	case p.Score >= 1:
		return WeightLuckyGain
	}
	return WeightMiss
}

// Decode reads a stack; bad bytes are an empty one.
func Decode(b []byte) []Pick {
	if len(b) == 0 {
		return nil
	}
	var ps []Pick
	if json.Unmarshal(b, &ps) != nil {
		return nil
	}
	out := ps[:0]
	for _, p := range ps {
		if p.Slug != "" {
			out = append(out, p)
		}
	}
	return out
}

// Encode writes a stack; nil for an empty one.
func Encode(ps []Pick) []byte {
	if len(ps) == 0 {
		return nil
	}
	b, _ := json.Marshal(ps)
	return b
}

// trim applies the bounds at now: the old out, then the oldest pending
// beyond MaxPending, then the oldest settled (and if need be pending) beyond
// MaxEntries. The order stays the picks' order in time.
func trim(ps []Pick, now time.Time) []Pick {
	cut := now.Add(-MaxAge).Unix()
	var out []Pick
	for _, p := range ps {
		if p.At >= cut {
			out = append(out, p)
		}
	}
	sort.SliceStable(out, func(i, j int) bool { return out[i].At < out[j].At })
	drop := func(n int, pending bool) {
		for i := 0; i < len(out) && n > 0; {
			if out[i].Done != pending {
				out = append(out[:i], out[i+1:]...)
				n--
				continue
			}
			i++
		}
	}
	if n := Count(out); n > MaxPending {
		drop(n-MaxPending, true)
	}
	if len(out) > MaxEntries {
		drop(len(out)-MaxEntries, false)
	}
	if len(out) > MaxEntries {
		drop(len(out)-MaxEntries, true)
	}
	return out
}

// Count is the number of pending picks.
func Count(ps []Pick) int {
	n := 0
	for _, p := range ps {
		if !p.Done {
			n++
		}
	}
	return n
}

// Pending is the number of picks waiting in the encoded stack at now.
func Pending(b []byte, now time.Time) int { return Count(trim(Decode(b), now)) }

// Push adds a pick (At set to now) and reports whether it went in: not
// when its item is in the stack already (a retry).
func Push(b []byte, p Pick, now time.Time) ([]byte, bool) {
	ps := trim(Decode(b), now)
	for _, q := range ps {
		if q.Slug == p.Slug {
			return Encode(ps), false
		}
	}
	if p.Guess < 0 {
		p.Guess = 0
	}
	if p.Guess > MaxGuess {
		p.Guess = MaxGuess
	}
	p.At, p.Done = now.Unix(), false
	return Encode(trim(append(ps, p), now)), true
}

// Take settles the stack at now: it returns the pending picks, oldest
// first, and the stack with them marked settled.
func Take(b []byte, now time.Time) ([]byte, []Pick) {
	ps := trim(Decode(b), now)
	var pending []Pick
	for i := range ps {
		if !ps[i].Done {
			pending = append(pending, ps[i])
			ps[i].Done = true
		}
	}
	return Encode(ps), pending
}

// Merge joins two accounts' stacks (signing in, UserStore.MergeUsers): per
// item the earlier pick, settled if either is, then bounded at now.
func Merge(a, b []byte, now time.Time) []byte {
	by := map[string]int{}
	var ps []Pick
	for _, p := range append(Decode(a), Decode(b)...) {
		i, ok := by[p.Slug]
		if !ok {
			by[p.Slug] = len(ps)
			ps = append(ps, p)
			continue
		}
		done := ps[i].Done || p.Done
		if p.At < ps[i].At {
			ps[i] = p
		}
		ps[i].Done = done
	}
	return Encode(trim(ps, now))
}
