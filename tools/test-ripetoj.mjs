// test-ripetoj: the cards' order and the rebuild from the server's trace
// and the session's fixed set (static/ripetoj.js over static/fsrs.js), run without a browser
// (node tools/test-ripetoj.mjs; go test runs it too, node_test.go).
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const load = (name) => {
  const E = {};
  vm.runInNewContext(fs.readFileSync(path.join(ROOT, "static", name), "utf8"), { exports: E });
  return E;
};
const F = load("fsrs.js");
const R = load("ripetoj.js");
const { DAY, MIN, AGAIN, HARD, GOOD, EASY } = F;

let n = 0;
const t = (name, fn) => {
  fn();
  n++;
};
const NOW = Date.UTC(2026, 10, 27, 15, 0, 0);
const today = Math.floor(NOW / DAY);
const card = (daysAgo, count, grade) => R.rebuildCard(F, today - daysAgo, count, grade, NOW);

t("rebuild: the last review is noon UTC of its day, never after now", () => {
  const c = card(3, 2, GOOD);
  assert.equal(c.l, (today - 3) * DAY + DAY / 2);
  const c0 = R.rebuildCard(F, today, 1, GOOD, (today * DAY) + 3600000);
  assert.ok(c0.l <= (today * DAY) + 3600000);
});
t("rebuild: due never before the last review; a valid card for clean()", () => {
  for (const g of [AGAIN, HARD, GOOD, EASY]) for (const k of [1, 2, 3, 5, 12, 63]) for (const ago of [0, 1, 7, 40, 400]) {
    const c = card(ago, k, g);
    assert.ok(c.due > c.l, `due ${c.due} ≤ last ${c.l} (grade ${g}, ${k} answers, ${ago} days ago)`);
    assert.ok(c.s > 0 && c.d >= 1 && c.d <= 10 && [1, 2, 3].includes(c.t));
    assert.equal(c.r, k);
  }
  const s = R.clean({ c: { a: card(2, 3, GOOD) } });
  assert.ok(s.c.a, "clean() drops a rebuilt card");
});
t("rebuild: a last Again is due within a day of the last answer (learning or relearning)", () => {
  for (const k of [1, 2, 4, 10]) {
    const c = card(5, k, AGAIN);
    assert.ok(c.due - c.l <= DAY, `${k} answers then Again: due ${(c.due - c.l) / DAY} days after`);
    assert.ok(c.t === F.LEARNING || c.t === F.RELEARNING);
  }
});
t("rebuild: one Good answer is a review card, as a real first answer (grade)", () => {
  const c = card(1, 1, GOOD);
  assert.equal(c.t, F.REVIEW);
  assert.ok(c.due - c.l >= DAY, `due ${(c.due - c.l) / MIN} min after`);
});
t("rebuild: from two Good/Easy answers on, a review card; more answers, a longer interval", () => {
  let prev = 0;
  for (const k of [2, 3, 4]) {
    const c = card(0, k, GOOD);
    assert.equal(c.t, F.REVIEW, `${k} answers`);
    const ivl = c.due - c.l;
    assert.ok(ivl > prev, `${k} answers: interval ${ivl / DAY} d, not longer than ${prev / DAY} d`);
    prev = ivl;
  }
  assert.equal(card(0, 2, EASY).t, F.REVIEW);
  assert.ok(card(0, 3, EASY).due > card(0, 3, GOOD).due, "Easy not later than Good");
  assert.ok(card(0, 3, HARD).due < card(0, 3, GOOD).due, "Hard not sooner than Good");
});
t("rebuild: a long count replays at most REPLAY answers, so the interval stays sensible", () => {
  const c = card(0, 63, GOOD);
  assert.deepEqual(c.due - c.l, card(0, R.REPLAY, GOOD).due - card(0, R.REPLAY, GOOD).l);
  assert.ok((c.due - c.l) / DAY < 365, `63 answers: ${(c.due - c.l) / DAY} days`);
  assert.ok((c.due - c.l) / DAY >= 30, `63 answers: only ${(c.due - c.l) / DAY} days`);
});
t("rebuild: a card answered long ago is due now; one answered today is not", () => {
  const old = card(400, 3, GOOD), fresh = card(0, 3, GOOD);
  assert.ok(old.due <= NOW, "a year-old card is not due");
  assert.ok(fresh.due > R.dayEnd(NOW), "a card answered today is due today");
  const s = R.clean({ c: { old, fresh } });
  assert.deepEqual([...R.due(s, null, NOW).rev], ["old"]);
});
t("addMissing: adds the cards the state lacks and keeps the ones it has", () => {
  const s = R.clean(null);
  s.c.a = F.review(null, GOOD, NOW - DAY);
  const keep = s.c.a;
  const added = R.addMissing(F, s, [["a", today, 5, EASY], ["b", today - 3, 2, GOOD], [null, 1, 1, 1], ["c", today - 1, 1, AGAIN]], NOW);
  assert.equal(added, 2);
  assert.equal(s.c.a, keep);
  assert.ok(s.c.b && s.c.c);
  assert.equal(R.addMissing(F, s, null, NOW), 0);
});
t("new cards: a series opens card by card; the window is the three open ones nearest the rating, at or below it", () => {
  const chain = [{ id: "s1", r: 900 }, { id: "s2", r: 950 }, { id: "s3", r: 1000 }, { id: "s4", r: 1050 }];
  const single = [{ id: "x", r: 1800 }];
  const seen = (ids) => (id) => ids.includes(id);
  assert.deepEqual([...R.window([chain, single], seen([]), 900).map((c) => c.id)], ["s1"], "nothing above the level while one below is open");
  assert.deepEqual([...R.window([chain, single], seen([]), 2000).map((c) => c.id)], ["x", "s1"]);
  assert.deepEqual([...R.window([chain, single], seen(["s1"]), 900).map((c) => c.id)], ["s2", "s3", "x"], "only above: the lowest");
  // a high reading text's question (rating 1950) never reaches a learner at A2
  const hard = [{ id: "kr", r: 1950 }], easy = [{ id: "a", r: 1100 }, { id: "b", r: 1150 }];
  for (let i = 0; i < 20; i++) assert.notEqual(R.pickNew([hard, easy], seen([]), 1300, "s" + i).id, "kr");
  assert.deepEqual([...R.window([chain, single], seen(["s2"]), 1800).map((c) => c.id)], ["x", "s4", "s3"]);
  const pick = R.pickNew([chain], seen([]), 900, "2026-11-27:0");
  assert.equal(pick.id, "s1");
});
t("the day's limit of new cards, and +5 more", () => {
  const s = R.clean(null);
  assert.equal(R.newLeft(s, NOW, 10), 10);
  for (let i = 0; i < 4; i++) R.countNew(s, NOW);
  assert.equal(R.newLeft(s, NOW, 10), 6);
  R.moreNew(s, NOW, 5);
  assert.equal(R.newLeft(s, NOW, 10), 11);
  assert.equal(R.newLeft(s, NOW + 2 * DAY, 10), 10);
});

