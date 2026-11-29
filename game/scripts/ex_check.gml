// ex_check(): Kontroli — the answer judged as the site judges it. Gaps: each
// by gap_ok. A course exercise goes to the site as an attempt (ob_add,
// sync_tick): typed in every gap, as typed (a checkpoint); with tiles in any
// gap, or a multiple choice, as a pick with the tiles offered (the site
// stacks picks and applies them, guess-corrected, at the next checkpoint).
var g, all, e;
if (!ex_ready()) exit;
if (global.kind == 3) { ob_add(""); ex_done(choice_ok(global.idx, global.pick)); exit; }
if (global.kind == 0) { ex_done(choice_ok(global.idx, global.pick)); exit; }
if (global.kind == 2) { ex_done(build_ok()); exit; }
all = 1; e = "";
for (g = 0; g < global.ngap; g += 1) {
  if (global.ftyped[g]) global.fa[g] = gap_fix(global.idx, g, global.fa[g]); // the x- and h-systems' readings
  global.fok[g] = gap_ok(global.idx, g, global.fa[g]);
  if (!global.fok[g]) all = 0;
  if (!global.ftyped[g]) { if (e != "") e += ","; e += string(max(1, global.x_nt[global.idx, g])); }
}
ob_add(e);
ex_done(all);
