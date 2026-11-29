package handler

import (
	"context"
	"crypto/rand"
	"encoding/base64"
	"log/slog"
	"net/http"
	"strconv"
	"strings"
	"time"

	localauth "github.com/LaPingvino/esperanto-kurso-gae/internal/auth"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/eo"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/glicko"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/recommend"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/ripetoj"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/stako"
)

// isStreakMilestone reports whether a streak length deserves a celebration:
// early wins (3, 7, 14 days), then round marks up to every 100 days.
func isStreakMilestone(days int) bool {
	switch days {
	case 3, 7, 14, 30, 50, 365:
		return true
	}
	return days > 0 && days%100 == 0
}

// exerciseContent, exerciseUsers, exerciseAttempts and exerciseVotes are the
// parts of the stores an ExerciseHandler uses, so tests can fake them.
type exerciseContent interface {
	recommend.Source
	GetBySlug(ctx context.Context, slug string) (*model.ContentItem, error)
	ApprovedShared(ctx context.Context) ([]*model.ContentItem, error)
	ListBySeries(ctx context.Context, seriesSlug string) ([]*model.ContentItem, error)
	UpdateRating(ctx context.Context, slug string, rating, rd, volatility float64) error
}

type exerciseUsers interface {
	Create(ctx context.Context, u *model.User) error
	UpdateRating(ctx context.Context, userID string, rating, rd, volatility float64) error
	UpdateStreakAndSeen(ctx context.Context, userID, slug string, grade int) (int, error)
	SwitchToEsperanto(ctx context.Context, userID string) (bool, error)
	PushPick(ctx context.Context, userID string, p stako.Pick) (bool, error)
	TakePicks(ctx context.Context, userID string) ([]stako.Pick, error)
}

type exerciseAttempts interface {
	Create(ctx context.Context, a *model.Attempt) error
}

type exerciseVotes interface {
	GetByUserAndContent(ctx context.Context, userID, contentID string) (*model.Vote, error)
}

// ExerciseHandler handles exercise submission and result rendering.
type ExerciseHandler struct {
	tmpl     Renderer
	content  exerciseContent
	users    exerciseUsers
	attempts exerciseAttempts
	votes    exerciseVotes
}

// NewExerciseHandler creates an ExerciseHandler.
func NewExerciseHandler(
	tmpl Renderer,
	content exerciseContent,
	users exerciseUsers,
	attempts exerciseAttempts,
	votes exerciseVotes,
) *ExerciseHandler {
	return &ExerciseHandler{
		tmpl:     tmpl,
		content:  content,
		users:    users,
		attempts: attempts,
		votes:    votes,
	}
}

// SubmitAttempt handles POST /ekzerco/{slug}/provo.
func (h *ExerciseHandler) SubmitAttempt(w http.ResponseWriter, r *http.Request) {
	slug := r.PathValue("slug")
	if slug == "" {
		http.NotFound(w, r)
		return
	}

	if err := r.ParseForm(); err != nil {
		http.Error(w, "Malĝustaj formularaj datumoj", http.StatusBadRequest)
		return
	}

	item, err := h.content.GetBySlug(r.Context(), slug)
	if err != nil || item == nil {
		http.NotFound(w, r)
		return
	}

	// Ensure we have an authenticated user; create an anonymous one if not.
	u := UserFromContext(r.Context())
	newToken := ""
	if u == nil {
		u, newToken, err = h.createAnonymousUser(r.Context())
		if err != nil {
			http.Error(w, "Ne eblis krei uzanton", http.StatusInternalServerError)
			return
		}
	}

	// Collect all submitted gap answers (multi-gap fillin posts multiple "answer" values).
	rawAnswers := r.Form["answer"]
	answers := make([]string, len(rawAnswers))
	for i, a := range rawAnswers {
		answers[i] = strings.TrimSpace(a)
	}
	answer := strings.Join(answers, " / ") // display string
	correct := checkAnswer(item, answers)

	score, grade := 0.0, ripetoj.Again
	if correct {
		score, grade = 1.0, ripetoj.Good
	}
	h.verdict(w, r, item, u, newToken, score, correct, answer, "", grade, answerCounting(item, r.FormValue("elektoj")))
}

