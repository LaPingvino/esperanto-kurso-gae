package glicko

import (
	"math"
	"testing"
)

// TestGlickman uses the worked example from Mark Glickman's paper
// "Example of the Glicko-2 system" to verify the implementation.
// Player: r=1500, RD=200, σ=0.06
// Opponents: (1400,30,win), (1550,100,loss), (1700,300,loss)
// Expected after one rating period: r'≈1464.06, RD'≈151.52, σ'≈0.05999
func TestGlickman(t *testing.T) {
	results := []Result{
		{OpponentRating: 1400, OpponentRD: 30, Score: 1},
		{OpponentRating: 1550, OpponentRD: 100, Score: 0},
		{OpponentRating: 1700, OpponentRD: 300, Score: 0},
	}

	r, rd, sigma := Update(1500, 200, 0.06, results)

	tol := 1.0
	if math.Abs(r-1464.06) > tol {
		t.Errorf("rating: got %.4f, want ~1464.06 (tol %.1f)", r, tol)
	}
	if math.Abs(rd-151.52) > tol {
		t.Errorf("RD: got %.4f, want ~151.52 (tol %.1f)", rd, tol)
	}
	if math.Abs(sigma-0.05999) > 0.001 {
		t.Errorf("volatility: got %.6f, want ~0.05999", sigma)
	}
}

// TestNoGames ensures that a player who does not compete has their RD widened.
func TestNoGames(t *testing.T) {
	_, rd, sigma := Update(1500, 200, 0.06, nil)
	// phi* = sqrt(phi^2 + sigma^2)  ->  slightly larger than 200
	if rd <= 200 {
		t.Errorf("RD should increase when no games played, got %.4f", rd)
	}
	// Volatility unchanged when no games.
	if math.Abs(sigma-0.06) > 0.0001 {
		t.Errorf("volatility should stay 0.06 when no games played, got %.6f", sigma)
	}
}

// TestGuessCorrection: a result with no guess chance at full weight is
// Glickman's; with a guess chance a right answer gains less and a wrong one
// costs more; a pure guesser loses on average; a lower weight moves less;
// the item's side of a guessed pick mirrors the learner's.
func TestGuessCorrection(t *testing.T) {
	plain := []Result{{OpponentRating: 1400, OpponentRD: 30, Score: 1}, {OpponentRating: 1550, OpponentRD: 100, Score: 0}}
	r0, rd0, s0 := Update(1500, 200, 0.06, plain)
	w1 := []Result{{OpponentRating: 1400, OpponentRD: 30, Score: 1, Weight: 1}, {OpponentRating: 1550, OpponentRD: 100, Score: 0, Weight: 1}}
	if r, rd, s := Update(1500, 200, 0.06, w1); r != r0 || rd != rd0 || s != s0 {
		t.Errorf("weight 1 differs from none: %v %v %v vs %v %v %v", r, rd, s, r0, rd0, s0)
	}
	right, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 100, Score: 1}})
	rightG, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 100, Score: 1, Guess: 0.25}})
	wrong, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 100, Score: 0}})
	wrongG, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 100, Score: 0, Guess: 0.25}})
	if !(rightG > 1500 && rightG < right) {
		t.Errorf("a guessable right answer: %v, want between 1500 and %v", rightG, right)
	}
	if !(wrongG < wrong) {
		t.Errorf("a guessable wrong answer: %v, want below %v", wrongG, wrong)
	}
	// a learner far below the item, guessing among 4: right 1 in 4
	g := 0.25
	up, _, _ := Update(1000, 100, 0.06, []Result{{OpponentRating: 1800, OpponentRD: 100, Score: 1, Guess: g}})
	down, _, _ := Update(1000, 100, 0.06, []Result{{OpponentRating: 1800, OpponentRD: 100, Score: 0, Guess: g}})
	if mean := g*(up-1000) + (1-g)*(down-1000); mean > 0 {
		t.Errorf("a pure guesser gains %v on average", mean)
	}
	quarter, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 100, Score: 1, Guess: 0.25, Weight: 0.25}})
	if !(quarter > 1500 && quarter < rightG) {
		t.Errorf("a quarter weight: %v, want between 1500 and %v", quarter, rightG)
	}
	// the item's side: it "wins" when the learner is wrong
	item, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 200, Score: 0, OpponentGuess: 0.25}})
	user, _, _ := Update(1500, 200, 0.06, []Result{{OpponentRating: 1500, OpponentRD: 200, Score: 1, Guess: 0.25}})
	if math.Abs((item-1500)+(user-1500)) > 1e-9 {
		t.Errorf("item %v and learner %v should mirror", item, user)
	}
}
