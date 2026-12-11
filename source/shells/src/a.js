(() => {
const DATA = __DATA__;   // songs: {t: title, a: artists, id: Tidal track id, g: [tag indexes], p: its direction from the centre}; tags; tp: each subgenre's direction; fams: {name, tags}; fp: each genre's direction
const SONGS = DATA.songs, TAGS = DATA.tags.map(t => t.replace(/\bhip hop\b/g, 'hip-hop')), FAMS = DATA.fams;   // every hip-hop subgenre is written with the hyphen
const N = SONGS.length, NT = TAGS.length, NF = FAMS.length, M = N + NT + NF, TAU = Math.PI * 2;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const io = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;   // slow start, slow finish
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const WORD = { 'r&b': 'R&B', uk: 'UK', idm: 'IDM', mpb: 'MPB', 'lo-fi': 'Lo-Fi' };
const nice = s => s.split(' ').map(w => WORD[w] || w.split('-').map(p => p.charAt(0).toUpperCase() + p.slice(1)).join('-')).join(' ');
const rnd = seed => { let t = seed * 2654435761 >>> 0; return () => { t += 0x6D2B79F5; let x = Math.imul(t ^ t >>> 15, 1 | t); x ^= x + Math.imul(x ^ x >>> 7, 61 | x); return ((x ^ x >>> 14) >>> 0) / 4294967296; }; };

// A song belongs to every tag it carries, and through its tags to one or more families.
const tagFam = []; FAMS.forEach((f, k) => f.tags.forEach(t => { tagFam[t] = k; }));
const has = SONGS.map(s => new Set(s.g));
const inFam = SONGS.map(s => new Set(s.g.map(t => tagFam[t])));
const matches = (i, s) => s.tag == null ? inFam[i].has(s.f) : has[i].has(s.tag);
const songsOf = s => SONGS.map((_, i) => i).filter(i => matches(i, s));
const label = s => s.tag == null ? FAMS[s.f].name : nice(TAGS[s.tag]);
const CARRIED = TAGS.map((_, t) => SONGS.filter((_, i) => has[i].has(t)).length);

// ---- the sphere: three shells. Outside, the songs (index 0 to N-1). In the middle, the subgenres (N to N+NT-1). At the core, the genres (N+NT and up).
// Every point has one fixed direction from the centre. Songs are evenly spaced, each next to songs it shares subgenres with; a subgenre sits under its songs, a genre under its subgenres.
const DIR = [...SONGS.map(s => s.p), ...DATA.tp, ...DATA.fp];
const R_TAG = 0.6, R_FAM = 0.27, RAD = i => i >= N + NT ? R_FAM : i >= N ? R_TAG : 1;
const nameOf = i => i < N ? SONGS[i].t + ' - ' + SONGS[i].a : i < N + NT ? TAGS[i - N].toUpperCase() : FAMS[i - N - NT].name.toUpperCase();
// every pair of songs that shares a subgenre, with a strength: sharing a rare subgenre counts for more than sharing a common one
const PAIRS = []; for (let a = 0; a < N; a++) for (let b = a + 1; b < N; b++) { let w = 0; for (const t of SONGS[a].g) if (has[b].has(t)) w += 1 / CARRIED[t]; if (w) PAIRS.push([a, b, w]); }
const WMAX = Math.max(...PAIRS.map(p => p[2]));
// Curved lines that stay on a shell's surface. A curve means a line lives on a shell; a straight line means it crosses from one shell to the next.
const slerp = (a, b, t) => { const d = clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1), th = Math.acos(d); if (th < 1e-4) return a; const sn = Math.sin(th), p = Math.sin((1 - t) * th) / sn, q = Math.sin(t * th) / sn; return [a[0] * p + b[0] * q, a[1] * p + b[1] * q, a[2] * p + b[2] * q]; };
const KA = 14, mkArc = (a, b, w) => { const pts = []; for (let k = 0; k <= KA; k++) pts.push(slerp(DIR[a], DIR[b], k / KA)); return { r: RAD(a), w, pts }; };
const ARCS = []; (() => {
  // outside: every song is joined to the web by its strongest connection (no loops), plus the thirty strongest connections left over
  const par = SONGS.map((_, i) => i), find = i => par[i] === i ? i : (par[i] = find(par[i])), sorted = PAIRS.slice().sort((x, y) => y[2] - x[2]), rest = [];
  for (const [a, b, w] of sorted) { const fa = find(a), fb = find(b); if (fa !== fb) { par[fa] = fb; ARCS.push(mkArc(a, b, 0.55 + 0.45 * Math.pow(w / WMAX, 0.5))); } else rest.push([a, b, w]); }
  rest.slice(0, 30).forEach(([a, b, w]) => ARCS.push(mkArc(a, b, 0.55 + 0.45 * Math.pow(w / WMAX, 0.5))));
  // middle: each genre runs one route through its own subgenres, always on to the nearest one not yet visited
  FAMS.forEach(f => { const left = f.tags.slice().sort((x, y) => CARRIED[y] - CARRIED[x]); let cur = left.shift(); while (left.length) { let bi = 0, bd = -2; left.forEach((t, k) => { const A = DIR[N + cur], B = DIR[N + t], d = A[0] * B[0] + A[1] * B[1] + A[2] * B[2]; if (d > bd) { bd = d; bi = k; } }); const nx = left.splice(bi, 1)[0]; ARCS.push(mkArc(N + cur, N + nx, 0.8)); cur = nx; } });
  // core: two genres are joined when at least three songs carry subgenres from both
  for (let x = 0; x < NF; x++) for (let y = x + 1; y < NF; y++) { const n = SONGS.filter((_, i) => inFam[i].has(x) && inFam[i].has(y)).length; if (n >= 3) ARCS.push(mkArc(N + NT + x, N + NT + y, clamp(0.5 + n / 30, 0.5, 1))); } })();
// the faint lines of a globe on each shell: an equator, two parallels and four meridians
const GRAT = []; (() => { const K = 72; for (const lat of [0, 0.62, -0.62]) { const c = []; for (let k = 0; k <= K; k++) { const a = TAU * k / K, rr = Math.sqrt(1 - lat * lat); c.push([rr * Math.cos(a), lat, rr * Math.sin(a)]); } GRAT.push(c); }
  for (let m = 0; m < 4; m++) { const c = [], lon = Math.PI * m / 4; for (let k = 0; k <= K; k++) { const a = TAU * k / K; c.push([Math.cos(a) * Math.cos(lon), Math.sin(a), Math.cos(a) * Math.sin(lon)]); } GRAT.push(c); } })();
// the field it sits in: fine points far beyond the sphere, in every direction. Decoration, not data.
const DEEP = []; (() => { const r = rnd(31), g = () => Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))) * Math.cos(TAU * r()); for (let k = 0; k < 3600; k++) { const v = [g(), g(), g()], L = Math.hypot(v[0], v[1], v[2]) || 1, R = 1.7 * Math.pow(22, r()); DEEP.push([v[0] / L * R, v[1] / L * R, v[2] / L * R, 0.5 + r() * 0.9, 0.25 + r() * 0.6]); } })();
// The lines of a pick, in the order they draw: from the picked thing outward. A genre runs to its subgenres, then each subgenre to its songs. A subgenre runs to its genre, then to its songs.
const tieCache = {};
const tiesOf = s => { const k = s.f + ':' + s.tag; if (tieCache[k]) return tieCache[k]; const out = [], F = N + NT + s.f;
  if (s.tag == null) { const tags = FAMS[s.f].tags.slice().sort((a, b) => CARRIED[b] - CARRIED[a]); tags.forEach(t => out.push([F, N + t])); tags.forEach(t => SONGS.forEach((_, i) => { if (has[i].has(t)) out.push([N + t, i]); })); }
  else { out.push([N + s.tag, F]); SONGS.forEach((_, i) => { if (has[i].has(s.tag)) out.push([N + s.tag, i]); }); }
  return tieCache[k] = out; };