// counting is how an answer counts for the Glicko-2 ratings
// (internal/stako): a typed answer is a checkpoint, it moves both ratings
// at once and settles the stack of picks before it; a pick (an answer
// chosen among options, guess its chance by luck) waits on the stack; a
// checkpoint choice (model.IsCheckpoint) is both, its own answer moving
// the ratings at once, guess-corrected; a self-judgement (selfJudged) is a
// pick too: it can be faked, so it waits for a checkpoint like the others.
type counting struct {
	pick       bool
	guess      float64 // a pick's chance by luck
	checkpoint bool
}

var typedAnswer = counting{checkpoint: true}

// selfJudged is how a self-judgement counts (a reading's or a card's "bone",
// "facile", "malfacile", "ne sciis", and "Mi ne scias" on a typed item):
// Joop's guideline, it relies on no knowledge the site can check, so it is
// semi-trusted, a pick on the stack settled at the next checkpoint (one
// "bone" on a B2 reading moved the rating +190 at once). A known-it
// ("bone", "facile") counts as a guess among two (stako.MaxGuess): saying
// so costs nothing, so it says less than a right answer; "malfacile" and
// "ne sciis" are honest admissions, no luck in them.
func selfJudged(score float64) counting {
	c := counting{pick: true}
	if score >= 1 {
		c.guess = stako.MaxGuess
	}
	return c
}

// pickOf is how a pick on an item counts: guessed among its options, a
// checkpoint when the item is one.
func pickOf(item *model.ContentItem, options int) counting {
	return counting{pick: true, guess: stako.GuessOf(options), checkpoint: item.IsCheckpoint()}
}

// answerCounting is how an answer on the item counts: a choice item's is
// a pick, any other's typed. elektoj is the game's word for an answer built
// from tiles (form field "elektoj": the tiles offered per tiled gap,
// comma-joined): a pick too, its chance the product over those gaps.
func answerCounting(item *model.ContentItem, elektoj string) counting {
	if item.IsChoice() {
		return pickOf(item, len(item.Options()))
	}
	if elektoj == "" {
		return typedAnswer
	}
	g := 1.0
	for _, f := range strings.Split(elektoj, ",") {
		n, err := strconv.Atoi(strings.TrimSpace(f))
		if err != nil || n < 1 || n > 100 {
			continue
		}
		g *= 1 / float64(n)
	}
	return counting{pick: true, guess: min(g, stako.MaxGuess)}
}

// rate records an answer (or a self-judgement) on an item: the attempt,
// the ratings as c says (counting), the streak and, for a repetition card,
// its grade (1–4) in the trace (internal/ripetoj). It returns the
// learner's new rating, the streak and whether it reached a milestone just
// now.
func (h *ExerciseHandler) rate(ctx context.Context, u *model.User, item *model.ContentItem, score float64, correct bool, recorded string, grade int, c counting) (float64, float64, int, bool) {
	slug := item.Slug
	// A store failure is logged, never shown: the learner's answer still gets
	// its verdict. Only the slug and the user ID go into the log.
	if err := h.attempts.Create(ctx, &model.Attempt{
		UserID:        u.ID,
		ContentItemID: slug,
		Correct:       correct,
		Answer:        recorded,
		Timestamp:     time.Now(),
	}); err != nil {
		slog.Error("exercise: recording attempt", "slug", slug, "user", u.ID, "err", err)
	}

	newUserR, newUserRD := u.Rating, u.RD
	if c.pick && !c.checkpoint {
		if _, err := h.users.PushPick(ctx, u.ID, stako.Pick{Slug: slug, Guess: c.guess, Score: score}); err != nil {
			slog.Error("exercise: stacking a pick", "slug", slug, "user", u.ID, "err", err)
		}
	} else {
		newUserR, newUserRD = h.settle(ctx, u, item, score, correct, c)
	}
	// Milestones celebrate only the attempt that extends the streak, so check
	// the pre-update practice day before it is overwritten below.
	now := time.Now().UTC()
	firstToday := u.LastPracticeAt.UTC().Truncate(24 * time.Hour).Before(now.Truncate(24 * time.Hour))
	srsSlug := ""
	if IsCard(item) {
		srsSlug = slug
	}
	streak, _ := h.users.UpdateStreakAndSeen(ctx, u.ID, srsSlug, grade)
	u.StreakDays = streak
	u.LastSeenAt = now
	u.LastPracticeAt = now

	return newUserR, newUserRD, streak, firstToday && isStreakMilestone(streak)
}

