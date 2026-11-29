// ob_add(elektoj): the exercise just answered, queued for the site
// (sync_tick), and kept in the progress file until the site has it. Typed
// in every gap, elektoj is "": a typed answer, a checkpoint on the site.
// Built from tiles, elektoj is the tiles offered per tiled gap ("4,5"), and
// a multiple choice goes as its chosen option ("" too: the site knows its
// options): both are picks, which wait on the site's stack until the next
// checkpoint (internal/stako).
var g, n;
if (!global.site || global.x_slug[global.idx] == "") exit;
n = global.ob_n;
global.ob_slug[n] = global.x_slug[global.idx];
global.ob_e[n] = argument0;
if (global.kind == 3) { global.ob_na[n] = 1; global.ob_a[n, 0] = global.x_opt[global.idx, global.pick]; }
else {
  global.ob_na[n] = global.ngap;
  for (g = 0; g < global.ngap; g += 1) global.ob_a[n, g] = global.fa[g];
}
global.ob_n += 1;
save_progress();