const nodeOf = s => s.tag == null ? N + NT + s.f : N + s.tag;

// ---- state
let sel = [];           // up to two picks, one per family: {f, tag}; tag null means the whole family
let active = -1;        // the selected song
let grow = 0;           // 0..1, how far the selected dot has grown
let hover = -1, rowHover = -1;   // hover: any point under the pointer; rowHover: a song in the side list
let allOpen = false;    // the All menu
const MARK = { rest: 1.05, open: 0.5 };   // the wordmark's size at rest and while the right menu is open, as chosen in the type tester
let subR = 0, subMove = null, subKey = '';   // how far the subgenre row is unfolded (0 to 1), and the move it is making, if any
let focus = null;       // the picked family whose subgenres run under the bar
/* On a desktop the size follows how deep the selection goes: the whole sphere with nothing picked, one press of + closer for a genre, one more for a subgenre or a song. On a phone it stays put. */
const wide = matchMedia('(min-width:761px)'), lv = d => wide.matches ? Math.pow(1.4, d) : 1, zmax = () => wide.matches ? 4.2 : 3;
const stepOf = () => active >= 0 ? 2 : !sel.length ? 0 : sel[sel.length - 1].tag != null ? 2 : 1;
let restZ = 1, goal = 1;   /* restZ: the size the current depth rests at; names, onward lines and the slide to the middle go by how far past it you are. goal: the size last aimed for */
let yaw = 0.5, pit = 0.28, zoom = 1, idle = 0, DT = 0, OX = 0, OY = 0;   // the view: turn, tilt, how close, and the slide that keeps a selection in the middle when you come closer
const ZMIN = 0.6, SIDE = 1.05;   // SIDE: a selected thing is turned to the left of the sphere, not the dead centre, so its lines run across the view where you can see them
let tw = null;          // the move in progress
let keep = false;      /* true while the view is where a selection put it; turning the sphere by hand lets go */
let nudge = null;       // a zoom the − / + buttons asked for
let markT = 0, markKey = '';   // how far the wordmark and the side menu are between closed (0) and open (1); they travel with the sphere's own move
let markBox = [0, 0, 0, 0], navBoxes = [];
let W = 0, H = 0, dpr = 1, C = {};

