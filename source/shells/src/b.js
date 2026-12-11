
const canvasFont = '"LT Superior", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif';   // the names on the sphere
// ---- canvas
const cv = $('c'), ctx = cv.getContext('2d'), stage = $('stage');
function colors() { const s = getComputedStyle(document.documentElement); const g = n => s.getPropertyValue(n).trim(); C = { bg: g('--bg'), ink: g('--ink'), muted: g('--muted'), line: g('--line'), pop: g('--pop') }; }
// The wordmark sits bottom left and shrinks while the right menu is open, over the same move as everything else.
function placeMark() { const key = markT.toFixed(4) + '|' + W + '|' + H + '|' + innerWidth; if (key === markKey) return; markKey = key;
  const mk = $('mark'); stage.style.setProperty('--gs', MARK.rest + (MARK.open - MARK.rest) * markT);   // set on the stage: the wordmark sizes from it, and on phones the zoom buttons sit just above the wordmark and come down as it shrinks
  const r = stage.getBoundingClientRect(), m = mk.getBoundingClientRect(), pad = 6; markBox = [m.left - r.left - pad, m.top - r.top - pad, m.width + pad * 2, m.height + pad * 2]; }
function resize() { const r = stage.getBoundingClientRect(); W = Math.max(50, r.width); H = Math.max(50, r.height); dpr = Math.min(3, window.devicePixelRatio || 1);
  const w = Math.round(W * dpr), h = Math.round(H * dpr), sized = cv.width !== w || cv.height !== h; if (sized) { cv.width = w; cv.height = h; }
  markKey = ''; placeMark();
  navBoxes = [...nav.querySelectorAll('.bar, .subs:not([hidden])')].map(el => { const b = el.getBoundingClientRect(); return [b.left - r.left, b.top - r.top, b.width, b.height]; });
  if (sized && last) draw(); }   // the stage changes size on every frame of the panel's slide: redraw at once so an emptied canvas is never shown
new ResizeObserver(resize).observe(stage);

const D = 4.4;   // the camera sits this many sphere-widths back: enough for depth, little enough distortion that the outline stays a circle
let cy_ = 1, sy_ = 0, cp_ = 1, sp_ = 0, PX = 0, PY = 0, PZ = 0, PS = 0, CX = 0, CY = 0, Rpx = 200;
function to(x0, y0, z0) { const x = x0 * cy_ + z0 * sy_, z1 = -x0 * sy_ + z0 * cy_, y = y0 * cp_ - z1 * sp_; PZ = y0 * sp_ + z1 * cp_; const dc = D - PZ; if (dc < 0.2) return false; PS = Rpx * D / dc; PX = CX + x * PS; PY = CY - y * PS; return true; }
const depth = z => clamp(0.5 + z * 0.5, 0, 1);   // 0 at the back of a shell, 1 at the front
// lines are sorted into steps of strength as they are worked out, then each step is drawn in one stroke
const NB = 24, LB = Array.from({ length: NB }, () => []);
function thread(x1, y1, x2, y2, a) { if (a < 0.012) return; LB[Math.min(NB - 1, Math.floor(a * NB))].push(x1, y1, x2, y2); }
function strokeAll(w) { ctx.strokeStyle = C.ink; ctx.lineWidth = w; for (let b = 0; b < NB; b++) { const A = LB[b]; if (!A.length) continue; ctx.globalAlpha = (b + 0.6) / NB; ctx.beginPath(); for (let k = 0; k < A.length; k += 4) { ctx.moveTo(A[k], A[k + 1]); ctx.lineTo(A[k + 2], A[k + 3]); } ctx.stroke(); A.length = 0; } ctx.globalAlpha = 1; }
const SX = new Float32Array(M), SY = new Float32Array(M), SZ = new Float32Array(M), SS = new Float32Array(M), RPX = new Float32Array(M);
const lit = new Uint8Array(M), ord = new Float32Array(M);   // lit: 3 the selected song, 1 a picked genre or subgenre, 2 something connected to those. ord: the order connections are named in, nearest layer first
const LF = new Float32Array(M), LSEEN = new Uint8Array(M);   // how visible each connection's name is right now: names fade in and out, they never pop
let actT = 0;   // how far a song selection has settled in, 0 to 1
let TOPS = -1, TOPW = -1, TOP0 = 0, TOPC = 0, TOPTW = null;   /* the room the menu takes above the sphere, eased. The subgenre row joins and leaves the page in one go, at the start or end of a move; the sphere makes that change of room across the same move, with the same easing, so it never jumps */
let HITS = [], labelHits = [], dim = 0;   // dim: 0 with nothing selected, 1 with something selected; everything that is not part of the selection fades back as it rises

