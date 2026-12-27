// City dioramas: an isometric city block with the city's landmarks, its local time and its weather.
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FULL = { maxWidth: "infinity", maxHeight: "infinity" }, LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const DAY = 86400000, HOUR = 3600000;

// ---- Isometric pen. The slab is 10 x 10 units, z goes up. The canvas is CW x CH units.
const CW = 17.4, CH = 15.4, TOP = 3.7, r4 = v => Math.round(v * 1e4) / 1e4;
const at = (x, y, z = 0) => [r4(((x - y) * 0.866 + 8.7) / CW), r4((TOP + (x + y) / 2 - z) / CH)];
const flat = z => (a, b) => at(a, b, z), left = y => (a, b) => at(a, y, b), right = x => (a, b) => at(x, a, b);
const quad = (f, a, b, c, d) => [f(a, b), f(c, b), f(c, d), f(a, d)];
const poly = pts => [...pts.map((q, i) => [i ? "L" : "M", ...q]), ["Z"]];
const pen = night => {
  const out = [];
  const tone = (hex, k = 1) => { const n = parseInt(hex.slice(1), 16), rgb = [n >> 16, (n >> 8) & 255, n & 255], grey = rgb[0] * 0.3 + rgb[1] * 0.59 + rgb[2] * 0.11, cool = Math.max(0, 1 - k);   // richer color, and a shade that turns to violet
    const v = rgb.map((c, i) => Math.max(0, Math.min(255, Math.round((grey + (c - grey) * 1.12) * (k + cool * [0.12, -0.08, 0.42][i]) * (night ? [0.52, 0.54, 0.86][i] : 1)))));
    return "#" + v.map(c => c.toString(16).padStart(2, "0")).join("").toUpperCase(); };
  const raw = (fill, d) => { const last = out[out.length - 1]; if (last && last.fill === fill && last.d.length + d.length < 196) last.d.push(...d); else out.push({ fill, d: [...d] }); };
  const add = (c, k, ...polys) => polys.forEach(q => raw(tone(c, k), poly(q)));
  const lit = night ? "#FFD777" : null;
  const g = {
    out, add, raw, tone, bloom: "#FF8FB8",
    patch: (x, y, x2, y2, c, z = 0) => add(c, 1, quad(flat(z), x, y, x2, y2)),
    disc: (x, y, r, c, z = 0, k = 1) => add(c, k, Array.from({ length: 18 }, (_, i) => at(x + r * Math.cos(i * Math.PI / 9), y + r * Math.sin(i * Math.PI / 9), z))),
    box: (x, y, w, d, h, c, z = 0, roof = c) => { if (!z && h >= 0.9) { const l = Math.min(0.6, h * 0.3, x - (x > 5.8 ? 5.8 : 0)), e = Math.min(l * 0.45, (y < 4.4 ? 4.4 : 10) - y - d); if (l > 0.05) raw(tone(GREY, 0.8), poly([at(x, y), at(x - l, y + e), at(x - l, y + d + e), at(x + w - l, y + d + e), at(x + w, y + d), at(x, y + d)])); } add(c, 0.74, quad(left(y + d), x, z, x + w, z + h)); add(c, 0.9, quad(right(x + w), y, z, y + d, z + h)); add(roof, 1.04, quad(flat(z + h), x, y, x + w, y + d)); },
    // n floors of m windows on both visible faces
    win: (x, y, w, d, h, n, m, z = 0, c = "#2F78B8") => { const pw = [], fh = h / n; for (const [f, s, len] of [[left(y + d), x, w], [right(x + w), y, d]]) for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) pw.push(quad(f, s + len * (j + 0.22) / m, z + fh * (i + 0.28), s + len * (j + 0.78) / m, z + fh * (i + 0.76))); pw.forEach(q => raw(lit ?? tone(c), poly(q))); },
    // a square tower that widens or narrows: half width a at z, b at z2
    taper: (x, y, a, b, z, z2, c) => { add(c, 0.74, [at(x - a, y + a, z), at(x + a, y + a, z), at(x + b, y + b, z2), at(x - b, y + b, z2)]); add(c, 0.94, [at(x + a, y - a, z), at(x + a, y + a, z), at(x + b, y + b, z2), at(x + b, y - b, z2)]); if (b > 0.05) add(c, 1.06, quad(flat(z2), x - b, y - b, x + b, y + b)); },
    gable: (x, y, w, d, z, rise, c, wall) => { const m = x + w / 2; add(c, 0.8, [at(x, y, z), at(m, y, z + rise), at(m, y + d, z + rise), at(x, y + d, z)]); add(c, 1.05, [at(x + w, y, z), at(m, y, z + rise), at(m, y + d, z + rise), at(x + w, y + d, z)]); add(wall, 0.76, [at(x, y + d, z), at(m, y + d, z + rise), at(x + w, y + d, z)]); },
    pole: (x, y, r, h, c, z = 0) => { const [cx, a] = at(x, y, z), b = at(x, y, z + h)[1], e = r * 1.22 / CW; [[0, 0.76], [e, 0.98]].forEach(([s, k]) => add(c, k, [[r4(cx - e + s), a], [r4(cx + s), a], [r4(cx + s), b], [r4(cx - e + s), b]])); },
    balls: (list, c, k = 1) => raw(tone(c, k), list.flatMap(([x, y, r, z = 0]) => { const [cx, cy] = at(x, y, z); return [["M", r4(cx + r / CW), cy], ["A", cx, cy, r4(r / CH), 0, 360], ["Z"]]; })),
    trees: (list, c = "#35B04E", all = true) => { list.sort((a, b) => a[0] + a[1] - b[0] - b[1]);
      if (all && list.length > 2) { g.trees(list.filter((_, i) => i % 3 !== 1), c, false); g.trees(list.filter((_, i) => i % 3 === 1), g.bloom, false); return; }   // each third tree is in bloom
      g.balls(list.map(([x, y, r = 0.42]) => [x, y, r, r]), c, 0.72); g.balls(list.map(([x, y, r = 0.42]) => [x, y, r * 0.74, r * 1.24]), c, 1); g.balls(list.map(([x, y, r = 0.42]) => [x + 0.06, y - 0.06, r * 0.4, r * 1.5]), c, 1.25); },
    cars: list => list.forEach(([x, y, along, c]) => { const [w, d] = along ? [0.62, 0.32] : [0.32, 0.62]; g.box(x, y, w, d, 0.16, c, 0.05); g.box(x + w * 0.2, y + d * 0.2, w * 0.6, d * 0.6, 0.12, "#27365C", 0.21, c); }),
    people: list => ["#E8433F", "#2C6BE0", "#F5B21A"].forEach((c, k) => g.balls(list.filter((_, i) => i % 3 === k).map(([x, y]) => [x, y, 0.085, 0.1]), c)),
    flowers: list => ["#FF4F7B", "#FFD23F", "#A45BE8"].forEach((c, k) => g.balls(list.filter((_, i) => i % 3 === k).map(([x, y]) => [x, y, 0.1, 0.08]), c)),
    pool: (x, y, r) => { g.disc(x, y, r + 0.14, "#FFF3D6"); g.disc(x, y, r, "#35C4EA"); },
  };
  return g;
};
const YELLOW = "#FFC414", WHITE = "#F1F1EC", GRASS = "#8FD14F", GREY = "#F0E0C2", BRICK = "#EA5338";
const slab = g => {
  g.add("#E0995C", 0.78, quad(left(10), 0, -1.55, 10, 0)); g.add("#E0995C", 1, quad(right(10), 0, -1.55, 10, 0));
  const jag = [...Array(11)].map((_, i) => [i, -0.95 - [0, 0.16, 0.05, 0.22, 0.1, 0.2, 0, 0.14, 0.24, 0.06, 0.12][i]]);
  g.add("#B25C45", 0.78, [...jag.map(q => left(10)(...q)), left(10)(10, -1.55), left(10)(0, -1.55)]); g.add("#B25C45", 1, [...jag.map(q => right(10)(...q)), right(10)(10, -1.55), right(10)(0, -1.55)]);
  g.add("#4FA544", 0.8, quad(left(10), 0, -0.22, 10, 0)); g.add("#4FA544", 1, quad(right(10), 0, -0.22, 10, 0));
  g.patch(0, 0, 10, 10, GREY);
  g.patch(4.4, 0, 5.8, 10, "#5C6796"); g.patch(0, 4.4, 10, 5.8, "#5C6796");
  const f = flat(0), dash = [];
  for (const v of [0.3, 1.3, 2.3, 6.8, 7.8, 8.8]) dash.push(quad(f, v, 5.06, v + 0.55, 5.14), quad(f, 5.06, v, 5.14, v + 0.55));
  for (let i = 0; i < 5; i++) { const s = 4.5 + i * 0.26; dash.push(quad(f, 3.75, s, 4.25, s + 0.13), quad(f, 5.95, s, 6.45, s + 0.13), quad(f, s, 3.75, s + 0.13, 4.25), quad(f, s, 5.95, s + 0.13, 6.45)); }
  g.add("#FFFFFF", 1, ...dash);
  g.cars([[0.9, 4.6, 1, "#3D8BFF"], [2.6, 5.3, 1, YELLOW], [4.6, 1.2, 0, "#1FB5A8"], [5.3, 2.7, 0, YELLOW], [7.3, 4.6, 1, YELLOW], [8.6, 5.3, 1, "#EE3E3A"], [5.3, 7.2, 0, "#FF7FA8"], [4.6, 8.6, 0, YELLOW]]);
};
const houses = (g, list) => list.forEach(([x, y, w, d, h, wall, roof]) => { g.box(x, y, w, d, h, wall); g.win(x, y, w, d, h, Math.max(2, Math.round(h / 0.55)), 2, 0, "#2F6FA8"); g.gable(x - 0.05, y - 0.05, w + 0.1, d + 0.1, h, 0.32, roof, wall); });
const stalls = (g, x, y, n, colors) => { for (let i = 0; i < n; i++) { g.box(x + i * 0.72, y, 0.5, 0.42, 0.28, "#C07A42"); g.taper(x + i * 0.72 + 0.25, y + 0.21, 0.34, 0.1, 0.28, 0.5, colors[i % colors.length]); } };
const pond = (g, x, y, r) => { g.patch(5.8, 5.8, 10, 10, GRASS); g.disc(x, y, r + 0.14, "#FFE7AE"); g.disc(x, y, r, "#1FA9D6"); g.disc(x - 0.2, y - 0.25, r * 0.6, "#5AD0EC"); };
const pavilion = (g, x, y, roof) => { g.disc(x, y, 0.62, "#E6E3DA", 0.14); [[-0.32, -0.32], [0.32, -0.32], [-0.32, 0.32], [0.32, 0.32]].forEach(([a, b]) => g.pole(x + a, y + b, 0.05, 0.7, "#E03A2A", 0.14)); g.taper(x, y, 0.68, 0.24, 0.8, 1.1, roof); g.taper(x, y, 0.36, 0.02, 1.1, 1.6, roof); };