// One move for every change of view: the sphere turns to bring `node` round to the left (or stays as it is when node is null) and comes to zoom `z` (or keeps the zoom you set),
// and the side menu, the wordmark, the subgenre row and the lines all take their progress from this same move.
function go(node, z, side) {
  nudge = null; keep = node != null; const r1 = lv(stepOf()), z1 = z != null ? z : r1 !== goal ? r1 : tw && tw.cam ? tw.z1 : zoom; goal = r1; let y1 = yaw, p1 = pit;   /* a change of depth goes to that depth's size; a change at the same depth keeps the zoom you have */
  const L = wide.matches ? Math.max(1, z1) : 1;   /* closer in, turn the selected thing less far to the side and follow it further up or down, so it lands in the same place on screen as it does on the whole sphere */
  if (node != null) { const d = typeof node === 'number' ? DIR[node] : node; y1 = Math.atan2(-d[0], d[2]) - Math.asin(Math.sin(side == null ? SIDE : side) / L); y1 = yaw + (((y1 - yaw + Math.PI) % TAU) + TAU) % TAU - Math.PI; { const lat = Math.asin(clamp(d[1], -1, 1)); p1 = L > 1 ? clamp(lat - Math.asin(Math.sin(lat * 0.45) / L), -0.95, 0.95) : clamp(lat * 0.55, -0.6, 0.6); } }
  if (reduce) { yaw = y1; pit = p1; zoom = z1; restZ = r1; tw = null; markT = panelOpen ? 1 : 0; return; }
  const far = Math.abs(y1 - yaw) + Math.abs(p1 - pit), pd = clamp(1.05 + far * 0.3, 1.1, 1.8);
  tw = { t: 0, pd, cam: true, y0: yaw, y1, p0: pit, p1, z0: zoom, z1, r0: restZ, r1, m0: markT };
  const swap = subMove && subMove.fresh && subMove.plan === 'swap' ? subMove : null;
  if (subMove && subMove.fresh) subMove.tw = tw;   // the subgenre row started moving in this same breath: let it keep step with the sphere
  sel.forEach(s => { if (s.la && s.la.fresh) { s.la.tw = tw; if (swap && swap.want === s.f) s.la.half = 'second'; } });
  leaving.forEach(L => { if (L.la.fresh) { L.la.tw = tw; if (swap && swap.prev === L.f) L.la.half = 'first'; } });
}
// After a change: turn to the selected song, or to the latest pick; with nothing selected, stay put and go back to the resting zoom.
function reframe() { if (active >= 0) { go(active, null); return; } if (!sel.length) { go(null, lv(0)); return; } const s = sel[sel.length - 1]; if (s.tag != null) { go(N + s.tag, null); return; }
  const c = [0, 0, 0]; SONGS.forEach((x, i) => { if (inFam[i].has(s.f)) { c[0] += x.p[0]; c[1] += x.p[1]; c[2] += x.p[2]; } }); const L = Math.hypot(c[0], c[1], c[2]) || 1; go([c[0] / L, c[1] / L, c[2] / L], null, 0.45); }   // a whole genre: turn the side its songs are on toward you