// verdict records an answer or a self-judgement, counts it for the Glicko-2
// ratings as c says (rate), updates the streak, and renders the verdict
// into the stage's dock.
func (h *ExerciseHandler) verdict(w http.ResponseWriter, r *http.Request, item *model.ContentItem, u *model.User, newToken string, score float64, correct bool, answer, judgment string, grade int, c counting) {
	ctx := r.Context()
	slug := item.Slug
	recorded := answer
	if judgment != "" {
		recorded, answer = judgment, "" // a self-judgement is no answer to show
	}
	newUserR, newUserRD, streak, milestone := h.rate(ctx, u, item, score, correct, recorded, grade, c)
	after := &model.User{Rating: newUserR, RD: newUserRD}
	// The interface switches itself to Esperanto once the learner is
	// established (by the shown level), once: the verdict says so, in the
	// language it leaves, with a way back (switchedFrom), and a learner who
	// takes it is not switched again.
	switchedFrom := ""
	if after.Established() && !u.SwitchedToEO && u.UILang != "eo" && u.UILang != "" {
		if ok, err := h.users.SwitchToEsperanto(ctx, u.ID); err != nil {
			slog.Error("exercise: switching the interface to Esperanto", "user", u.ID, "err", err)
		} else if ok {
			switchedFrom = u.UILang
			http.SetCookie(w, &http.Cookie{Name: "ui_lang", Value: "eo", Path: "/", HttpOnly: true,
				SameSite: http.SameSiteLaxMode, Expires: time.Now().Add(365 * 24 * time.Hour)})
		}
	}

	nextSlug, harderSlug, easierSlug := nextSlugs(ctx, newUserR, newUserRD, slug, h.content)
	nextInSeries := nextSeriesItem(ctx, item, h.content)
	levelUp, handoff := levelNews(u, after)

	// Daŭrigi: on through the series, else the recommendation, else home. The
	// step that reaches B1 leads to the crossroads with angla.org, once: not
	// again after a dip below B1 and back (the page's cookie says it was seen).
	_, seen := r.Cookie(handoffSeenCookie)
	cont := "/"
	switch {
	case handoff && seen != nil:
		cont = "/vojkrucigxo"
	case r.FormValue("ripeto") == "1":
		cont = "/ripetoj?plu=1" // a repetition session: on to its next card (eo-ripetoj.js)
	case nextInSeries != nil:
		cont = "/ekzerco/" + nextInSeries.Slug
	case nextSlug != "":
		cont = "/ekzerco/" + nextSlug
	}

	correctAnswer := item.Answer()
	switch {
	case item.Type == "fillin":
		correctAnswer = strings.Join(item.GapAnswers(), " / ")
	case item.Type == "vocab":
		correctAnswer = item.Word()
	case item.IsChoice():
		if opts, i := item.Options(), item.CorrectIndex(); i >= 0 && i < len(opts) {
			correctAnswer = opts[i]
		}
	}
	// The gloss: the word in the learner's language, for words and pictures.
	gloss := ""
	if item.Type == "vocab" || ItemKind(item) == "bildo" || item.Type == "image" || item.Type == "listening" {
		gloss = DefinitionFor(item, u.Lang)
	}

	currentVote, _ := h.votes.GetByUserAndContent(ctx, u.ID, slug)
	data := map[string]interface{}{
		"User":            u,
		"Item":            item,
		"Correct":         correct,
		"Judgment":        judgment,
		"CorrectAnswer":   correctAnswer,
		"YourAnswer":      answer,
		"Gloss":           gloss,
		"Why":             item.Hint(),
		"ContinueHref":    cont,
		"NextSlug":        nextSlug,
		"HarderSlug":      harderSlug,
		"EasierSlug":      easierSlug,
		"NextInSeries":    nextInSeries,
		"CEFRLevel":       after.CEFRLevel(),
		"LevelUp":         levelUp,
		"StreakDays":      streak,
		"StreakMilestone": milestone,
		"UILang":          u.UILangOrDefault(),
		"SwitchedFrom":    switchedFrom,
		"CurrentVote":     currentVote,
		"VoteScore":       item.VoteScore,
	}
	if IsCard(item) {
		data["SRSSlug"], data["Grade"] = slug, grade
	}
	if newToken != "" {
		w.Header().Set("X-New-Token", newToken)
	}
	if err := h.tmpl.ExecuteTemplate(w, "rezulto.html", data); err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
	}
}