const SCENES = {
  taichung(g) {
    g.bloom = "#FF9CC2";
    // Back: the tent-shaped chapel on its green hill
    g.patch(0, 0, 4.4, 4.4, GRASS); g.disc(2.2, 2.2, 1.95, "#6CBF43", 0.15); g.disc(2.1, 2.1, 1.5, "#A8E05A", 0.4);
    g.trees([[0.5, 0.6], [0.4, 1.7], [1.7, 0.4], [0.5, 2.8], [3.1, 0.5], [3.9, 0.7]]);
    const cx = 2.1, y1 = 1.1, y2 = 3.1, z = 0.4, prof = [[1.05, 0], [0.62, 0.8], [0.3, 1.7], [0.08, 2.7]], S = "#FFD27A";
    prof.slice(0, 3).forEach(([a, h], i) => { const [b, k] = prof[i + 1]; g.add(S, 1 + i * 0.03, [at(cx + a, y1, z + h), at(cx + a, y2, z + h), at(cx + b, y2, z + k), at(cx + b, y1, z + k)]); });
    const cells = []; prof.slice(0, 3).forEach(([a, h], i) => { const [b, k] = prof[i + 1]; for (let r = 0; r < 2; r++) for (let j = 0; j < 6; j++) { const m = t => [a + (b - a) * t, z + h + (k - h) * t], [p, q] = m(r / 2 + 0.1), [s, u] = m(r / 2 + 0.42), v = y1 + (j + 0.2) / 3, w = v + 0.2; cells.push([at(cx + p, v, q), at(cx + p, w, q), at(cx + s, w, u), at(cx + s, v, u)]); } });
    g.add("#D98A3A", 1, ...cells);
    g.add(S, 0.82, [...prof.map(([a, h]) => at(cx - a, y2, z + h)), ...[...prof].reverse().map(([a, h]) => at(cx + a, y2, z + h))]);
    g.raw(g.tone("#2FA8C9", 1) , poly([...prof.map(([a, h]) => at(cx - a * 0.72, y2, z + h * 0.88)), ...[...prof].reverse().map(([a, h]) => at(cx + a * 0.72, y2, z + h * 0.88))]));
    g.trees([[0.8, 3.7], [1.7, 4], [3.5, 3.7], [3.9, 2.6], [3.8, 1.7, 0.34], [2.7, 4, 0.3]]);
    // Left: the opera house with its curved walls
    g.patch(0, 5.8, 4.4, 10, "#FBEBD0"); g.trees([[0.35, 6.2], [0.3, 7.1], [0.3, 8.1]]);
    const O = "#FFF6E8"; g.box(0.7, 6.1, 2.5, 2.7, 1.9, O);
    g.disc(1.6, 7, 0.52, "#E8CFA8", 1.9); g.disc(1.66, 7.06, 0.4, "#35C4EA", 1.9); g.disc(2.5, 8.05, 0.34, "#E8CFA8", 1.9); g.disc(2.54, 8.09, 0.25, "#35C4EA", 1.9); g.disc(2.55, 6.6, 0.24, "#FFC414", 1.9);
    const vase = (f, a, b) => { const m = (a + b) / 2, h = (b - a) / 2, q = (u, v) => f(m + u * h, v); return [["M", ...q(-1, 0)], ["Q", ...q(-1, 0.55), ...q(-0.45, 0.9)], ["Q", ...q(-0.9, 1.3), ...q(-0.8, 1.75)], ["L", ...q(0.8, 1.75)], ["Q", ...q(0.9, 1.3), ...q(0.45, 0.9)], ["Q", ...q(1, 0.55), ...q(1, 0)], ["Z"]]; };
    const glass = g.out.night ? "#FFD777" : g.tone("#1F93D1");
    [[left(8.8), 0.85, 1.55], [left(8.8), 1.65, 2.35], [left(8.8), 2.45, 3.05], [right(3.2), 6.25, 7], [right(3.2), 7.1, 7.85], [right(3.2), 7.95, 8.65]].forEach(([f, a, b]) => g.raw(glass, vase(f, a, b)));
    g.pool(3.8, 7.4, 0.36); g.pool(2, 9.4, 0.4); g.people([[3.6, 8.5], [3.9, 8.8], [3.3, 9.2], [2.9, 9.5], [4, 6.4], [3.5, 9.6], [1.1, 9.3], [3.8, 9.3]]); g.trees([[0.4, 9.5, 0.34], [0.9, 9.7, 0.3]]);
    // Right: two towers, a night market, a row of old shop houses
    g.box(6.3, 0.4, 1.3, 1.3, 3.7, "#FF9C78"); g.win(6.3, 0.4, 1.3, 1.3, 3.7, 8, 3); g.box(6.7, 0.8, 0.5, 0.5, 0.35, "#FF9C78", 3.7);
    g.box(8.4, 0.4, 1.3, 1.3, 3, "#8FD8F2"); g.win(8.4, 0.4, 1.3, 1.3, 3, 7, 3); g.box(8.8, 0.8, 0.5, 0.5, 0.3, "#8FD8F2", 3);
    stalls(g, 6.1, 2.15, 5, ["#FF8A1F", "#F0403A", "#FFC72E"]);
    houses(g, [[6, 3, 0.9, 1.1, 1.2, "#FFD866", "#F0503C"], [7, 3, 0.9, 1.1, 1, "#8DE3CB", "#18A999"], [8, 3, 0.9, 1.1, 1.25, "#FF9FB6", "#D8395F"], [9, 3, 0.85, 1.1, 0.95, "#B9C4FF", "#5A6BE6"]]);
    // Front: the lake pavilion of the park
    pond(g, 7.9, 7.9, 1.6); g.trees([[6.2, 6.3], [7.1, 6.1, 0.36], [6.1, 7.3]]);
    g.add("#FFF1D2", 1, quad(flat(0.14), 6.3, 7.8, 9.5, 8)); g.add("#FFF1D2", 0.76, quad(left(8), 6.3, -0.02, 9.5, 0.14)); pavilion(g, 7.9, 7.9, "#F2432F");
    g.flowers([[6, 8.4], [6.15, 8.7], [6.05, 9], [8.1, 9.8], [9.2, 9.8], [9.8, 9.8], [9.75, 7.7], [9.8, 8], [8.4, 6], [8.8, 6.05], [9.1, 5.98]]); g.trees([[9.6, 6.3], [9.7, 7.1, 0.36], [6.3, 9.6], [7.2, 9.75, 0.36], [9.6, 9.4], [8.7, 9.75, 0.32], [9.75, 8.6, 0.3]]);
  },
  taipei(g) {
    g.bloom = "#FF7FB0";
    // Back: the tall bamboo-like tower
    g.patch(0, 0, 4.4, 4.4, "#FBEBD0"); g.trees([[0.5, 0.5], [0.5, 1.5], [1.5, 0.5], [0.5, 2.6], [2.7, 0.5], [3.8, 0.6]]);
    const T = "#1FC7A6"; g.box(0.9, 2.5, 1.6, 1.2, 0.8, "#FFD08A"); g.win(0.9, 2.5, 1.6, 1.2, 0.8, 2, 4); g.taper(2.8, 1.8, 0.78, 0.6, 0, 1.2, T);
    for (let i = 0; i < 8; i++) { const z = 1.2 + i * 0.42; g.taper(2.8, 1.8, 0.46, 0.6, z, z + 0.42, T); }
    const lines = []; for (let i = 0; i < 8; i++) for (const f of [0.12, 0.25]) { const z = 1.2 + i * 0.42 + f, a = 0.46 + f / 3; lines.push([at(2.8 - a, 1.8 + a, z), at(2.8 + a, 1.8 + a, z), at(2.8 + a, 1.8 + a, z + 0.05), at(2.8 - a, 1.8 + a, z + 0.05)], [at(2.8 + a, 1.8 - a, z), at(2.8 + a, 1.8 + a, z), at(2.8 + a, 1.8 + a, z + 0.05), at(2.8 + a, 1.8 - a, z + 0.05)]); }
    lines.forEach(q => g.raw(g.out.night ? "#FFD777" : g.tone("#0B7F78"), poly(q)));
    g.taper(2.8, 1.8, 0.36, 0.24, 4.56, 4.9, T); g.pole(2.8, 1.8, 0.06, 0.8, "#FFE08A", 4.9);
    g.trees([[1, 3.9, 0.34], [2, 4, 0.34], [3, 4, 0.34], [3.95, 3.2, 0.34]]);
    // Left: the white memorial hall with its blue roof
    g.patch(0, 5.8, 4.4, 10, "#FBEBD0"); g.patch(0, 9, 2.6, 10, GRASS); g.trees([[0.4, 6.2], [0.4, 7.2], [0.4, 8.2]]);
    g.box(0.9, 6.2, 2.6, 2.6, 0.28, WHITE); g.box(1.15, 6.45, 2.1, 2.1, 0.28, WHITE, 0.28); g.box(1.45, 6.75, 1.5, 1.5, 1.05, WHITE, 0.56);
    g.add("#D6452F", 1, quad(right(2.95), 7.2, 0.56, 7.8, 1.3), quad(left(8.25), 1.9, 0.56, 2.5, 1.3));
    g.taper(2.2, 7.5, 1.05, 0.55, 1.61, 2.1, "#1F62E0"); g.box(1.75, 7.05, 0.9, 0.9, 0.2, WHITE, 2.1); g.taper(2.2, 7.5, 0.7, 0.03, 2.3, 3.15, "#1F62E0");
    g.add("#FF8FA0", 1, ...[0, 1, 2, 3].map(i => quad(flat(0), 3.55 + i * 0.2, 7.1, 3.67 + i * 0.2, 7.9))); g.people([[3.8, 8.5], [4.1, 8.9], [3.4, 9.3], [3, 9.6], [3.9, 6.5], [3.7, 9.6]]); g.trees([[0.5, 9.5, 0.36], [1.3, 9.6, 0.32], [2.1, 9.6, 0.32]]);
    // Right: apartments over the lanes and a night market
    g.box(6.2, 0.4, 1.2, 1.4, 2.6, "#FFA65C"); g.win(6.2, 0.4, 1.2, 1.4, 2.6, 6, 3); g.box(7.7, 0.4, 1, 1.2, 1.9, "#FFE27A"); g.win(7.7, 0.4, 1, 1.2, 1.9, 4, 3); g.box(8.9, 0.4, 0.9, 1.3, 2.9, "#8DB8FF"); g.win(8.9, 0.4, 0.9, 1.3, 2.9, 7, 2);
    stalls(g, 6.1, 2.15, 5, ["#F0403A", "#FFC72E", "#14B8B0"]);
    houses(g, [[6, 3, 1.1, 1.1, 1.3, "#FF8A78", "#7A5BD6"], [7.2, 3, 1.1, 1.1, 1.05, "#FFE9A8", "#1FAE72"], [8.4, 3, 1.3, 1.1, 1.35, "#8FE0D8", "#F0503C"]]);
    // Front: the park with a lake, a pavilion and the raised metro
    pond(g, 8.2, 8.2, 1.35); g.trees([[6.9, 7.1], [6.8, 8.2, 0.36], [8.1, 6.6, 0.32], [9.6, 6.7, 0.32]]); pavilion(g, 8.2, 8.1, "#12B56B");
    g.flowers([[6.1, 7], [6.2, 7.4], [6.05, 7.8], [6.2, 8.2], [6.1, 8.6], [8.1, 9.8], [8.5, 9.75], [8.9, 9.8], [9.8, 7.6], [9.75, 8]]); g.trees([[6.4, 9.6], [7.3, 9.75, 0.34], [9.6, 9.5], [9.75, 8.6, 0.3]]);
    [6.1, 7.4, 8.7, 9.8].forEach(x => g.pole(x, 6.1, 0.09, 0.75, "#C9CDEB")); g.box(5.8, 5.9, 4.2, 0.42, 0.14, "#D7DAF5", 0.75); g.box(6.5, 5.97, 2.8, 0.3, 0.34, "#F2F3F0", 0.89); g.add("#FF5A3C", 1, quad(left(6.27), 6.5, 0.94, 9.3, 1.01)); g.add("#27365C", 1, ...[0, 1, 2, 3, 4, 5].map(i => quad(left(6.27), 6.58 + i * 0.46, 1.05, 6.92 + i * 0.46, 1.18)));
  },
  hanoi(g) {
    g.bloom = "#FFB01F";
    // Back: the grey cathedral with 2 square towers
    g.patch(0, 0, 4.4, 4.4, "#FBEBD0"); g.trees([[0.5, 0.5, 0.5], [0.4, 1.7, 0.5], [1.6, 0.4, 0.5], [0.5, 2.9, 0.46], [3.9, 0.6, 0.46]], "#2EA84A");
    const C = "#D9C4A0"; g.box(1.5, 0.8, 1.5, 2, 1.7, C); g.gable(1.45, 0.75, 1.6, 2.1, 1.7, 0.75, "#E8553A", C); g.win(1.5, 0.8, 1.5, 2, 1.7, 1, 4, 0.1, "#3E5C94");
    g.box(1.75, 2.8, 1, 0.5, 2.2, C); [1.15, 2.6].forEach(x => { g.box(x, 2.7, 0.75, 0.75, 3.5, C); g.win(x, 2.7, 0.75, 0.75, 3.3, 4, 2, 0.1, "#3E5C94"); g.box(x - 0.06, 2.64, 0.87, 0.87, 0.12, "#F2E0BC", 3.5); });
    g.raw(g.tone("#3E5C94"), poly(quad(left(3.3), 2, 0, 2.5, 0.9))); g.pole(2.25, 3, 0.04, 0.5, "#DEDDD3", 2.2);
    g.trees([[0.7, 3.9, 0.36], [3.9, 3.7, 0.4], [3.9, 2.3, 0.4]], "#2EA84A"); g.people([[1.7, 4], [2.3, 4.1], [2.9, 3.9]]);
    // Left: the flag tower
    g.patch(0, 5.8, 4.4, 10, GRASS); g.patch(1.9, 9, 2.6, 10, "#FFE7AE"); g.trees([[0.4, 6.2], [0.35, 7.3], [0.4, 8.5]]);
    const F = "#F0944E"; g.box(0.8, 6.2, 2.9, 2.9, 0.45, F); g.box(1.2, 6.6, 2.1, 2.1, 0.5, F, 0.45); g.box(1.6, 7, 1.3, 1.3, 0.5, F, 0.95); g.add("#9A4326", 1, quad(left(8.7), 2.05, 0.45, 2.45, 0.83), quad(right(3.3), 7.45, 0.45, 7.85, 0.83));
    g.taper(2.25, 7.65, 0.4, 0.27, 1.45, 3.1, F); g.box(1.93, 7.33, 0.64, 0.64, 0.3, "#FFB066", 3.1); g.pole(2.25, 7.65, 0.04, 1.6, "#E4E2DA", 3.4);
    const [fx, fy] = at(2.25, 7.65, 4.95), fw = 1.15 / CW, fh = 0.76 / CH; g.raw(g.tone("#DA251D", 1.0), [["M", fx, fy], ["Q", r4(fx + fw / 2), r4(fy - fh * 0.2), r4(fx + fw), r4(fy + fh * 0.05)], ["L", r4(fx + fw), r4(fy + fh * 1.05)], ["Q", r4(fx + fw / 2), r4(fy + fh * 0.8), fx, r4(fy + fh)], ["Z"]]);
    g.raw(g.tone("#FFE14A"), poly(Array.from({ length: 10 }, (_, i) => { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 0.1 : 0.25; return [r4(fx + fw / 2 + r * Math.cos(a) / CW), r4(fy + fh * 0.44 + r * Math.sin(a) / CH)]; })));
    g.trees([[4, 6.3, 0.36], [4, 7.5, 0.36], [4, 8.7, 0.36], [1.1, 9.6, 0.38], [3.4, 9.6, 0.38], [0.4, 9.5, 0.34]]);
    // Right: tube houses of the old quarter, tall behind and low in front
    const tube = (list, y, d) => list.forEach(([x, w, h, wall, roof]) => { g.box(x, y, w, d, h, wall); g.win(x, y, w, d, h, Math.round(h / 0.5), 2, 0, "#1F8A78"); g.gable(x - 0.04, y - 0.04, w + 0.08, d + 0.08, h, 0.3, roof, wall); });
    tube([[6, 0.65, 2.3, "#FFD23F", BRICK], [6.75, 0.65, 2.9, "#7FDDE8", "#C93A4E"], [7.5, 0.65, 2, "#FF9478", BRICK], [8.25, 0.65, 2.6, "#FFF0B0", "#C93A4E"], [9, 0.75, 2.2, "#5FD3B4", BRICK]], 0.5, 1.4);
    stalls(g, 6.1, 2.2, 5, ["#FF8A1F", "#1FB88A", "#F0403A"]);
    tube([[6, 0.7, 1.2, "#FFC22E", BRICK], [6.8, 0.7, 1.55, "#FFB3C8", "#C93A4E"], [7.6, 0.7, 1.05, "#8BE08F", BRICK], [8.4, 0.7, 1.5, "#FF9E3D", "#C93A4E"], [9.15, 0.7, 1.15, "#A9C6FF", BRICK]], 3, 1.1);
    // Front: the lake with the turtle tower and the red bridge
    pond(g, 7.9, 7.9, 1.8); g.trees([[6.1, 6.2, 0.46], [6.1, 7.2, 0.36], [7.3, 6, 0.36]], "#3DB54A");
    [[8.6, 7], [8.9, 7.3], [8.5, 7.45], [9.1, 7.8]].forEach(([a, b]) => g.disc(a, b, 0.17, "#3DB54A")); g.balls([[8.6, 7, 0.1, 0.08], [8.9, 7.3, 0.1, 0.08], [9.1, 7.8, 0.1, 0.08]], "#FF7FB8"); g.flowers([[6, 8], [6.1, 8.4], [6, 8.8], [6.1, 9.1], [8.4, 9.8], [8.8, 9.85], [9.8, 8.3], [9.85, 8.7]]);
    g.disc(7.4, 7.5, 0.6, "#8FD14F", 0.06); const W = "#FFE8B0"; g.box(7, 7.1, 0.8, 0.8, 0.5, W, 0.06); g.box(7.12, 7.22, 0.56, 0.56, 0.42, W, 0.56); g.box(7.22, 7.32, 0.36, 0.36, 0.3, W, 0.98); g.taper(7.4, 7.5, 0.28, 0.04, 1.28, 1.5, "#E8703A");
    g.add("#8A5A34", 1, quad(left(7.9), 7.1, 0.06, 7.32, 0.4), quad(left(7.9), 7.48, 0.06, 7.7, 0.4), quad(right(7.8), 7.2, 0.06, 7.42, 0.4), quad(right(7.8), 7.58, 0.06, 7.8, 0.4), quad(left(7.78), 7.3, 0.6, 7.5, 0.86), quad(right(7.68), 7.4, 0.6, 7.6, 0.86));
    const arch = [...Array(9)].map((_, i) => [6.9 + i * 0.36, 0.1 + 0.42 * Math.sin(i * Math.PI / 8)]); g.add("#FF3B2B", 1.05, [...arch.map(([a, z]) => at(a, 8.7, z)), ...[...arch].reverse().map(([a, z]) => at(a, 9.05, z))]); g.add("#FF3B2B", 0.8, [...arch.map(([a, z]) => at(a, 9.05, z + 0.16)), ...[...arch].reverse().map(([a, z]) => at(a, 9.05, z - 0.06))]); g.add("#D11F1F", 1, ...arch.slice(1, 8).map(([a, z]) => quad(left(9.05), a - 0.04, -0.05, a + 0.04, z)));
    g.trees([[9.7, 6.2, 0.36], [9.75, 7.2, 0.34], [6.3, 9.7, 0.36], [9.7, 9.7, 0.34], [7.6, 9.8, 0.28]], "#3DB54A");
  },
  saigon(g) {
    g.bloom = "#FFC61A";
    // Back: the bundled tower and the tower with its helipad
    g.patch(0, 0, 4.4, 4.4, "#FBEBD0"); g.trees([[0.5, 0.5], [0.4, 3], [3.9, 0.5]]);
    const B = "#5DB8FF"; [[1.7, 0.5, 2.6], [2.6, 0.5, 3.6], [1.7, 1.4, 3.9], [2.6, 1.4, 4.9]].forEach(([x, y, h]) => { g.box(x, y, 0.9, 0.9, h, B); g.win(x, y, 0.9, 0.9, h, Math.round(h * 1.7), 3, 0, "#1F6FD0"); }); g.box(2.9, 1.7, 0.3, 0.3, 0.45, "#FFE08A", 4.9);
    g.box(0.9, 2.5, 1.8, 0.9, 0.7, "#FFC98A"); g.win(0.9, 2.5, 1.8, 0.9, 0.7, 2, 5); g.trees([[0.8, 3.8, 0.36], [1.9, 3.9, 0.36], [3, 3.9, 0.36], [3.9, 3.7, 0.34]]);
    // Left: the red brick cathedral
    g.patch(0, 5.8, 4.4, 10, "#FBEBD0"); g.patch(0, 9.2, 4.4, 10, GRASS); g.trees([[0.4, 6.2], [0.35, 7.2], [0.4, 8.3]]);
    const K = "#F0663F"; g.box(1.3, 6.1, 1.5, 2.1, 1.15, K); g.win(1.3, 6.1, 1.5, 2.1, 1.1, 1, 5, 0.05, "#8F2B2B"); g.gable(1.25, 6.05, 1.6, 2.2, 1.15, 0.7, "#C8343C", K); g.box(1.6, 8.2, 0.9, 0.35, 1.7, K); g.add("#8F2B2B", 1, quad(left(8.55), 1.85, 0, 2.25, 0.7));
    [0.95, 2.45].forEach(x => { g.box(x, 7.95, 0.68, 0.68, 2.1, K); g.win(x, 7.95, 0.68, 0.68, 2, 3, 2, 0.05, "#8F2B2B"); g.taper(x + 0.34, 8.29, 0.36, 0.02, 2.1, 3.2, "#8FC3F5"); });
    g.people([[1.5, 9], [2.3, 9.1], [3.4, 8.8], [3.8, 8.2], [3.7, 7.1], [3.5, 9]]); g.trees([[4, 6.3, 0.34], [4, 7.6, 0.3], [0.5, 9.6, 0.36], [1.5, 9.7, 0.34], [2.6, 9.7, 0.34], [3.7, 9.7, 0.36]]);
    // Right: the market hall with its clock tower, in front of tube houses
    [[6.1, 0.8, 2.4, "#FFD23F"], [7, 0.8, 1.8, "#7FE0D0"], [7.9, 0.8, 2.9, "#FF90A8"], [8.8, 0.9, 2.1, "#B7B2FF"]].forEach(([x, w, h, c]) => { g.box(x, 0.4, w, 1.1, h, c); g.win(x, 0.4, w, 1.1, h, Math.round(h / 0.45), 2); });
    const M = "#FFE07A"; g.box(6.2, 2.1, 3.5, 1.8, 0.75, M, 0, "#F0503C"); g.win(6.2, 2.1, 3.5, 1.8, 0.7, 1, 7, 0, "#C0702A");
    g.add("#F0503C", 0.8, [at(6.1, 4, 0.75), at(9.8, 4, 0.75), at(9.2, 3, 1.45), at(6.7, 3, 1.45)]); g.add("#F0503C", 1.05, [at(9.8, 2, 0.75), at(9.8, 4, 0.75), at(9.2, 3, 1.45)]);
    g.box(7.6, 3.55, 0.75, 0.75, 1.75, M); g.taper(7.975, 3.925, 0.46, 0.05, 1.75, 2.15, "#F0503C"); const [kx, ky] = at(7.975, 4.3, 1.3); g.raw(g.tone("#FFFFFF"), poly(quad(left(4.3), 7.76, 1.08, 8.19, 1.52))); g.raw(g.tone("#27365C"), poly(quad(left(4.3), 7.95, 1.28, 8, 1.48))); g.raw(g.tone("#27365C"), poly(quad(left(4.3), 7.95, 1.26, 8.12, 1.31))); g.add("#A6502A", 1, quad(left(4.3), 7.8, 0, 8.15, 0.6));
    // Front: the river, its bank and 2 boats
    g.patch(5.8, 5.8, 10, 10, "#17A5DB"); g.patch(5.8, 5.8, 10, 6.5, "#FFE7AE"); g.patch(5.8, 5.8, 6.5, 10, GRASS); g.add("#D9A766", 0.9, quad(left(6.5), 6.5, -0.1, 10, 0)); g.trees([[6.3, 6.15, 0.34], [7.3, 6.15, 0.34], [8.3, 6.15, 0.34], [9.3, 6.15, 0.34], [6.15, 7.2, 0.36], [6.15, 8.3, 0.36], [6.15, 9.4, 0.36]]);
    g.add("#8BE3F7", 1, ...[[7, 7.1], [8.6, 6.9], [9.2, 8.3], [7, 9.2], [8.8, 9.6], [7.9, 8.4], [9.3, 7.5]].map(([a, b]) => quad(flat(0), a, b, a + 0.6, b + 0.05)));
    g.flowers([[6.8, 6.3], [7.8, 6.3], [8.8, 6.3], [9.8, 6.3], [6.3, 6.8], [6.3, 7.7], [6.3, 8.8], [6.3, 9.8]]);
    const boat = (x, y, l, hull, roof) => { g.add(hull, 0.8, [at(x, y + 0.5, 0.28), at(x + l, y + 0.5, 0.28), at(x + l - 0.15, y + 0.42, 0), at(x + 0.15, y + 0.42, 0)]); g.add(hull, 1, [at(x + l, y + 0.5, 0.28), at(x + l + 0.45, y + 0.25, 0.34), at(x + l, y, 0.28), at(x, y, 0.28), at(x, y + 0.5, 0.28)]); g.add(hull, 0.92, [at(x + l, y + 0.5, 0.28), at(x + l + 0.45, y + 0.25, 0.34), at(x + l - 0.15, y + 0.42, 0)]); g.box(x + 0.2, y + 0.1, l * 0.65, 0.3, 0.26, WHITE, 0.28, roof); };
    boat(7.5, 7.4, 1.3, "#D8432F", "#FFC414"); boat(8, 8.8, 1, "#2B62E0", "#FFC72E");
  },
};
// Each path gets a frame of its own size, in units of the canvas. That keeps the picture light.
const fit = ({ fill, d }) => {
  const xs = [], ys = []; for (const [k, ...v] of d) if (k === "A") { xs.push(v[0] * CW - v[2] * CH, v[0] * CW + v[2] * CH); ys.push(v[1] * CH - v[2] * CH, v[1] * CH + v[2] * CH); } else v.forEach((n, i) => (i % 2 ? ys.push(n * CH) : xs.push(n * CW)));
  const x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, h = Math.max(...ys) - y, r3 = v => Math.round(v * 1000) / 1000;
  return { fill, x, y, w, h, d: d.map(([k, ...v]) => (k === "A" ? [k, r3((v[0] * CW - x) / w), r3((v[1] * CH - y) / h), r3(v[2] * CH / Math.min(w, h)), v[3], v[4]] : [k, ...v.map((n, i) => r3(i % 2 ? (n * CH - y) / h : (n * CW - x) / w))])) };
};
const cache = {};
const drawn = (id, night) => cache[id + night] ??= (() => { const g = pen(night); g.out.night = night; slab(g); SCENES[id](g); return g.out.map(fit); })();
const RAIN = [...Array(26)].flatMap((_, i) => { const x = 0.1 + ((i * 0.377) % 0.8), y = 0.34 + ((i * 0.231) % 0.44); return [["M", r4(x), r4(y)], ["L", r4(x - 0.012), r4(y + 0.055)]]; });
const diorama = (city, night, wet, width) => { const height = width * CH / CW; return ZStack({ align: "topLeading", width, height, frameAlign: "topLeading", label: "Mô hình thành phố" },
  drawn(city.id, night).map(({ fill, d, x, y, w, h }) => { const u = v => Math.round(v * width / CW * 100) / 100; return Path({ d, fill, width: u(w), height: u(h), offset: { x: u(x), y: u(y) } }); }), wet ? Path({ d: RAIN, stroke: "#FFFFFFA6", lineWidth: 1.5, lineCap: "round", width, height }) : null); };

