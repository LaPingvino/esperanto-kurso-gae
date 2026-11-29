/*
eo-ripetoj.js — spaced repetition (Ripetoj) in the browser, as on angla.org
(its ripetoj-starto.js and ripetoj-vido.js): the pure parts are in
ripetoj.js, the scheduler in fsrs.js, the server's side in
internal/handler/ripetoj.go.

  state    localStorage "eo-ripetoj": {c: {slug: card}, k: {day, n, extra},
           u: owner}. Only cards seen. "u" names the account (a hash of
           it, <meta name="eo-ripetoj">); a state of another account is not
           this one's (a login on this device): the two are merged.
  grading  every verdict on the site (rezulto.html, data-srs/data-grade)
           grades its card: a right answer is Good, a wrong one Again; a
           self-judgement ne sciis / malfacile / bone / facile is
           Again / Hard / Good / Easy. The server writes the same grade into
           its trace while saving the answer.
  rebuild  when the server's trace holds items the state lacks (a new
           browser, another device), /ripetoj/spuro gives them and each is
           rebuilt by FSRS from its rough record (ripetoj.js rebuildCard).
  header   the count beside "Ripetoj": due cards and new ones still allowed
           today, from the state alone (no request).
  session  Komenci on /ripetoj fixes the set (ripetoj.js plan: what is due
           now, then today's new cards, at most 20) and shows each card on
           its exercise page (?ripeto=1), under the session bar ("Ripetoj ·
           7 / 20", Fini); Daŭrigi leads to the next and, when the set is
           done, to the end screen ("Bone farite!" only for a set mostly
           right, else "Finita — morgaŭ denove"; how many right). A wrong
           card comes back once, outside the fixed total ("7 / 20 +1").
           The deck is /ripetoj-api/kartoj.
  backup   Elŝuti / Restarigi save and merge the state as a file;
           Forgesi clears it here and the trace on the server.
*/
(function () {
  "use strict";
  var F = window.EoFSRS, R = window.EoRipetoj;
  if (!F || !R) return;
  var KEY = "eo-ripetoj", SESSION = "eo-ripetoj-sesio", TRIED = "eo-ripetoj-provis";
  var NEW_PER_DAY = 10, MORE = 5;

  function ls() { try { return window.localStorage; } catch (e) { return null; } }
  function ss() { try { return window.sessionStorage; } catch (e) { return null; } }
  function readJSON(store, key) {
    try { var raw = store && store.getItem(key); return raw ? JSON.parse(raw) : null; } catch (e) { return null; }
  }
  function writeJSON(store, key, v) {
    try { if (store) { if (v === null) store.removeItem(key); else store.setItem(key, JSON.stringify(v)); } } catch (e) { /* full or blocked */ }
  }

  // <meta name="eo-ripetoj" content="owner traceItems rating">
  var meta = (function () {
    var m = document.querySelector('meta[name="eo-ripetoj"]');
    var p = m ? (m.getAttribute("content") || "").split(" ") : [];
    return { owner: p[0] || "", trace: parseInt(p[1], 10) || 0, rating: isNaN(parseInt(p[2], 10)) ? 800 : parseInt(p[2], 10) };
  })();

  var raw = readJSON(ls(), KEY);
  var state = R.clean(raw);
  var owner = raw && typeof raw.u === "string" ? raw.u : "";
  // Another account's state (a login on this device): the same person's
  // answers, so it stays, merged with this account's trace below, which is
  // fetched once whatever the counts.
  var switched = !!(meta.owner && owner && owner !== meta.owner);
  if (meta.owner && owner !== meta.owner) owner = meta.owner;

  function store() {
    var empty = !Object.keys(state.c).length && !state.k.n && !state.k.extra;
    writeJSON(ls(), KEY, empty ? null : { c: state.c, k: state.k, u: owner });
  }
  function token() { return window.getEoToken ? window.getEoToken() : null; }
  function headers() { var h = {}; var t = token(); if (t) h["X-Auth-Token"] = t; return h; }

  // ---- counts
  function counts(now, deck) {
    var ids = deck ? deck.ids : null, d = R.due(state, ids, now);
    var seen = 0;
    Object.keys(state.c).forEach(function (id) { if (!ids || ids[id]) seen++; });
    var nov = R.newLeft(state, now, NEW_PER_DAY);
    if (deck) nov = Math.min(nov, deck.size - seen);
    return { nun: d.learn.length + d.rev.length + nov, ripetoj: d.learn.length + d.rev.length, novaj: nov, konataj: seen };
  }
  function showCount(deck) {
    var c = counts(Date.now(), deck);
    document.querySelectorAll("[data-ripetoj-nombro]").forEach(function (el) {
      el.textContent = c.nun ? String(c.nun) : "";
      el.hidden = !c.nun;
    });
    return c;
  }

  // ---- grading
  function respondi(id, g, now) {
    now = now || Date.now();
    var old = state.c[id] || null;
    var h = R.hash(id + ":" + (old ? old.r : 0));
    state.c[id] = R.grade(F, old, g, now, { fuzz: function () { return (h % 100000) / 100000; } });
    store();
    return state.c[id];
  }

  // ---- the deck
  var deckPromise = null;
  function loadDeck() {
    if (!deckPromise) {
      deckPromise = fetch("/ripetoj-api/kartoj").then(function (r) {
        if (!r.ok) throw new Error("kartoj " + r.status);
        return r.json();
      }).then(function (j) {
        var chains = [], ids = {}, size = 0;
        (j.c || []).forEach(function (ch) {
          var chain = [];
          ch.forEach(function (x) { if (!ids[x[0]]) { ids[x[0]] = true; size++; chain.push({ id: x[0], r: x[1] }); } });
          if (chain.length) chains.push(chain);
        });
        return { chains: chains, ids: ids, size: size };
      });
      deckPromise.catch(function () { deckPromise = null; });
    }
    return deckPromise;
  }

  // ---- the session: a fixed set (ripetoj.js plan), kept in this tab
  function session() { return R.cleanSession(readJSON(ss(), SESSION)); }
  function saveSession(s) { writeJSON(ss(), SESSION, s); }
  function newSession(deck) {
    var now = Date.now();
    return R.plan(state, deck.chains, deck.ids, now, R.newLeft(state, now, NEW_PER_DAY), meta.rating);
  }
  function cardHref(e) { return "/ekzerco/" + encodeURIComponent(e.id) + "?ripeto=1"; }
  // Where Daŭrigi leads: the set's next card, or the end screen.
  function nextHref(s) { var e = R.current(s); return e ? cardHref(e) : "/ripetoj?plu=1"; }
  function begin(s) {
    if (!s || !R.current(s)) return false;
    saveSession(s);
    location.href = cardHref(R.current(s));
    return true;
  }

  // The session bar (base.html "ripetojfadeno"): text ("Ripetoj · 7 / 20",
  // "… +1" on a repeat: ripetoj.js barText) and the progress bar, done of
  // the set's fixed total.
  function showBar(text, total, done) {
    document.querySelectorAll('[data-rb="nombro"]').forEach(function (el) { el.textContent = text; });
    document.querySelectorAll('[data-rb="bar"]').forEach(function (el) {
      el.setAttribute("aria-valuemax", String(total));
      el.setAttribute("aria-valuenow", String(done));
      el.setAttribute("aria-valuetext", total ? done + " el " + total : "");
      var i = el.querySelector("i");
      if (i) i.style.width = (total ? Math.round(100 * done / total) : 0) + "%";
    });
  }
  var inSession = /[?&]ripeto=1(&|$)/.test(location.search);
  var here = (function () {
    var m = /^\/ekzerco\/([^/?#]+)/.exec(location.pathname);
    try { return m ? decodeURIComponent(m[1]) : ""; } catch (e) { return ""; }
  })();
  // The bar for a session as it stands.
  function showSessionBar(s) {
    var p = R.progress(s);
    showBar(R.barText(s), p.total, p.done);
  }
  // A card page of the session: its place in the set.
  function showCardBar() { showSessionBar(session()); }

  // A verdict swapped into the stage's dock: grade its card; in a session,
  // move the set on (only for its current card) and point Daŭrigi at the next.
  document.addEventListener("htmx:afterSwap", function (evt) {
    var dock = evt.detail && evt.detail.target;
    if (!dock || dock.id !== "dock") return;
    var v = dock.querySelector("[data-srs]");
    if (!v) return;
    var id = v.getAttribute("data-srs"), g = parseInt(v.getAttribute("data-grade"), 10);
    if (!id || !(g >= 1 && g <= 4)) return;
    var wasNew = !state.c[id];
    respondi(id, g);
    if (inSession) {
      var s = session(), e = R.answer(s, id, g);
      if (e) {
        if (e.n && wasNew) { R.countNew(state, Date.now()); store(); }
        saveSession(s);
        var p = R.progress(s);
        showBar("Ripetoj · " + p.done + " / " + p.total, p.total, p.done); // answered: done so far
      }
      var cont = dock.querySelector("[data-continue]");
      if (cont && s) cont.setAttribute("href", nextHref(s));
    }
    showCount(null);
  });

  // ---- rebuilding from the server's trace
  // The gap left after the last fetch (trace items with no card here: items
  // gone from the course) is kept, so it alone never fetches again.
  function rebuild() {
    if (switched) store();
    if (!meta.owner || !meta.trace) return Promise.resolve(0);
    var gap = meta.trace - Object.keys(state.c).length;
    var last = readJSON(ls(), TRIED);
    var known = last && last.o === meta.owner ? last.gap : 0;
    if (!switched && gap <= known) return Promise.resolve(0);
    return fetch("/ripetoj/spuro", { headers: headers(), credentials: "same-origin" }).then(function (r) {
      return r.ok ? r.json() : null;
    }).then(function (j) {
      if (!j || j.o !== meta.owner) return 0;
      var n = R.addMissing(F, state, j.e, Date.now());
      if (n || switched) store();
      writeJSON(ls(), TRIED, { o: meta.owner, gap: Math.max(0, meta.trace - Object.keys(state.c).length) });
      switched = false;
      return n;
    }).catch(function () { return 0; });
  }

  // ---- backup
  function eksporti() {
    return JSON.stringify({ "esperanto-kurso.net": 1, dato: new Date().toISOString(), ripetoj: { c: state.c, k: state.k } });
  }
  function importi(text) {
    var o = JSON.parse(text);
    if (!o || o["esperanto-kurso.net"] !== 1) throw new Error("ne kopio");
    var merged = R.merge(state, o.ripetoj);
    var changed = Object.keys(merged.c).filter(function (id) { return merged.c[id] !== state.c[id]; }).length;
    state = merged;
    store();
    return changed;
  }
  function forgesi() {
    state = R.clean(null);
    store();
    writeJSON(ss(), SESSION, null);
    writeJSON(ls(), TRIED, null);
    return fetch("/ripetoj/forgesi", { method: "POST", headers: headers(), credentials: "same-origin" });
  }

  // ---- the page /ripetoj: the summary before, the end screen after.
  // Only Komenci and +5 novaj make a set; ?plu=1 (Daŭrigi) goes on with the
  // stored one or shows its end; any other visit (Fini, the menu) ends it.
  function page(root) {
    var $ = function (k) { return root.querySelector('[data-r="' + k + '"]'); };
    var note = $("noto"), plu = root.hasAttribute("data-plu");
    var s0 = session();
    if (plu && s0 && R.current(s0)) { location.replace(cardHref(R.current(s0))); return; }
    var finished = !!(plu && s0 && R.progress(s0).finished);
    if (!finished) saveSession(null);
    function render(deck) {
      var c = showCount(deck), ahead = newSession(deck).set.length;
      $("ripetoj").textContent = String(c.ripetoj);
      $("novaj").textContent = String(c.novaj);
      $("konataj").textContent = String(c.konataj);
      if (finished) showSessionBar(s0); else showBar(ahead ? "Ripetoj · 0 / " + ahead : "Ripetoj", ahead, 0);
      var end = finished || !ahead;
      $("komenci").hidden = !ahead;
      $("komenci-teksto").textContent = finished ? "Pliaj ripetoj" : "Komenci";
      $("komenci").classList.toggle("quiet", finished);
      $("fino").hidden = !end;
      $("fino-teksto").textContent = finished ? R.endText(s0) : "Nenio por hodiaŭ.";
      $("pli").hidden = !end || ahead > 0 || c.konataj >= deck.size;
      root.removeAttribute("aria-busy");
    }
    loadDeck().then(function (deck) {
      render(deck);
      $("komenci").addEventListener("click", function () { if (!begin(newSession(deck))) render(deck); });
      $("pli").addEventListener("click", function () {
        R.moreNew(state, Date.now(), MORE);
        store();
        if (!begin(newSession(deck))) render(deck);
      });
      $("elsxuti").addEventListener("click", function () {
        try {
          var a = document.createElement("a");
          a.href = URL.createObjectURL(new Blob([eksporti()], { type: "application/json" }));
          a.download = "esperanto-kurso-ripetoj-" + new Date().toISOString().slice(0, 10) + ".json";
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
          note.textContent = "Konservu la dosieron.";
        } catch (e) { note.textContent = "Ne eblis elŝuti."; }
      });
      var input = $("dosiero");
      $("restarigi").addEventListener("click", function () { input.click(); });
      input.addEventListener("change", function () {
        var f = input.files && input.files[0];
        if (!f) return;
        var rd = new FileReader();
        rd.onload = function () {
          try { note.textContent = "Restarigita: " + importi(String(rd.result)) + " kartoj."; render(deck); }
          catch (e) { note.textContent = "Ĉi tiu dosiero ne estas kopio de Esperanto-kurso."; }
          input.value = "";
        };
        rd.readAsText(f);
      });
      $("forgesi").addEventListener("click", function () {
        if (!confirm("Ĉu forgesi ĉiujn ripetojn? Tion oni ne povas malfari.")) return;
        forgesi().then(function () { note.textContent = "Forgesita."; render(deck); }, function () { note.textContent = "Forgesita ĉi tie; la servilo ne respondis."; render(deck); });
      });
    }).catch(function () { note.textContent = "La kartoj ne ŝargiĝis. Provu denove poste."; root.removeAttribute("aria-busy"); });
  }

  function start() {
    showCount(null);
    if (inSession) showCardBar();
    rebuild().then(function (n) {
      if (n) showCount(null);
      var root = document.getElementById("ripetoj");
      if (root) page(root);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