// Pick a family (tag null) or one of its tags. A family that is already picked whole is removed; one narrowed to a tag
// widens back to the whole family. A picked tag clicked again also widens back; a different tag replaces it.
// Lines of a pick that was just removed untrace instead of vanishing.
let leaving = [];
const lineMove = (from, to) => ({ from, to, c: 0, tw: null, fresh: true, dur: 1.1, half: 'full' });
let lastTw = null, lastC = 0;   // the sphere's move and how far along it is, as of this frame
function stepLines(dt) { const adv = a => { a.fresh = false; if (a.tw && a.tw === lastTw) a.c = lastC; else { a.tw = null; a.c = Math.min(1, a.c + dt / a.dur); }
    const u = a.half === 'second' ? clamp(2 * a.c - 1, 0, 1) : a.half === 'first' ? clamp(2 * a.c, 0, 1) : a.c; return a.from + (a.to - a.from) * u; };
  sel.forEach(s => { if (s.la) { s.lp = adv(s.la); if (s.la.c >= 1) s.la = null; } });
  leaving = leaving.filter(L => { L.lp = adv(L.la); return L.la.c < 1 && L.lp > 0; }); }
function retire(s, slot) { if (reduce) return; if (s.lp > 0) leaving.push({ ties: tiesOf(s), slot, f: s.f, lp: s.lp, la: lineMove(s.lp, 0) }); }
function choose(f, tag) { const k = sel.findIndex(s => s.f === f);
  const fresh = from => reduce ? { lp: 1, la: null } : { lp: from, la: lineMove(from, 1) };   // lines draw themselves from here as the move plays out
  if (k < 0) { const pick = { f, tag }, back = leaving.findIndex(L => L.ties === tiesOf(pick)); let at = 0;
    if (back >= 0) { at = leaving[back].lp; leaving.splice(back, 1); }   // picked again mid-untrace: carry on drawing from where the lines are
    Object.assign(pick, fresh(at));
    sel.push(pick); if (sel.length > 1) retire(sel.shift(), 0); }   /* one genre at a time: a new pick takes the place of the one before, whose lines untrace as the new ones draw */
  else if (tag == null) { if (sel[k].tag != null) { sel[k].tag = null; Object.assign(sel[k], fresh(0)); } else { retire(sel[k], k); sel.splice(k, 1); } }
  else { sel[k].tag = sel[k].tag === tag ? null : tag; Object.assign(sel[k], fresh(0)); }
  focus = sel.some(s => s.f === f) ? f : (sel.length ? sel[sel.length - 1].f : null);
  allOpen = false;
  if (active >= 0 && !sel.some(s => matches(active, s))) active = -1;   // a selected song that is not part of what is now picked is let go, along with its lines and card
  render(); reframe(); showPicked(); }
// On a phone the subgenre row scrolls sideways: bring the picked one into view.
function showPicked() { const on = subs.querySelector('[data-on]'); if (!on || subs.scrollWidth <= subs.clientWidth + 1) return; const b = subs.getBoundingClientRect(), o = on.getBoundingClientRect(), l = o.left - b.left + subs.scrollLeft, r = l + o.width;
  if (l < subs.scrollLeft + 8) subs.scrollLeft = Math.max(0, l - 24); else if (r > subs.scrollLeft + subs.clientWidth - 8) subs.scrollLeft = r - subs.clientWidth + 24; }
// Selecting a song (its dot, or its name in the list): the sphere turns to it, and its dot grows. Choosing it again, or tapping empty space, lets it go.
function dropSong() { if (active < 0) return; active = -1; render(); reframe(); }
function focusSong(i) { if (i === active) { dropSong(); return; }   // the selected song, chosen again, is deselected
  grow = 0; active = i; render(); go(i, null); if (reduce) grow = 1;
  pb.scrollTo({ top: 0, behavior: reduce || mqBelow.matches ? 'auto' : 'smooth' }); }   /* the song's card opens at the top of the side menu: go there, wherever in the list the song was picked */