// ---- The cities. All are loaded in 1 request, so a switch shows at once.
const CITIES = [
  { id: "taichung", flag: "🇹🇼", name: "Đài Trung", lat: 24.15, lon: 120.67, zone: "Asia/Taipei" },
  { id: "taipei", flag: "🇹🇼", name: "Đài Bắc", lat: 25.04, lon: 121.56, zone: "Asia/Taipei" },
  { id: "hanoi", flag: "🇻🇳", name: "Hà Nội", lat: 21.03, lon: 105.85, zone: "Asia/Ho_Chi_Minh" },
  { id: "saigon", flag: "🇻🇳", name: "TP. HCM", lat: 10.78, lon: 106.7, zone: "Asia/Ho_Chi_Minh" },
];
const homeOf = ctx => settingsOf(ctx).option;
const indexOf = ctx => { const id = (ctx.state.pick ?? {})[homeOf(ctx)], i = CITIES.findIndex(c => (id ? c.id === id : c.name === homeOf(ctx))); return Math.max(0, i); };
const isWet = c => c >= 51 && !(c >= 71 && c <= 77) && c !== 85 && c !== 86;
const word = c => (c === 0 ? "Trời quang" : c <= 2 ? "Ít mây" : c === 3 ? "U ám" : c <= 48 ? "Sương mù" : c <= 57 ? "Mưa phùn" : c <= 67 ? "Mưa" : c <= 77 ? "Tuyết" : c <= 82 ? "Mưa rào" : c <= 86 ? "Mưa tuyết" : "Dông");
const icon = (c, night) => (c === 0 ? (night ? "moon" : "sun") : c <= 2 ? (night ? "cloud-moon" : "cloud-sun") : c === 3 ? "cloud" : c <= 48 ? "cloud-fog" : c >= 95 ? "cloud-lightning" : isWet(c) ? "cloud-rain" : "cloud-snow");
const clockParts = (ms, zone) => { const p = {}; for (const { type, value } of new Intl.DateTimeFormat("en-US", { timeZone: zone, weekday: "short", day: "numeric", month: "numeric", hour: "numeric", minute: "2-digit", hourCycle: "h23" }).formatToParts(new Date(ms))) p[type] = value; return p; };
const DAYS = { Sun: "Chủ nhật", Mon: "Thứ hai", Tue: "Thứ ba", Wed: "Thứ tư", Thu: "Thứ năm", Fri: "Thứ sáu", Sat: "Thứ bảy" };
const dateOf = (ms, zone) => { const p = clockParts(ms, zone); return DAYS[p.weekday] + ", " + p.day + "/" + p.month; };
const nowIn = (ctx, i) => {   // the weather of city i at ctx.now: the last reading, then the forecast of the hour
  const c = CITIES[i], w = ctx.state.w?.[i], h = +clockParts(ctx.now, c.zone).hour;
  if (!w || ctx.now - w.at > 2 * DAY) return { c, night: h < 6 || h >= 18, temp: "", text: "", code: null };
  const night = !w.sun.some(([a, b]) => ctx.now >= a && ctx.now < b), hour = ctx.now - w.at > HOUR ? w.hours[Math.floor((ctx.now - w.from) / HOUR)] : null, [t, code] = hour ?? [w.temp, w.code];
  const deg = v => Math.round(ctx.units.temperature === "fahrenheit" ? v * 1.8 + 32 : v), day = Math.max(0, Math.floor((ctx.now - w.from) / DAY)), temps = w.hours.slice(day * 24, day * 24 + 24).map(v => v[0]);
  return { c, night, code, text: word(code), range: temps.length ? deg(Math.min(...temps, t)) + "° – " + deg(Math.max(...temps, t)) + "°" : "", temp: deg(t) + (ctx.units.temperature === "fahrenheit" ? "°F" : "°C") };
};
const clock = (ctx, zone, o) => { const p = clockParts(ctx.now, zone); return Text(p.hour + ":" + p.minute, { liveClock: zone, lineLimit: 1, minScale: 0.7, ...o }); };
const INK = "#FFFFFF", SOFT = "#FFFFFFDB";
const skyOf = ({ code, night }) => (night ? "#26324A" : code === null || code >= 3 ? (code >= 51 ? { light: "#556774", dark: "#2C3842" } : { light: "#64717A", dark: "#303A42" }) : { light: "#3E6F96", dark: "#1F3F5A" });