function draw() {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
  cy_ = Math.cos(yaw); sy_ = Math.sin(yaw); cp_ = Math.cos(pit); sp_ = Math.sin(pit);
  dim += ((sel.length > 0 || active >= 0 ? 1 : 0) - dim) * (reduce ? 1 : 1 - Math.exp(-DT * 5)); actT += ((active >= 0 ? 1 : 0) - actT) * (reduce ? 1 : 1 - Math.exp(-DT * 4));
  const navH = nav.offsetHeight, topWant = subMove && subMove.plan === 'out' && navBoxes.length ? navBoxes[0][1] + navBoxes[0][3] : navH;   /* a row that is rolling away no longer counts: head for the room there will be once it has gone */
  if (TOPS < 0 || reduce) { TOPS = TOPW = topWant; TOPTW = null; }
  else { if (Math.abs(topWant - TOPW) > 0.5) { TOPW = topWant; TOP0 = TOPS; TOPTW = tw; TOPC = tw ? io(clamp(tw.t / tw.pd, 0, 1)) : 0; }
    if (TOPTW && TOPTW === tw) TOPS = TOP0 + (TOPW - TOP0) * clamp((io(clamp(tw.t / tw.pd, 0, 1)) - TOPC) / Math.max(0.001, 1 - TOPC), 0, 1);
    else { TOPTW = null; TOPS += (TOPW - TOPS) * (1 - Math.exp(-DT * 6)); if (Math.abs(TOPW - TOPS) < 0.05) TOPS = TOPW; } }
  const top = TOPS, bot = Math.max(34, markBox[3] + 14), any = sel.length > 0 || active >= 0;
  // what is selected, and what belongs to it
  lit.fill(0); const mark = (i, o) => { if (!lit[i]) { lit[i] = 2; ord[i] = o; } else if (lit[i] === 2 && o < ord[i]) ord[i] = o; };
  sel.forEach(s => { lit[nodeOf(s)] = 1; });
  if (active >= 0) { lit[active] = 3; SONGS[active].g.forEach(t => { mark(N + t, 0.1 + CARRIED[t] / 1000); mark(N + NT + tagFam[t], 0.5 + tagFam[t] / 100); }); }   // the selected song's own subgenres are named first, then their genres
  sel.forEach((s, k) => { if (s.tag == null) { FAMS[s.f].tags.forEach(t => mark(N + t, 1 + k + (100 - CARRIED[t]) / 1000)); SONGS.forEach((_, i) => { if (inFam[i].has(s.f)) mark(i, 3 + k + i / 1000); }); }
    else { mark(N + NT + s.f, 1 + k); SONGS.forEach((_, i) => { if (has[i].has(s.tag)) mark(i, 1.1 + k + i / 1000); }); } });
  // coming closer with something selected brings that selection to the middle, so its names have room
  const base = Math.max(60, Math.min(W * 0.43, (H - top - bot) * 0.46));
  const zr = zoom / restZ;   /* how far in you are from the size this depth rests at: names, onward lines and the slide to the middle all go by this */
  { let tx = 0, ty = 0; if (any && zr > 1) { let n = 0, mx = 0, my = 0; for (let i = 0; i < M; i++) if (lit[i]) { const d = DIR[i], r = RAD(i), x0 = d[0] * r, y0 = d[1] * r, z0 = d[2] * r, z1 = -x0 * sy_ + z0 * cy_; mx += x0 * cy_ + z0 * sy_; my += y0 * cp_ - z1 * sp_; n++; } const f = clamp((zr - 1) / 0.7, 0, 1); tx = -mx / n * base * zoom * f; ty = my / n * base * zoom * f; }
    /* at the larger resting size a selected thing turned to the left can land past the edge of a small window: slide the sphere just enough to keep it in view. Turning the sphere by hand lets go of this. */
    { const a = active >= 0 ? active : sel.length && sel[sel.length - 1].tag != null ? N + sel[sel.length - 1].tag : -1;
      if (a >= 0 && keep) { const w = tw && tw.cam ? io(clamp(tw.t / tw.pd, 0, 1)) : 1, ax = SX[a] - OX + tx, ay = SY[a] - OY + ty; tx += (clamp(ax, 48, W - 48) - ax) * w; ty += (clamp(ay, top + 30, H - bot - 30) - ay) * w; } }
    const k = reduce ? 1 : 1 - Math.exp(-DT * 6); OX += (tx - OX) * k; OY += (ty - OY) * k; }
  CX = W / 2 + OX; CY = top + (H - top - bot) / 2 + OY; Rpx = base * zoom;
  // the field
  ctx.fillStyle = C.ink; for (const d of DEEP) { if (!to(d[0], d[1], d[2]) || PX < -2 || PX > W + 2 || PY < -2 || PY > H + 2) continue; const dc = D - PZ, s = clamp(d[3] * (0.5 + 2.4 / dc), 0.45, 2.2); ctx.globalAlpha = d[4] * clamp(3.4 / dc, 0.18, 0.7); ctx.fillRect(PX - s / 2, PY - s / 2, s, s); }
  // the outline of each shell
  ctx.strokeStyle = C.ink; for (const r of [1, R_TAG, R_FAM]) { ctx.lineWidth = r > 0.99 ? 0.8 : 0.6; ctx.globalAlpha = (r > 0.99 ? 0.42 : 0.26) * (1 - 0.18 * dim); ctx.beginPath(); ctx.arc(CX, CY, Rpx * D * r / Math.sqrt(D * D - r * r), 0, TAU); ctx.stroke(); }
  ctx.globalAlpha = 1;
  // every point
  for (let i = 0; i < M; i++) { const d = DIR[i], r = RAD(i); to(d[0] * r, d[1] * r, d[2] * r); SX[i] = PX; SY[i] = PY; SZ[i] = PZ; SS[i] = PS; }
  const quiet = 1 - 0.68 * dim;   // with something selected, the resting web drops to about a third of its strength
  // a globe's faint lines on each shell, then the curved web that lives on each one. Lines on the far side are much lighter, so each shell reads as a solid.
  { let x1 = 0, y1 = 0, z1 = 0, ok1 = false; const seg = (x, y, z, k, a, r) => { const ok = to(x, y, z); if (k && ok && ok1) thread(x1, y1, PX, PY, a * (0.1 + 0.9 * Math.pow(depth((z1 + PZ) / 2 / r), 1.6))); x1 = PX; y1 = PY; z1 = PZ; ok1 = ok; };
    for (const r of [1, R_TAG, R_FAM]) for (const c of GRAT) c.forEach((p, k) => seg(p[0] * r, p[1] * r, p[2] * r, k, (r > 0.99 ? 0.2 : 0.14) * (1 - 0.25 * dim), r)); strokeAll(0.5);
    for (const A of ARCS) A.pts.forEach((p, k) => seg(p[0] * A.r, p[1] * A.r, p[2] * A.r, k, 0.88 * A.w * quiet, A.r)); strokeAll(0.8); }
  // a pick's lines run straight from shell to shell, starting one after another from the picked thing outward. A pick with many lines draws each a little lighter.
  const strokeSet = (list, slot, p) => { if (p <= 0) return; const n = list.length; ctx.strokeStyle = C.ink; ctx.lineWidth = 1; ctx.lineCap = 'round'; ctx.globalAlpha = clamp(Math.sqrt(14 / n), 0.3, 1) * (slot ? 0.8 : 1) * (1 - 0.86 * actT); /* once a song is selected, the song owns the lines: a pick's own lines step right back, and its songs stay marked as dark dots */ ctx.beginPath();
    list.forEach(([a, b], k) => { let t = p >= 1 ? 1 : clamp((p - (k / n) * 0.62) / 0.38, 0, 1); if (t <= 0) return; t = 1 - Math.pow(1 - t, 2); ctx.moveTo(SX[a], SY[a]); ctx.lineTo(SX[a] + (SX[b] - SX[a]) * t, SY[a] + (SY[b] - SY[a]) * t); }); ctx.stroke(); ctx.globalAlpha = 1; };
  leaving.forEach(L => strokeSet(L.ties, L.slot, L.lp));
  sel.forEach((s, slot) => strokeSet(tiesOf(s), slot, reduce ? 1 : s.lp));
  // the selected song's own lines: in to each subgenre it carries, and on to that subgenre's genre
  const e = grow * grow * (3 - 2 * grow);
  if (active >= 0) { const e1 = clamp(e * 2, 0, 1), e2 = clamp(e * 2 - 1, 0, 1), a = active, onward = clamp((zr - 1.25) / 0.4, 0, 1); /* the onward lines, subgenre to genre, come in as you zoom, the way names do */ ctx.strokeStyle = C.ink; ctx.lineWidth = 1; ctx.lineCap = 'round';
    ctx.globalAlpha = 1; ctx.beginPath(); SONGS[a].g.forEach(t => { const b = N + t; ctx.moveTo(SX[a], SY[a]); ctx.lineTo(SX[a] + (SX[b] - SX[a]) * e1, SY[a] + (SY[b] - SY[a]) * e1); }); ctx.stroke();
    if (e2 > 0 && onward > 0.01) { ctx.globalAlpha = onward; ctx.beginPath(); SONGS[a].g.forEach(t => { const b = N + t, c = N + NT + tagFam[t]; ctx.moveTo(SX[b], SY[b]); ctx.lineTo(SX[b] + (SX[c] - SX[b]) * e2, SY[b] + (SY[c] - SY[b]) * e2); }); ctx.stroke(); } ctx.globalAlpha = 1; }
  // points, far to near
  const order = []; for (let i = 0; i < M; i++) order.push(i); order.sort((a, b) => SZ[a] - SZ[b]); HITS = []; const labels = [], conn = [];
  for (const i of order) { const dep = 0.3 + 0.7 * depth(SZ[i] / RAD(i)), k = SS[i] / Rpx, on = lit[i], zs = Math.sqrt(zoom);
    let r, a;
    if (i < N) { r = 3.1 * k * zs; a = dep; } else if (i < N + NT) { r = (1.3 + Math.sqrt(CARRIED[i - N]) * 0.55) * k * zs; a = dep; } else { r = 5.5 * k * zs; a = 0.5 + 0.5 * dep; }
    if (!on) a *= 1 - 0.71 * dim;
    if (on === 3) r *= 1 + 0.7 * e; else if (on === 1) r = Math.max(r * 1.25, 4.2);
    ctx.globalAlpha = on ? 1 : a; ctx.beginPath(); ctx.arc(SX[i], SY[i], r, 0, TAU); ctx.fillStyle = on === 3 || on === 1 ? C.pop : C.ink; ctx.fill();
    if (on === 3 || on === 1) { ctx.strokeStyle = C.ink; ctx.lineWidth = 1.2; ctx.stroke(); }
    if (on === 3) { ctx.beginPath(); ctx.arc(SX[i], SY[i], r + 5, 0, TAU); ctx.stroke(); }
    RPX[i] = r; HITS.push([SX[i], SY[i], Math.max(r + 5, 11), i, SZ[i]]);
    if (on === 3) labels.push([SONGS[i].t + ' - ' + SONGS[i].a, SX[i], SY[i], r + 9, 2, 1, -1, true, i, i]);
    else if (on === 1) labels.push([i < N + NT ? nice(TAGS[i - N]) : FAMS[i - N - NT].name, SX[i], SY[i], r + 7, 2, 1, -1, true, -1, i]);
    else if (i === hover || i === rowHover) labels.push([i < N ? SONGS[i].t + ' - ' + SONGS[i].a : i < N + NT ? nice(TAGS[i - N]) : FAMS[i - N - NT].name, SX[i], SY[i], r + 8, 2, 1, -1, true, i < N ? i : -1]);
    else if (on) conn.push(i); }
  ctx.globalAlpha = 1;
  // a ring round whatever is under the pointer or hovered in the list
  [rowHover, hover].forEach(i => { if (i < 0 || lit[i] === 3) return; ctx.beginPath(); ctx.arc(SX[i], SY[i], RPX[i] + 4.5, 0, TAU); ctx.strokeStyle = C.ink; ctx.lineWidth = 1.2; ctx.stroke(); });
  // Names come in with zoom. At the widest, only what is selected is named. Coming closer names its connections, nearest layer first, until all of them show.
  { const tz = clamp((zr - 1.08) / 0.95, 0, 1), cap = Math.ceil(tz * conn.length - 1e-6); conn.sort((a, b) => ord[a] - ord[b]); conn.forEach((i, k) => labels.push([nameOf(i), SX[i], SY[i], RPX[i] + 6, 1, 1, i, k < cap, i < N ? i : -1])); }
  const rank = k => k === 2 ? 3 : k; labels.sort((a, b) => rank(b[4]) - rank(a[4]));
  const boxes = [[0, 0, W, navH + 4], markBox], kf = reduce ? 1 : 1 - Math.exp(-DT * 7); LSEEN.fill(0); labelHits = []; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.lineJoin = 'round';
  const leaving_ = node => { const out = []; if (node === active) SONGS[active].g.forEach(t => out.push(N + t)); sel.forEach(s => { if (nodeOf(s) === node) tiesOf(s).forEach(([a, b]) => { if (a === node) out.push(b); }); else if (s.tag != null && node === N + NT + s.f) out.push(N + s.tag); }); return out.map(j => Math.atan2(SY[j] - SY[node], SX[j] - SX[node])); };
  const gap = (a, b) => { const d = Math.abs(a - b) % TAU; return d > Math.PI ? TAU - d : d; };
  for (const [raw, x, y, off, kind, al, fid, want, song, node] of labels) { const txt = raw.length > 58 ? raw.slice(0, 57) + '…' : raw, size = kind === 2 ? 14 : 11; ctx.font = '600 ' + size + 'px ' + canvasFont; const w = ctx.measureText(txt).width;
    const hitAny = c => boxes.some(o => c[0] < o[0] + o[2] && c[0] + c[2] > o[0] && c[1] < o[1] + o[3] && c[1] + c[3] > o[1]), boxAt = (x0, y0) => [clamp(x0, 6, Math.max(6, W - w - 6)) - 4, y0 - size * 0.75, w + 8, size * 1.5];
    const sideR = [x + off, y], sideL = [x - off - w, y], outward = kind === 2 && x < CX ? [sideL, sideR] : [sideR, sideL];   // a selected name goes on the side of its dot that faces away from the centre, clear of its own lines
    let tries = [...outward, [x - w / 2, y + off + size], [x - w / 2, y - off - size]];
    if (kind === 2 && node != null && node >= 0) { /* a selected name goes on the side of its dot with the most room between the lines leaving it */ const ang = leaving_(node); if (ang.length) { const room = d => Math.min(...ang.map(a => gap(a, d))); tries = [[sideR, 0], [sideL, Math.PI], [[x - w / 2, y + off + size], Math.PI / 2], [[x - w / 2, y - off - size], -Math.PI / 2]].sort((p, q) => room(q[1]) - room(p[1])).map(p => p[0]); } }
    let b = null; if (kind !== 1 || want) for (const [tx, ty] of tries) { const c = boxAt(tx, ty); if ((tx > x && tx + w > W - 4) || (tx + w < x && tx < 4)) continue; if (!hitAny(c)) { b = c; break; } }
    let show = 1; if (kind === 1) { LSEEN[fid] = 1; LF[fid] += ((b ? 1 : 0) - LF[fid]) * kf; show = LF[fid]; if (show < 0.03) continue; if (b) boxes.push(b); else b = boxAt(tries[0][0], tries[0][1]); }
    else { if (!b) b = boxAt(tries[0][0], tries[0][1]); boxes.push(b); }
    if (song >= 0 && show > 0.5) labelHits.push([song, b]);
    const x0 = b[0] + 4, y0 = b[1] + size * 0.75; ctx.globalAlpha = show; ctx.strokeStyle = C.bg; ctx.lineWidth = kind === 2 ? 4.5 : 3.5; ctx.strokeText(txt, x0, y0 + 0.5); ctx.fillStyle = C.ink; ctx.fillText(txt, x0, y0 + 0.5); }
  for (let i = 0; i < M; i++) if (!LSEEN[i] && LF[i] > 0) LF[i] = LF[i] < 0.02 ? 0 : LF[i] * (1 - kf);
  ctx.globalAlpha = 1;
  // Thin the sphere, with a soft edge, where it passes behind the menu.
  ctx.save(); ctx.globalCompositeOperation = 'destination-out'; ctx.fillStyle = '#000'; ctx.shadowColor = '#000';
  ctx.shadowBlur = 12 * dpr; ctx.globalAlpha = 0.6; navBoxes.forEach(b => ctx.fillRect(b[0], b[1], b[2], b[3]));
  ctx.restore();
}

