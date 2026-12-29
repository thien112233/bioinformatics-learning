// City dioramas: an isometric city block with the city's landmarks, its local time and its weather.
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FULL = { maxWidth: "infinity", maxHeight: "infinity" }, LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const DAY = 86400000, HOUR = 3600000;

// ---- The models: pictures rendered with render/cities.py, at a fixed commit, so they never change under the widget.
const ART = "https://raw.githubusercontent.com/thien112233/bioinformatics-learning/dddee5579dcc29c3a44cabdf3dcd85a3e40e4b57/city-widget/art/";
const IW = 19, IH = 15.36;   // the size of a picture in its own units
const RAIN = [...Array(26)].flatMap((_, i) => { const x = 0.1 + ((i * 0.377) % 0.8), y = 0.36 + ((i * 0.231) % 0.44), r3 = v => Math.round(v * 1000) / 1000; return [["M", r3(x), r3(y)], ["L", r3(x - 0.012), r3(y + 0.05)]]; });
const CLOUDS = { left: [3.1, 2.1, 3.5, 1], right: [12.2, 1.3, 3.1, 2] };   // x, y and width in units of the picture, number of the file
const diorama = (city, night, code, width, spots) => { const height = width * IH / IW, u = width / IW, part = night ? "night" : "day";
  return ZStack({ align: "topLeading", width, height, frameAlign: "topLeading" },
    spots.map(k => { const [x, y, w, n] = CLOUDS[k]; return Image(ART + "cloud" + n + "-" + part + ".png", { mode: "fit", media: true, width: w * u, height: w * u * 0.6, offset: { x: x * u, y: y * u }, label: "Mây" }); }),
    Image(ART + city.id + "-" + part + ".png", { mode: "fill", media: true, width, height, label: "Mô hình thành phố " + city.name }),
    code !== null && isWet(code) ? Path({ d: RAIN, stroke: "#FFFFFFB3", lineWidth: 1.5, lineCap: "round", width, height }) : null); };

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
    return [...new Set(turns)].sort((a, b) => a - b).slice(0, 5).map(t => ({ at: t, state: {} }));
  },
  render(ctx) {
    const f = ctx.family, W = ctx.width, H = ctx.height, me = nowIn(ctx, indexOf(ctx)), { c, night, code } = me, ground = skyOf(me);
    const t = (s, font, weight = "semibold", o = {}) => Text(s, { font, weight, color: INK, lineLimit: 1, ...o }), soft = (s, font, o) => t(s, font, "regular", { color: SOFT, ...o });
    const wait = ctx.loadError ? "Chưa có thời tiết" : "Đang tải", root = { containerBackground: { linear: [ground, ground] }, tint: INK, color: INK, design: "rounded", lineGap: 3, ...FULL };
    const round = (name, label, action, o) => Button({ action }, Icon(name, { label, font: 17, weight: "semibold", color: INK, width: 32, height: 32, ...o }));
    const next = round("caret-right", "Thành phố tiếp theo", "next", { background: "#46535C", clip: "circle" }), again = round("arrow-clockwise", "Tải lại thời tiết", "refresh", { color: SOFT });
    const title = (font, flag = true) => t((flag ? c.flag + " " : "") + c.name, font, "bold", { minScale: 0.8 });
    const cloudy = code === null || code === 0 ? 0 : code <= 2 ? 1 : 2;
    const model = (x, foot, w, spots = ["left", "right"]) => ZStack({ align: "topLeading", ...FULL, frameAlign: "topLeading" }, ZStack({ width: w, height: w * IH / IW, offset: { x, y: H - foot - w * IH / IW } }, diorama(c, night, code, w, cloudy ? spots.slice(-cloudy) : [])));
    const page = (scene, ...layers) => ZStack({ ...root, fullBleed: true, padding: 0 }, scene, layers), layer = (...kids) => VStack({ align: "leading", spacing: 0, padding: 20, ...FULL }, kids);
    const corner = (...kids) => HStack({ spacing: 8, maxWidth: "infinity", margin: { horizontal: -4, bottom: -4 } }, kids);
    if (f === "small") return page(model(10, 0, 150, ["right"]), layer(HStack({ spacing: 4, maxWidth: "infinity" }, t(c.name, 15, "bold", LEFT), t(me.temp, 15, "semibold", { fixedSize: true })), clock(ctx, c.zone, { font: 15, color: SOFT, weight: "semibold", width: 68, frameAlign: "leading", margin: { top: 4 }, accentable: true }), Spacer({ minLength: 0 }), corner(Spacer({ minLength: 0 }), next)));
    if (f === "medium") { const w = 186; return page(model(W - w, 4, w, ["left"]),
      layer(VStack({ align: "leading", spacing: 4, width: 134, maxHeight: "infinity", frameAlign: "topLeading" }, title(17), clock(ctx, c.zone, { font: 34, weight: "bold", color: INK, width: 134, frameAlign: "leading", accentable: true }), soft(dateOf(ctx.now, c.zone), 15), Spacer({ minLength: 0 }), code === null ? soft(wait, 15) : HStack({ spacing: 6 }, Icon(icon(code, night), { font: 17, style: "fill", color: INK }), t(me.temp + " " + me.text, 15, "semibold", { minScale: 0.8 })))),
      VStack({ spacing: 0, padding: 16, align: "trailing", ...FULL, frameAlign: "trailing" }, again, Spacer({ minLength: 0 }), next)); }
    const head = HStack({ align: "top", spacing: 8, maxWidth: "infinity" }, VStack({ align: "leading", spacing: 4, ...LEFT }, title(20), clock(ctx, c.zone, { font: 34, weight: "bold", color: INK, width: 140, frameAlign: "leading", accentable: true }), soft(dateOf(ctx.now, c.zone), 15)),
      code === null ? soft(wait, 15) : VStack({ align: "trailing", spacing: 6 }, HStack({ spacing: 6 }, t(me.temp, 20, "bold", { fixedSize: true }), Icon(icon(code, night), { font: 17, style: "fill", color: INK })), soft(me.text, 15, { fixedSize: true }), soft(me.range, 15, { fixedSize: true })));
    const buttons = corner(again, Spacer({ minLength: 0 }), next);
    const row = i => { const v = nowIn(ctx, i), on = v.c === c; return Button({ action: "pick", args: { id: v.c.id }, maxWidth: "infinity" }, HStack({ spacing: 8, height: 40, maxWidth: "infinity" }, t(v.c.flag + " " + v.c.name, 15, on ? "bold" : "regular", LEFT), on ? Icon("check", { font: 17, weight: "bold", color: INK, label: "Đang xem" }) : null, clock(ctx, v.c.zone, { font: 15, weight: "semibold", color: INK, width: 76, minScale: undefined, frameAlign: "trailing" }), soft(v.temp, 15, { width: 48, frameAlign: "trailing", monospacedDigit: true }))); };
    const cities = List({ id: "cities", spacing: 0 }, CITIES.map((_, i) => row(i)));
    if (f === "large") { const w = 331;   // the picture starts between the time and the date
       return page(model(Math.min(9, (W - w) / 2), 0, w), layer(head, Spacer({ minLength: 0 }), buttons)); }
    if (f === "extraLarge") { const w = 328, foot = 176; return page(model(Math.min(9, (W - w) / 2), foot, w), VStack({ align: "leading", spacing: 0, padding: { horizontal: 20, top: 20, bottom: 12 }, ...FULL }, VStack({ align: "leading", spacing: 0, height: H - foot - 28 - 4, maxWidth: "infinity" }, head, Spacer({ minLength: 0 }), buttons), VStack({ spacing: 0, height: foot - 4, ...LEFT }, cities))); }
    // iPad: the model at the left, the forecast and all cities at the right
    const half = (W - 72) / 2, w = 331, hours = ctx.state.w?.[indexOf(ctx)], first = hours ? Math.floor((ctx.now - hours.from) / HOUR) + 1 : 0;
    const strip = hours && code !== null ? HStack({ spacing: 0, maxWidth: "infinity" }, [0, 1, 2, 3, 4, 5].map(k => { const at = hours.from + (first + k * 2) * HOUR, h = hours.hours[first + k * 2]; return h ? VStack({ spacing: 8, maxWidth: "infinity" }, soft(clockParts(at, c.zone).hour + "h", 15), Icon(icon(h[1], !hours.sun.some(([a, b]) => at >= a && at < b)), { font: 17, style: "fill", color: INK, label: word(h[1]) }), t(Math.round(ctx.units.temperature === "fahrenheit" ? h[0] * 1.8 + 32 : h[0]) + "°", 15)) : null; })) : soft(wait, 15);
    return page(model(9, 0, w), HStack({ spacing: 32, align: "top", padding: 20, ...FULL }, VStack({ align: "leading", spacing: 0, width: half, maxHeight: "infinity" }, head, Spacer({ minLength: 0 }), buttons),
      VStack({ align: "leading", spacing: 8, ...FULL }, t("12 giờ tới", 17), strip, Spacer({ minLength: 0 }), t("Các thành phố", 17), VStack({ spacing: 0, height: 160, ...LEFT }, cities))));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => { const v = nowIn(ctx, indexOf(ctx)); return v.code === null ? Icon("cloud", { font: 24, label: "Thời tiết" }) : VStack({ spacing: 0 }, Icon(icon(v.code, v.night), { font: 20, style: "fill", label: v.text }), Text(v.temp, { font: 15, weight: "semibold", lineLimit: 1, minScale: 0.6 })); },
    rectangular: ctx => { const v = nowIn(ctx, indexOf(ctx)); return VStack({ align: "leading", spacing: 0, ...LEFT }, Text(v.c.name, { font: 15, weight: "semibold", lineLimit: 1 }), clock(ctx, v.c.zone, { font: 15, ...LEFT }), Text(v.code === null ? "Chưa có thời tiết" : v.temp + " " + v.text, { font: 15, lineLimit: 1 })); },
    inline: ctx => { const v = nowIn(ctx, indexOf(ctx)); return Text(v.code === null ? v.c.name : v.c.name + " " + v.temp + " " + v.text, { lineLimit: 1 }); },
  },
};