widget = {
  layout: 2,
  settings: { option: { title: "Thành phố", type: "list", choices: CITIES.map(c => c.name), default: "Đài Trung" } },
  initialState: { w: null, pick: {} },
  refreshMinutes: 30,
  async load(ctx) {
    const list = k => CITIES.map(c => c[k]).join(",");
    const r = await fetch("https://api.open-meteo.com/v1/forecast?latitude=" + list("lat") + "&longitude=" + list("lon") + "&current=temperature_2m,weather_code&hourly=temperature_2m,weather_code&daily=sunrise,sunset&forecast_days=3&timezone=auto&timeformat=unixtime");
    if (!r.ok) throw new Error("HTTP " + r.status + " for weather: " + (await r.text()).slice(0, 200));
    const all = await r.json();
    if (!Array.isArray(all) || all.length !== CITIES.length) throw new Error("Unexpected weather reply");
    ctx.state.w = all.map(d => ({ at: ctx.now, temp: d.current.temperature_2m, code: d.current.weather_code, from: d.hourly.time[0] * 1000,
      hours: d.hourly.time.map((_, i) => [d.hourly.temperature_2m[i], d.hourly.weather_code[i]]), sun: d.daily.sunrise.map((s, i) => [s * 1000, d.daily.sunset[i] * 1000]) }));
  },
  actions: {
    async next(ctx) { ctx.state.pick = { ...ctx.state.pick, [homeOf(ctx)]: CITIES[(indexOf(ctx) + 1) % CITIES.length].id }; },
    async pick(ctx, args) { ctx.state.pick = { ...ctx.state.pick, [homeOf(ctx)]: args.id }; },
    async refresh(ctx) { await widget.load(ctx); },
  },
  leftOut: { small: ["refresh", "pick"], medium: ["pick"], large: ["pick"] },
  timeline(ctx) {   // sunrise, sunset and midnight of the city, and the hours between
    const i = indexOf(ctx), p = clockParts(ctx.now, CITIES[i].zone), midnight = Math.floor(ctx.now / 60000) * 60000 + (1440 - p.hour * 60 - +p.minute) * 60000 + 1000;
    const turns = [midnight, ...(ctx.state.w?.[i].sun.flat() ?? []), ctx.now + 3 * HOUR].filter(t => t > ctx.now + 60000 && t < ctx.now + DAY);
    return [...new Set(turns)].sort((a, b) => a - b).slice(0, 3).map(t => ({ at: t, state: {} }));
  },
  render(ctx) {
    const f = ctx.family, W = ctx.width, H = ctx.height, me = nowIn(ctx, indexOf(ctx)), { c, night, code } = me, ground = skyOf(me);
    const t = (s, font, weight = "semibold", o = {}) => Text(s, { font, weight, color: INK, lineLimit: 1, ...o }), soft = (s, font, o) => t(s, font, "regular", { color: SOFT, ...o });
    const wait = ctx.loadError ? "Chưa có thời tiết" : "Đang tải", root = { containerBackground: { linear: [ground, ground] }, tint: INK, color: INK, design: "rounded", lineGap: 3, ...FULL };
    const round = (name, label, action, o) => Button({ action }, Icon(name, { label, font: 17, weight: "semibold", color: INK, width: 32, height: 32, ...o }));
    const next = round("caret-right", "Thành phố tiếp theo", "next", { background: "#46535C", clip: "circle" }), again = round("arrow-clockwise", "Tải lại thời tiết", "refresh", { color: SOFT });
    const title = (font, flag = true) => t((flag ? c.flag + " " : "") + c.name, font, "bold", { minScale: 0.8 });
    const model = (x, y, w) => ZStack({ align: "topLeading", ...FULL, frameAlign: "topLeading" }, ZStack({ width: w, height: w * CH / CW, offset: { x, y } }, diorama(c, night, code !== null && isWet(code), w)));
    const page = (scene, ...layers) => ZStack({ ...root, fullBleed: true, padding: 0 }, scene, layers), layer = (...kids) => VStack({ align: "leading", spacing: 0, padding: 20, ...FULL }, kids);
    const corner = (...kids) => HStack({ spacing: 8, maxWidth: "infinity", margin: { horizontal: -4, bottom: -4 } }, kids);
    if (f === "small") return page(model(20, H - 8 - 124 * CH / CW, 124), layer(HStack({ spacing: 4, maxWidth: "infinity" }, t(c.name, 15, "bold", LEFT), t(me.temp, 15, "semibold", { fixedSize: true })), clock(ctx, c.zone, { font: 15, color: SOFT, weight: "semibold", width: 68, frameAlign: "leading", margin: { top: 4 }, accentable: true }), Spacer({ minLength: 0 }), corner(Spacer({ minLength: 0 }), next)));
    if (f === "medium") { const w = 166; return page(model(W - w - 12, 8, w),
      layer(VStack({ align: "leading", spacing: 4, width: 134, maxHeight: "infinity", frameAlign: "topLeading" }, title(17), clock(ctx, c.zone, { font: 34, weight: "bold", color: INK, width: 134, frameAlign: "leading", accentable: true }), soft(dateOf(ctx.now, c.zone), 15), Spacer({ minLength: 0 }), code === null ? soft(wait, 15) : HStack({ spacing: 6 }, Icon(icon(code, night), { font: 17, style: "fill", color: INK }), t(me.temp + " " + me.text, 15, "semibold", { minScale: 0.8 })))),
      VStack({ spacing: 0, padding: 16, align: "trailing", ...FULL, frameAlign: "trailing" }, again, Spacer({ minLength: 0 }), next)); }
    const head = HStack({ align: "top", spacing: 8, maxWidth: "infinity" }, VStack({ align: "leading", spacing: 4, ...LEFT }, title(20), clock(ctx, c.zone, { font: 34, weight: "bold", color: INK, width: 140, frameAlign: "leading", accentable: true }), soft(dateOf(ctx.now, c.zone), 15)),
      code === null ? soft(wait, 15) : VStack({ align: "trailing", spacing: 8 }, HStack({ spacing: 6 }, t(me.temp, 20, "bold", { fixedSize: true }), Icon(icon(code, night), { font: 17, style: "fill", color: INK })), soft(me.text, 15, { fixedSize: true }), soft(me.range, 15, { fixedSize: true })));
    const buttons = corner(again, Spacer({ minLength: 0 }), next);
    const row = i => { const v = nowIn(ctx, i), on = v.c === c; return Button({ action: "pick", args: { id: v.c.id }, maxWidth: "infinity" }, HStack({ spacing: 8, height: 40, maxWidth: "infinity" }, t(v.c.flag + " " + v.c.name, 15, on ? "bold" : "regular", LEFT), on ? Icon("check", { font: 17, weight: "bold", color: INK, label: "Đang xem" }) : null, clock(ctx, v.c.zone, { font: 15, weight: "semibold", color: INK, width: 76, minScale: undefined, frameAlign: "trailing" }), soft(v.temp, 15, { width: 48, frameAlign: "trailing", monospacedDigit: true }))); };
    const cities = List({ id: "cities", spacing: 0 }, CITIES.map((_, i) => row(i)));
    if (f === "large") { const w = W - 28; return page(model(14, H - 12 - w * CH / CW, w), layer(head, Spacer({ minLength: 0 }), buttons)); }
    if (f === "extraLarge") { const w = W - 28, foot = 176; return page(model(14, H - foot - 14 - w * CH / CW, w), VStack({ align: "leading", spacing: 0, padding: { horizontal: 20, top: 20, bottom: 12 }, ...FULL }, VStack({ align: "leading", spacing: 0, height: H - foot - 28 - 4, maxWidth: "infinity" }, head, Spacer({ minLength: 0 }), buttons), VStack({ spacing: 0, height: foot - 4, ...LEFT }, cities))); }
    // iPad: the model at the left, the forecast and all cities at the right
    const half = (W - 72) / 2, w = half, hours = ctx.state.w?.[indexOf(ctx)], first = hours ? Math.floor((ctx.now - hours.from) / HOUR) + 1 : 0;
    const strip = hours && code !== null ? HStack({ spacing: 0, maxWidth: "infinity" }, [0, 1, 2, 3, 4, 5].map(k => { const at = hours.from + (first + k * 2) * HOUR, h = hours.hours[first + k * 2]; return h ? VStack({ spacing: 8, maxWidth: "infinity" }, soft(clockParts(at, c.zone).hour + "h", 15), Icon(icon(h[1], !hours.sun.some(([a, b]) => at >= a && at < b)), { font: 17, style: "fill", color: INK, label: word(h[1]) }), t(Math.round(ctx.units.temperature === "fahrenheit" ? h[0] * 1.8 + 32 : h[0]) + "°", 15)) : null; })) : soft(wait, 15);
    return page(model(20, H - 12 - w * CH / CW, w), HStack({ spacing: 32, align: "top", padding: 20, ...FULL }, VStack({ align: "leading", spacing: 0, width: half, maxHeight: "infinity" }, head, Spacer({ minLength: 0 }), buttons),
      VStack({ align: "leading", spacing: 8, ...FULL }, t("12 giờ tới", 17), strip, Spacer({ minLength: 0 }), t("Các thành phố", 17), VStack({ spacing: 0, height: 160, ...LEFT }, cities))));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => { const v = nowIn(ctx, indexOf(ctx)); return v.code === null ? Icon("cloud", { font: 24, label: "Thời tiết" }) : VStack({ spacing: 0 }, Icon(icon(v.code, v.night), { font: 20, style: "fill", label: v.text }), Text(v.temp, { font: 15, weight: "semibold", lineLimit: 1, minScale: 0.6 })); },
    rectangular: ctx => { const v = nowIn(ctx, indexOf(ctx)); return VStack({ align: "leading", spacing: 0, ...LEFT }, Text(v.c.name, { font: 15, weight: "semibold", lineLimit: 1 }), clock(ctx, v.c.zone, { font: 15, ...LEFT }), Text(v.code === null ? "Chưa có thời tiết" : v.temp + " " + v.text, { font: 15, lineLimit: 1 })); },
    inline: ctx => { const v = nowIn(ctx, indexOf(ctx)); return Text(v.code === null ? v.c.name : v.c.name + " " + v.temp + " " + v.text, { lineLimit: 1 }); },
  },
};