// ---- pointer: drag to turn, scroll or pinch to come closer. Tap a song to select it; tap a subgenre or a genre to pick it (the same as picking it in the menu); tap empty space to let a song go.
function hit(e) { const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = -1, bz = -9;
  for (const [hx, hy, hr, i, z] of HITS) if (Math.hypot(hx - x, hy - y) <= hr && z > bz) { bz = z; best = i; }
  if (best < 0) for (const [i, b] of labelHits) if (x >= b[0] && x <= b[0] + b[2] && y >= b[1] && y <= b[1] + b[3]) { best = i; break; }
  return best; }
let drag = null; const ptr = new Map();
const pinchDist = () => { const a = [...ptr.values()]; return Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]); };
const freeCam = () => { if (tw) tw.cam = false; nudge = null; };
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); ptr.set(e.pointerId, [e.clientX, e.clientY]); drag = { x: e.clientX, y: e.clientY, yaw, pit, moved: ptr.size > 1, pinch: ptr.size === 2 ? pinchDist() : 0, z0: zoom }; cv.classList.add('grabbing'); });
cv.addEventListener('pointermove', e => { if (ptr.has(e.pointerId)) ptr.set(e.pointerId, [e.clientX, e.clientY]);
  if (drag && ptr.size === 2 && drag.pinch) { freeCam(); zoom = clamp(drag.z0 * pinchDist() / drag.pinch, ZMIN, zmax()); drag.moved = true; return; }
  if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 6) drag.moved = true; if (drag.moved && !drag.pinch) { freeCam(); keep = false; yaw = drag.yaw + dx * 0.0065; pit = clamp(drag.pit + dy * 0.0055, -1.4, 1.4); hover = -1; } return; }
  if (e.pointerType === 'mouse') { hover = hit(e); cv.classList.toggle('point', hover >= 0); } });