t("grade: a new card answered right graduates at once; wrong or hard keeps the steps; FSRS otherwise", () => {
  const good = R.grade(F, null, GOOD, NOW);
  assert.equal(good.t, F.REVIEW);
  assert.equal(good.due - NOW, F.nextInterval(F.PARAMS[2]) * DAY);
  assert.equal(R.grade(F, null, EASY, NOW).t, F.REVIEW);
  const again = R.grade(F, null, AGAIN, NOW);
  assert.equal(again.t, F.LEARNING);
  assert.equal(again.due - NOW, 1 * MIN);
  assert.equal(R.grade(F, null, HARD, NOW).t, F.LEARNING);
  // a known card: exactly FSRS
  assert.deepEqual(R.grade(F, again, GOOD, NOW + MIN), F.review(again, GOOD, NOW + MIN));
  assert.deepEqual(R.grade(F, good, GOOD, good.due), F.review(good, GOOD, good.due));
});

// A deck of `k` single-card chains and a state of `due` review cards due now.
const deck = (k) => {
  const chains = [], ids = {};
  for (let i = 0; i < k; i++) { chains.push([{ id: "c" + i, r: 900 + i }]); ids["c" + i] = true; }
  return { chains, ids };
};
const withDue = (d, k) => {
  const s = R.clean(null);
  for (let i = 0; i < k; i++) {
    const c = R.grade(F, null, GOOD, NOW - 30 * DAY);
    s.c["r" + i] = c;
    d.chains.push([{ id: "r" + i, r: 900 }]);
    d.ids["r" + i] = true;
  }
  return s;
};
// The session as the browser keeps it between pages: through
// sessionStorage (JSON) and back through cleanSession.
const stored = (s) => R.cleanSession(JSON.parse(JSON.stringify(s)));
// Runs a session through: answers each current card with grade(id, round),
// grading the state as eo-ripetoj.js does, the session stored and read
// back between cards. → the answers given (and s.last: the session at the
// end).
const run = (s, state, gradeOf, now) => {
  let n = 0;
  const total = R.progress(s).total;
  for (let e = R.current(s); e; e = R.current(s)) {
    const g = gradeOf(e.id, n);
    if (e.n && !state.c[e.id]) R.countNew(state, now);
    state.c[e.id] = R.grade(F, state.c[e.id] || null, g, now + n * MIN);
    assert.ok(R.answer(s, e.id, g));
    s = stored(s);
    assert.equal(R.progress(s).total, total, "the set's total changed on the way");
    n++;
    assert.ok(n < 1000, "the session does not end");
  }
  run.last = s;
  return n;
};