// levelNews is what a verdict says about the learner's level, before and
// after the answer. up: the level the site shows (User.CEFRLevel, the
// cautious rating − 2·RD) rose, once the learner is placed; never the raw
// rating, which would announce a level the header doesn't show (a playtest
// got "new level: C1" while shown B1). handoff: this step reached B1
// (User.ReachedB1), which leads to the crossroads with angla.org; it
// needn't coincide with a step of the shown level.
func levelNews(before, after *model.User) (up, handoff bool) {
	at := func(l string) int {
		for i, x := range Levels {
			if x == l {
				return i
			}
		}
		return -1
	}
	up = after.Placed() && at(after.CEFRLevel()) > at(before.CEFRLevel())
	handoff = after.ReachedB1() && !before.ReachedB1()
	return up, handoff
}

// settle applies a checkpoint (c), which moves the ratings at once, and
// with it the stack of picks before it
// (internal/stako): the learner in one Glicko-2 rating period with the
// answer and every pick, each guess-corrected and weighed by whether this
// checkpoint was right (stako.Weight); each pick's item against the
// learner as they were. It returns the learner's new rating and RD.
func (h *ExerciseHandler) settle(ctx context.Context, u *model.User, item *model.ContentItem, score float64, correct bool, c counting) (float64, float64) {
	userResults := []glicko.Result{{OpponentRating: item.Rating, OpponentRD: item.RD, Score: score, Guess: c.guess}}
	itemNew := func(it *model.ContentItem, score, guess, weight float64) {
		r, rd, vol := glicko.Update(it.Rating, it.RD, it.Volatility,
			[]glicko.Result{{OpponentRating: u.Rating, OpponentRD: u.RD, Score: 1 - score, OpponentGuess: guess, Weight: weight}})
		if err := h.content.UpdateRating(ctx, it.Slug, r, rd, vol); err != nil {
			slog.Error("exercise: updating item rating", "slug", it.Slug, "user", u.ID, "err", err)
		}
	}
	if c.checkpoint && stako.Pending(u.Stako, time.Now()) > 0 {
		picks, err := h.users.TakePicks(ctx, u.ID)
		if err != nil {
			slog.Error("exercise: settling the stack", "slug", item.Slug, "user", u.ID, "err", err)
		}
		for _, p := range picks {
			if p.Slug == item.Slug {
				continue // the checkpoint's own answer says it
			}
			it, err := h.content.GetBySlug(ctx, p.Slug)
			if err != nil || it == nil {
				continue // gone since
			}
			w := stako.Weight(p, correct)
			userResults = append(userResults, glicko.Result{OpponentRating: it.Rating, OpponentRD: it.RD, Score: p.Score, Guess: p.Guess, Weight: w})
			itemNew(it, p.Score, p.Guess, w)
		}
	}
	newR, newRD, newVol := glicko.Update(u.Rating, u.RD, u.Volatility, userResults)
	if err := h.users.UpdateRating(ctx, u.ID, newR, newRD, newVol); err != nil {
		slog.Error("exercise: updating user rating", "slug", item.Slug, "user", u.ID, "err", err)
	}
	itemNew(item, score, c.guess, 1)
	return newR, newRD
}

// createAnonymousUser creates a new user and returns (user, token, error).
func (h *ExerciseHandler) createAnonymousUser(ctx context.Context) (*model.User, string, error) {
	b := make([]byte, 16)
	if _, err := rand.Read(b); err != nil {
		return nil, "", err
	}
	id := base64.URLEncoding.EncodeToString(b)

	token, err := localauth.GenerateToken()
	if err != nil {
		return nil, "", err
	}
	u := model.NewUser(id, token)
	if err := h.users.Create(ctx, u); err != nil {
		return nil, "", err
	}
	return u, token, nil
}