cv.addEventListener('pointerup', e => { ptr.delete(e.pointerId); if (!drag) return; const was = drag; if (ptr.size) return; drag = null; cv.classList.remove('grabbing');
  if (!was.moved) { const i = hit(e); if (i < 0) dropSong(); else if (i < N) focusSong(i); else if (i < N + NT) choose(tagFam[i - N], i - N); else choose(i - N - NT, null); } });
cv.addEventListener('pointercancel', e => { ptr.delete(e.pointerId); drag = null; cv.classList.remove('grabbing'); });
cv.addEventListener('pointerleave', () => { if (!drag) { hover = -1; cv.classList.remove('point'); } });
cv.addEventListener('wheel', e => { e.preventDefault(); freeCam(); zoom = clamp(zoom * Math.exp(-e.deltaY * 0.0012), ZMIN, zmax()); }, { passive: false });
$('in').addEventListener('click', () => { if (tw) tw.cam = false; nudge = clamp((nudge || zoom) * 1.4, ZMIN, zmax()); });
$('out').addEventListener('click', () => { if (tw) tw.cam = false; nudge = clamp((nudge || zoom) / 1.4, ZMIN, zmax()); });

let last = 0;
function frame(ts) { const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; DT = dt;
  if (active >= 0 && grow < 1) grow = Math.min(1, grow + dt / 1.2);
  if (tw) { tw.t += dt; const c = io(clamp(tw.t / tw.pd, 0, 1));
    if (tw.cam) { yaw = tw.y0 + (tw.y1 - tw.y0) * c; pit = tw.p0 + (tw.p1 - tw.p0) * c; zoom = Math.exp(Math.log(tw.z0) + (Math.log(tw.z1) - Math.log(tw.z0)) * c); }
    restZ = Math.exp(Math.log(tw.r0) + (Math.log(tw.r1) - Math.log(tw.r0)) * c);
    markT = tw.m0 + ((panelOpen ? 1 : 0) - tw.m0) * c; if (subMove && subMove.tw === tw) subMove.p = c; lastTw = tw; lastC = c;   // the side menu, wordmark, subgenre row and lines make their change over the same stretch, with the same easing
    if (tw.t >= tw.pd) tw = null; }
  else { const k = reduce ? 1 : 1 - Math.exp(-dt * 8), mg = panelOpen ? 1 : 0; markT = Math.abs(mg - markT) < 0.001 ? mg : markT + (mg - markT) * k; }
  if (nudge) { const k = reduce ? 1 : 1 - Math.exp(-dt * 6); zoom = Math.exp(Math.log(zoom) + (Math.log(nudge) - Math.log(zoom)) * k); if (Math.abs(Math.log(nudge / zoom)) < 0.003) { zoom = nudge; nudge = null; } }
  // drift: a slow turn at rest, none while something is hovered, picked or moving
  if (!reduce && !drag && !tw && hover < 0 && rowHover < 0 && active < 0 && !sel.length) { idle += dt; if (idle > 0.6) yaw += dt * 0.07; } else idle = 0;
  stepSubs(dt); stepLines(dt); placePanel(); placeMark(); draw(); requestAnimationFrame(frame); }
