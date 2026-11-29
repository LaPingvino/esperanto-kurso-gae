/*
ripetoj.js — spaced repetition (Ripetoj) without the page: which new card
comes next, what is due, a session's fixed set, merging two saved states, and rebuilding a state
from the server's trace. Pure functions only (tested by
tools/test-ripetoj.mjs); the scheduling itself is FSRS (fsrs.js), storage
and the page side are in eo-ripetoj.js.

Copied from angla.org (angla-kurso, wiki/plugins/angla-kurso/ripetoj.js)
unchanged but for the wrapper (window.EoRipetoj in the browser), without its
vocabulary-list parsing (this site's words are items, one card each), and
with the rebuild from the trace added at the end, and the session's fixed
total, its "+1" repeats and its end words (barText, endText) new here.
Graduation (grade) is the same on both sites.

Cards are the site's items, by slug: /ripetoj-api/kartoj gives them as
chains, one per series in authored order, each card [slug, rating].

New cards: at most a daily number; in each series the authored order is a
weak chain (a card is open once one of the two before it has been seen); of
the open cards the three nearest the learner's rating make the window, and
one of them is taken by a seed, so the order is shuffled a little.

Sessions: a fixed set chosen at Komenci (plan), at most CAP cards; it ends
when the set is done (answer, progress). A wrong card comes back once as
an extra showing, outside the fixed total ("+1", barText); the end screen
praises only a set mostly right (endText). A new card answered right
graduates at once (grade).
*/
(function (exports) {
  "use strict";

  var WINDOW = 3, MIX = 3, CAP = 20, GAP = 3, ROLLOVER_H = 4;

  // A card in a chain is open when it is the first, or one of the two before it was seen.
  function open(chain, i, seen) {
    return i === 0 || seen(chain[i - 1].id) || (i >= 2 && seen(chain[i - 2].id));
  }
  function hash(s) {
    var h = 2166136261;
    s = String(s);
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return h;
  }
  // The open, unseen cards nearest the rating (at most WINDOW), nearest
  // first, at or below it: the rating is the learner's cautious level
  // (model.User.SRSRating), and a new card never reaches above it while one
  // at or below is open; only then the lowest above.
  function window_(chains, seen, rating, skip) {
    var c = [], order = 0, below = false;
    chains.forEach(function (chain) {
      chain.forEach(function (card, i) {
        var o = order++;
        if (seen(card.id) || (skip && skip(card)) || !open(chain, i, seen)) return;
        var known = card.r !== null && card.r !== undefined;
        var up = known && card.r > rating;
        if (!up) below = true;
        c.push({ card: card, o: o, up: up, d: known ? Math.abs(card.r - rating) : Infinity });
      });
    });
    if (below) c = c.filter(function (x) { return !x.up; });
    c.sort(function (a, b) { return a.d - b.d || a.o - b.o; });
    return c.slice(0, WINDOW).map(function (x) { return x.card; });
  }
  function pickNew(chains, seen, rating, seed, skip) {
    var w = window_(chains, seen, rating, skip);
    return w.length ? w[hash(seed) % w.length] : null;
  }

  // Days roll over at 04:00 local time, as in Anki.
  function dayStart(now) {
    var d = new Date(now - ROLLOVER_H * 3600000);
    d.setHours(ROLLOVER_H, 0, 0, 0);
    return d.getTime();
  }
  function dayEnd(now) {
    var d = new Date(dayStart(now));
    d.setDate(d.getDate() + 1);
    d.setHours(ROLLOVER_H, 0, 0, 0);
    return d.getTime();
  }
  function dayKey(now) {
    var d = new Date(dayStart(now));
    return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
  }

  // A stored state, checked: { c: {id: card}, k: {day, n} } (n new cards begun that day).
  function clean(s) {
    var out = { c: {}, k: { day: "", n: 0, extra: 0 } };
    if (!s || typeof s !== "object") return out;
    var c = s.c && typeof s.c === "object" ? s.c : {};
    Object.keys(c).forEach(function (id) {
      var x = c[id];
      if (x && isFinite(x.due) && isFinite(x.s) && x.s > 0 && isFinite(x.d) && (x.t === 1 || x.t === 2 || x.t === 3)) out.c[id] = x;
    });
    if (s.k && typeof s.k.day === "string") out.k = { day: s.k.day, n: Math.max(0, parseInt(s.k.n, 10) || 0), extra: Math.max(0, parseInt(s.k.extra, 10) || 0) };
    return out;
  }
  // How many new cards may still begin today.
  function newLeft(state, now, limit) {
    var k = state.k.day === dayKey(now) ? state.k : { n: 0, extra: 0 };
    return Math.max(0, limit + k.extra - k.n);
  }
  function countNew(state, now) {
    var today = dayKey(now);
    if (state.k.day !== today) state.k = { day: today, n: 0, extra: 0 };
    state.k.n += 1;
  }
  function moreNew(state, now, n) {
    var today = dayKey(now);
    if (state.k.day !== today) state.k = { day: today, n: 0, extra: 0 };
    state.k.extra += n;
  }

  // What is due now among the known cards (ids in `ids`): learning cards
  // (state 1 or 3) whose step has passed, and review cards due before the
  // day ends. A learning card still waiting on its step is not due yet.
  function due(state, ids, now) {
    var end = dayEnd(now), learn = [], rev = [];
    Object.keys(state.c).forEach(function (id) {
      if (ids && !ids[id]) return;
      var c = state.c[id];
      if (c.t === 2) { if (c.due < end) rev.push(id); } else if (c.due <= now) learn.push(id);
    });
    var by = function (a, b) { return state.c[a].due - state.c[b].due || (a < b ? -1 : 1); };
    learn.sort(by);
    rev.sort(by);
    return { learn: learn, rev: rev };
  }

  // One answer through FSRS (F, fsrs.js; o its options). A new card
  // answered right (Good or Easy) graduates straight to review: the course
  // has already taught it, so it skips the learning steps' repeat 10 min on.
  // Every other answer is plain FSRS.
  function grade(F, old, g, now, o) {
    var opts = {};
    for (var k in o || {}) opts[k] = o[k];
    if (!old && g >= F.GOOD) opts.learning = [];
    return F.review(old, g, now, opts);
  }

  // ---- the session: a fixed set, chosen at Komenci
  //
  // { set: [{id, n, r}], i, re, total, ok }: the cards in order (n: a new
  // one; r: a wrong card shown again), how many are done, the ids already
  // brought back, the set's size fixed at Komenci, and how many of its
  // cards were right the first time. A card answered wrong comes back once,
  // GAP cards later, as an extra showing: the total stays what Komenci said
  // (the bar shows it as "+1", a playtest saw 13 / 13 grow to 13 / 19). The
  // session ends when the set and its repeats are done. Nothing joins it
  // on the way: no look-ahead, no tail.

  // The set for a session begun now: what is due (learning first, then
  // reviews, by due time), then up to newLeft new cards, at most cap in all;
  // every MIX-th card is a new one while both last.
  function plan(state, chains, ids, now, newLeft, rating, cap) {
    cap = cap || CAP;
    var d = due(state, ids, now);
    var old = d.learn.concat(d.rev).slice(0, cap);
    var picked = {}, fresh = [];
    var seen = function (id) { return !!state.c[id] || !!picked[id]; };
    var seed = dayKey(now) + ":" + (state.k.day === dayKey(now) ? state.k.n : 0);
    var want = Math.min(Math.max(0, newLeft), cap - old.length);
    while (fresh.length < want) {
      var c = pickNew(chains, seen, rating, seed + ":" + fresh.length);
      if (!c) break;
      picked[c.id] = true;
      fresh.push(c.id);
    }
    var set = [], i = 0, j = 0;
    while (i < old.length || j < fresh.length) {
      if (j < fresh.length && (i >= old.length || set.length % MIX === MIX - 1)) set.push({ id: fresh[j++], n: 1 });
      else set.push({ id: old[i++] });
    }
    return { set: set, i: 0, re: {}, total: set.length, ok: 0 };
  }
  // A stored session, checked (null when there is none). One stored before
  // the fixed total (no `total`): its repeats are the ids in `re`.
  function cleanSession(s) {
    if (!s || !Array.isArray(s.set) || !s.set.length) return null;
    var set = s.set.filter(function (e) { return e && typeof e.id === "string"; });
    if (!set.length) return null;
    var i = Math.max(0, Math.min(set.length, parseInt(s.i, 10) || 0));
    var re = s.re && typeof s.re === "object" ? s.re : {};
    var firsts = set.filter(function (e) { return !e.r; }).length;
    var total = parseInt(s.total, 10);
    if (!(total > 0) || total > set.length) total = Math.max(1, firsts - (s.total === undefined ? Object.keys(re).length : 0));
    var ok = Math.max(0, Math.min(total, parseInt(s.ok, 10) || 0));
    return { set: set, i: i, re: re, total: total, ok: ok };
  }
  // The card to show now, or null when the set is done.
  function current(s) { return s && s.i < s.set.length ? s.set[s.i] : null; }
  // An answer to card `id` with grade g: when it is the current card, the
  // session moves on (a wrong first answer brings it back once, an extra
  // showing; a first answer Good or Easy counts as right) → the entry
  // answered; any other card (another page, a second verdict) → null.
  function answer(s, id, g) {
    var e = current(s);
    if (!e || e.id !== id) return null;
    s.i++;
    if (!e.r && g >= 3) s.ok = (s.ok || 0) + 1;
    if (g === 1 && !s.re[id]) {
      s.re[id] = 1;
      s.set.splice(Math.min(s.i + GAP, s.set.length), 0, { id: id, r: 1 });
    }
    return e;
  }
  // {done, total, again, finished} for the bar: the set's cards done of
  // its fixed total, and whether the card to show now is a repeat.
  function progress(s) {
    if (!s) return { done: 0, total: 0, again: false, finished: false };
    var total = s.total || s.set.length, done = 0;
    for (var k = 0; k < s.i && k < s.set.length; k++) if (!s.set[k].r) done++;
    var e = current(s);
    return { done: Math.min(done, total), total: total, again: !!(e && e.r), finished: s.i >= s.set.length };
  }
  // The bar's text: "Ripetoj · 7 / 20" on the set's 7th card, "Ripetoj ·
  // 7 / 20 +1" on a repeat after the 7th; plain "Ripetoj" with no set.
  function barText(s) {
    var p = progress(s);
    if (!p.total) return "Ripetoj";
    if (p.again) return "Ripetoj · " + p.done + " / " + p.total + " +1";
    return "Ripetoj · " + Math.min(p.done + (p.finished ? 0 : 1), p.total) + " / " + p.total;
  }
  // The end screen's words for a finished set: praise only when most of it
  // was right the first time ("Bone farite!"), else "Finita — morgaŭ
  // denove" (a playtest got "Bone farite!" after 12 wrong of 13); and how
  // many were right.
  function endText(s) {
    var total = (s && s.total) || 0, ok = (s && s.ok) || 0;
    var head = 2 * ok > total ? "Bone farite!" : "Finita — morgaŭ denove.";
    return total ? head + " " + ok + " el " + total + " ĝuste." : head;
  }

  // Two saved states as one: per card the one reviewed last; the day count of `a`.
  function merge(a, b) {
    a = clean(a);
    b = clean(b);
    var out = { c: {}, k: a.k };
    Object.keys(a.c).forEach(function (id) { out.c[id] = a.c[id]; });
    Object.keys(b.c).forEach(function (id) {
      if (!out.c[id] || (b.c[id].l || 0) > (out.c[id].l || 0)) out.c[id] = b.c[id];
    });
    return out;
  }

  // A short Esperanto label for a wait in ms: "1 min", "10 min", "3 h", "4 t", "2 mon", "1,5 j".
  function wait(ms) {
    var m = ms / 60000;
    if (m < 60) return Math.max(1, Math.round(m)) + " min";
    var h = m / 60;
    if (h < 24) return Math.round(h) + " h";
    var d = h / 24;
    if (d < 30.5) return Math.round(d) + " t";
    if (d < 365) return Math.round(d / 30.4) + " mon";
    return String(Math.round(d / 36.5) / 10).replace(".", ",") + " j";
  }


  // ---- esperanto-kurso.net: rebuilding from the server's trace

  // The answers a rebuilt card replays at most: the trace counts every
  // answer, a repeat on the same day too, so a long count is no proof of as
  // many spaced reviews. Four Good answers make a 46-day interval (py-fsrs:
  // 0, 2, 11, 46 days); a card known better grows again from there.
  var REPLAY = 4;

  // A reasonable card from the server's rough trace of one item (its
  // answers, the day of the last, the last grade): a synthetic history
  // replayed through FSRS (F, fsrs.js; by grade(), as real answers), each answer Good at the time the
  // one before made it due and the last one the grade given, then moved so
  // the last answer falls at noon (UTC) of its day. Never later than now.
  function rebuildCard(F, day, count, lastGrade, now) {
    var last = Math.min(day * F.DAY + F.DAY / 2, now);
    var n = Math.max(1, Math.min(count | 0, REPLAY));
    var g = lastGrade >= 1 && lastGrade <= 4 ? lastGrade : F.GOOD;
    var card = null, t = last; // any real moment: fsrs.js reads a last review of 0 as none
    for (var i = 0; i < n - 1; i++) {
      card = grade(F, card, F.GOOD, t);
      t = card.due;
    }
    card = grade(F, card, g, t);
    var shift = last - card.l;
    card.l += shift;
    card.due += shift;
    card.r = count | 0 || 1;
    return card;
  }
  // The trace's entries ([slug, unix day, answers, last grade]) as cards
  // the state lacks; the cards it has stay as they are. → how many added.
  function addMissing(F, state, entries, now) {
    var added = 0;
    (entries || []).forEach(function (e) {
      if (!e || typeof e[0] !== "string" || state.c[e[0]]) return;
      state.c[e[0]] = rebuildCard(F, +e[1], +e[2], +e[3], now);
      added++;
    });
    return added;
  }

  exports.WINDOW = WINDOW;
  exports.open = open;
  exports.window = window_;
  exports.pickNew = pickNew;
  exports.hash = hash;
  exports.dayStart = dayStart;
  exports.dayEnd = dayEnd;
  exports.dayKey = dayKey;
  exports.clean = clean;
  exports.newLeft = newLeft;
  exports.countNew = countNew;
  exports.moreNew = moreNew;
  exports.due = due;
  exports.CAP = CAP;
  exports.GAP = GAP;
  exports.grade = grade;
  exports.plan = plan;
  exports.cleanSession = cleanSession;
  exports.current = current;
  exports.answer = answer;
  exports.progress = progress;
  exports.barText = barText;
  exports.endText = endText;
  exports.merge = merge;
  exports.wait = wait;
  exports.REPLAY = REPLAY;
  exports.rebuildCard = rebuildCard;
  exports.addMissing = addMissing;
})(typeof exports !== "undefined" ? exports : (window.EoRipetoj = {}));