t("session: the set is what is due, then today's new cards, at most CAP; a new card every third", () => {
  const d = deck(30);
  const state = R.clean(null);
  let s = R.plan(state, d.chains, d.ids, NOW, 10, 900);
  assert.equal(s.set.length, 10, "ten new cards for a fresh learner");
  assert.ok(s.set.every((e) => e.n));
  assert.equal(new Set(s.set.map((e) => e.id)).size, 10, "a card twice in the set");
  const d2 = deck(30), st2 = withDue(d2, 7);
  s = R.plan(st2, d2.chains, d2.ids, NOW, 10, 900);
  assert.equal(s.set.length, 17);
  assert.deepEqual([...s.set.slice(0, 3).map((e) => !!e.n)], [false, false, true]);
  const d3 = deck(5), st3 = withDue(d3, 25);
  s = R.plan(st3, d3.chains, d3.ids, NOW, 10, 900);
  assert.equal(s.set.length, R.CAP, "capped");
  assert.ok(s.set.every((e) => !e.n), "due cards come before new ones");
  assert.equal(R.plan(st3, d3.chains, d3.ids, NOW, 10, 900, 5).set.length, 5);
});
t("session: all answered right ends after exactly the set, and nothing is left for today (Joop's endless tail)", () => {
  const d = deck(40), state = withDue(d, 6);
  const s = R.plan(state, d.chains, d.ids, NOW, 10, 900);
  const size = s.set.length;
  assert.equal(size, 16);
  assert.deepEqual({ ...R.progress(s) }, { done: 0, total: size, again: false, finished: false });
  assert.equal(run(s, state, () => GOOD, NOW), size);
  assert.deepEqual({ ...R.progress(run.last) }, { done: size, total: size, again: false, finished: true });
  assert.equal(R.endText(run.last), `Bone farite! ${size} el ${size} ĝuste.`);
  assert.equal(R.newLeft(state, NOW, 10), 0, "today's new cards counted");
  for (const later of [NOW + 20 * MIN, NOW + 60 * MIN, NOW + 3 * 3600000]) {
    const again = R.plan(state, d.chains, d.ids, later, R.newLeft(state, later, 10), 900);
    assert.equal(again.set.length, 0, `a new session ${(later - NOW) / MIN} min later has ${again.set.length} cards`);
  }
});
t("session: a wrong card comes back once, GAP later, as a +1 outside the fixed total; then the set ends", () => {
  const d = deck(20), state = R.clean(null);
  let s = R.plan(state, d.chains, d.ids, NOW, 10, 900);
  const first = s.set[0].id;
  assert.equal(R.barText(s), "Ripetoj · 1 / 10");
  assert.ok(R.answer(s, first, AGAIN));
  s = stored(s);
  assert.equal(R.progress(s).total, 10, "the total grew with the wrong card (a playtest: 13 / 13 → 13 / 19)");
  assert.equal(s.set[1 + R.GAP].id, first);
  assert.ok(!s.set[1 + R.GAP].n, "the repeat is not a new card again");
  assert.ok(s.set[1 + R.GAP].r, "the repeat is marked as one");
  assert.equal(R.barText(s), "Ripetoj · 2 / 10");
  for (let k = 0; k < R.GAP; k++) R.answer(s, R.current(s).id, GOOD);
  assert.equal(R.current(s).id, first);
  assert.equal(R.barText(s), `Ripetoj · ${1 + R.GAP} / 10 +1`, "the repeat shows as +1 after the cards done");
  assert.equal(R.progress(s).done, 1 + R.GAP);
  R.answer(s, first, GOOD);
  assert.equal(R.barText(s), `Ripetoj · ${2 + R.GAP} / 10`);
  assert.equal(s.ok, R.GAP, "a repeat answered right is no first answer right");
  // wrong every time: each card back once only, and no praise at the end
  const s2 = R.plan(R.clean(null), d.chains, d.ids, NOW, 10, 900);
  const n = run(s2, R.clean(null), () => AGAIN, NOW);
  assert.equal(n, 20);
  assert.deepEqual({ ...R.progress(run.last) }, { done: 10, total: 10, again: false, finished: true });
  assert.equal(R.endText(run.last), "Finita — morgaŭ denove. 0 el 10 ĝuste.");
  // most wrong (a playtest: "Bone farite!" after 12 of 13 wrong), half right, most right
  for (const [right, head] of [[1, "Finita — morgaŭ denove."], [5, "Finita — morgaŭ denove."], [6, "Bone farite!"]]) {
    const s4 = R.plan(R.clean(null), d.chains, d.ids, NOW, 10, 900);
    const ids = s4.set.slice(0, right).map((e) => e.id);
    run(s4, R.clean(null), (id) => (ids.includes(id) ? GOOD : AGAIN), NOW);
    assert.equal(R.endText(run.last), `${head} ${right} el 10 ĝuste.`);
  }
  // the last card wrong: it comes straight back, then the end
  const s3 = R.plan(R.clean(null), d.chains, d.ids, NOW, 2, 900);
  R.answer(s3, s3.set[0].id, GOOD);
  const last = s3.set[1].id;
  R.answer(s3, last, AGAIN);
  assert.equal(R.current(s3).id, last);
  R.answer(s3, last, AGAIN);
  assert.equal(R.current(s3), null);
  assert.ok(R.progress(s3).finished);
});
t("session: only the current card moves it on (a second verdict, another page)", () => {
  const d = deck(5);
  const s = R.plan(R.clean(null), d.chains, d.ids, NOW, 3, 900);
  const [a, b] = s.set.map((e) => e.id);
  assert.equal(R.answer(s, b, GOOD), null);
  assert.equal(s.i, 0);
  assert.ok(R.answer(s, a, GOOD));
  assert.equal(R.answer(s, a, GOOD), null, "the same card twice");
  assert.equal(s.i, 1);
  assert.equal(R.answer(null, a, GOOD), null);
});
t("session: a stored session, checked", () => {
  assert.equal(R.cleanSession(null), null);
  assert.equal(R.cleanSession({ set: [] }), null);
  assert.equal(R.cleanSession({ set: [{ id: 3 }] }), null);
  const s = R.cleanSession({ set: [{ id: "a" }, { id: "b", n: 1 }], i: 9 });
  assert.equal(s.i, 2);
  assert.ok(R.progress(s).finished);
  assert.deepEqual({ ...R.progress(null) }, { done: 0, total: 0, again: false, finished: false });
  assert.equal(R.barText(null), "Ripetoj");
  // one stored before the fixed total: its repeat (in re) is no card of the set
  const old = R.cleanSession({ set: [{ id: "a" }, { id: "b" }, { id: "a" }], i: 1, re: { a: 1 } });
  assert.equal(old.total, 2);
  assert.equal(R.progress(old).total, 2);
});
t("due: a learning card waiting on its step is not due yet", () => {
  const s = R.clean(null);
  s.c.a = R.grade(F, null, AGAIN, NOW);
  assert.deepEqual([...R.due(s, null, NOW).learn], []);
  assert.deepEqual([...R.due(s, null, NOW + MIN).learn], ["a"]);
});

console.log(`test-ripetoj: ${n} testoj bone`);