colors(); resize(); render(); requestAnimationFrame(frame);
window.addEventListener('resize', renderBar);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { renderBar(); resize(); });   // measure the bar again once its own font is in
window.__g = { choose, focusSong, dropSong, skip: () => { if (tw) tw.t = tw.pd; }, clear: () => { sel.length = 0; active = -1; }, tagFam: t => tagFam[t], big: () => TAGS.map((t, k) => [k, SONGS.filter((s, i) => has[i].has(k)).length]).filter(x => x[1] >= 2).sort((a, b) => b[1] - a[1]).map(x => x[0]),
  seen: t => { const top = nav.offsetHeight; let n = 0, o = 0; SONGS.forEach((s, i) => { if (has[i].has(t)) { n++; if (SX[i] < 12 || SX[i] > W - 12 || SY[i] < top + 6 || SY[i] > H - 12) o++; } }); return [n, o, TAGS[t], +zoom.toFixed(2), Math.round(SX[N + t]), Math.round(SY[N + t])]; }, zoom: z => { zoom = z; }, find: name => SONGS.findIndex(s => s.t === name), tag: name => TAGS.indexOf(name), fam: name => FAMS.findIndex(f => f.name === name), screen: i => [Math.round(SX[i]), Math.round(SY[i])], N, NT,
  geo: () => [+CX.toFixed(1), +CY.toFixed(1), +Rpx.toFixed(1), +OX.toFixed(1), +OY.toFixed(1), nav.offsetHeight, +markT.toFixed(3), +zoom.toFixed(3), +yaw.toFixed(3), +pit.toFixed(3), W],
  state: () => ({ zoom: +zoom.toFixed(3), yaw: +yaw.toFixed(2), tw: !!tw, markT: +markT.toFixed(3), active, sel: JSON.stringify(sel.map(s => ({ f: s.f, tag: s.tag, lines: +s.lp.toFixed(3) }))), leaving: leaving.map(L => +L.lp.toFixed(3)), names: [...LF].filter(v => v > 0.5).length }) };
})();