// checkAnswer validates submitted gap answers against the content item.
// A typed answer is right in any case and in the x- or h-system
// (eo.TypedEqual: sxipo, shipo and ŝipo are one word); a choice must be
// the right option.
// answers[i] corresponds to the i-th "___" in the question.
// For single-answer types (multiplechoice, vocab, etc.) only answers[0] is used.
func checkAnswer(item *model.ContentItem, answers []string) bool {
	first := ""
	if len(answers) > 0 {
		first = strings.TrimSpace(answers[0])
	}

	if item.IsChoice() { // a multiple choice; a phrasebook or image item with options
		opts := item.Options()
		if len(opts) == 0 {
			return false
		}
		correct := item.CorrectIndex()
		if correct >= 0 && correct < len(opts) {
			return strings.EqualFold(first, strings.TrimSpace(opts[correct]))
		}
		return false
	}

	switch item.Type {
	case "fillin":
		gapAnswers := item.GapAnswers()
		if len(gapAnswers) == 0 || len(answers) == 0 {
			return false
		}
		for i, submitted := range answers {
			// Cycle single-answer exercises (same suffix for every gap).
			expected := gapAnswers[i%len(gapAnswers)]
			if !eo.TypedEqual(submitted, expected) {
				return false
			}
		}
		return true

	case "vocab":
		if eo.TypedEqual(first, item.Word()) {
			return true
		}

	default:
		// listening, image, phrasebook — compare against primary answer.
		if eo.TypedEqual(first, item.Answer()) {
			return true
		}
	}

	// Check community-accepted alternative answers (single-answer types).
	for _, alt := range item.Alternatives() {
		if eo.TypedEqual(first, alt) {
			return true
		}
	}
	return false
}

// nextSlugs returns the recommended, harder, and easier next exercise slugs.
// Harder and easier are relative to the level the learner is shown
// (model.User.ShownRating), not the raw rating: a newcomer shown A0 at a
// raw 1500 was offered "harder" B2 items and "easier" ones above A0.
func nextSlugs(ctx context.Context, userR, userRD float64, currentSlug string, cs recommend.Source) (next, harder, easier string) {
	shown := (&model.User{Rating: userR, RD: userRD}).ShownRating()
	if items, _ := recommend.GetForUser(ctx, userR, userRD, cs, 6); len(items) > 0 {
		for _, it := range items {
			if it.Slug != currentSlug {
				next = it.Slug
				break
			}
		}
	}
	if items, _ := recommend.GetHarder(ctx, shown, cs, 3, currentSlug); len(items) > 0 {
		harder = items[0].Slug
	}
	if items, _ := recommend.GetEasier(ctx, shown, cs, 3, currentSlug); len(items) > 0 {
		easier = items[0].Slug
	}
	return
}

// JudgeExercise handles POST /ekzerco/{slug}/juĝo.
// Used for passive exercises (reading, phrasebook) and the "Mi ne scias" shortcut.
// Accepts form field "judgment": ne-sciis (0.0), malfacile (0.5), bone (1.0), facile (1.0).
func (h *ExerciseHandler) JudgeExercise(w http.ResponseWriter, r *http.Request) {
	slug := r.PathValue("slug")
	if slug == "" {
		http.NotFound(w, r)
		return
	}
	if err := r.ParseForm(); err != nil {
		http.Error(w, "Malĝustaj datumoj", http.StatusBadRequest)
		return
	}

	item, err := h.content.GetBySlug(r.Context(), slug)
	if err != nil || item == nil {
		http.NotFound(w, r)
		return
	}

	u := UserFromContext(r.Context())
	newToken := ""
	if u == nil {
		u, newToken, err = h.createAnonymousUser(r.Context())
		if err != nil {
			http.Error(w, "Ne eblis krei uzanton", http.StatusInternalServerError)
			return
		}
	}

	var score float64
	var correct bool
	judgment := r.FormValue("judgment")
	grade := JudgmentGrade(judgment)
	switch judgment {
	case "facile":
		score, correct = 1.0, true
	case "bone":
		score, correct = 1.0, true
	case "malfacile":
		score, correct = 0.5, false
	default: // "ne-sciis"
		judgment = "ne-sciis"
		score, correct = 0.0, false
	}

	// Every self-judgement waits on the stack (selfJudged); "Mi ne scias"
	// on a choice item is a wrong pick among its options, a checkpoint
	// when the item is one.
	c := selfJudged(score)
	if item.IsChoice() {
		c = pickOf(item, len(item.Options()))
	}
	h.verdict(w, r, item, u, newToken, score, correct, "", judgment, grade, c)
}

// nextSeriesItem returns the next item in the series after the given item, or nil.
func nextSeriesItem(ctx context.Context, item *model.ContentItem, cs interface {
	ListBySeries(ctx context.Context, seriesSlug string) ([]*model.ContentItem, error)
}) *model.ContentItem {
	if item.SeriesSlug == "" {
		return nil
	}
	seriesItems, err := cs.ListBySeries(ctx, item.SeriesSlug)
	if err != nil {
		return nil
	}
	for i, si := range seriesItems {
		if si.Slug == item.Slug && i < len(seriesItems)-1 {
			return seriesItems[i+1]
		}
	}
	return nil
}
