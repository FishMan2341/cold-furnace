"use strict";
const $ = id => document.getElementById(id);
const still = matchMedia("(prefers-reduced-motion:reduce)");
const FIRST = 2012, YEARS = Array.from({length: 14}, (_, i) => FIRST + i);
const pct = x => (x < 0 ? "−" : "+") + Math.abs(100 * x).toFixed(0) + "%";
const esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);

/* Canvas that stays sharp and redraws on resize */
function fit(canvas, draw) {
  const go = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight, d = Math.min(devicePixelRatio || 1, 3);
    if (!w || !h) return;
    canvas.width = Math.round(w * d); canvas.height = Math.round(h * d);
    const g = canvas.getContext("2d"); g.setTransform(d, 0, 0, d, 0, 0);
    draw(g, w, h);
  };
  new ResizeObserver(go).observe(canvas);
  return go;
}

/* Colour of steel by heat, 0 cold to 1 white-hot */
const RAMP = [[58, 46, 42], [94, 22, 14], [194, 58, 33], [242, 122, 26], [255, 176, 58], [255, 225, 140]];
function steel(t) {
  const x = Math.max(0, Math.min(.9999, t)) * (RAMP.length - 1), i = x | 0, f = x - i;
  return `rgb(${RAMP[i].map((v, k) => Math.round(v + (RAMP[i + 1][k] - v) * f)).join()})`;
}

/* The furnace wall: exactly one brick per night of the year, laid from the hearth up */
function furnace() {
  const box = $("furnace"), data = JSON.parse(box.dataset.hot), range = $("f-range"), play = $("f-play");
  const temp = new Float32Array(366), noise = temp.map((_, i) => (Math.sin(i * 127.1) * 43758.5 % 1 + 1) % 1);
  let at = 0, frame = 0, last = 0, timer = 0;
  const nights = y => y % 4 ? 365 : 366;
  const target = i => i < data[at][1] ? .97 - .42 * i / 190 - .12 * noise[i] : 0;
  const paint = fit($("wall"), (g, w, h) => {
    const n = nights(data[at][0]), ratio = 2.35;
    const cols = Math.max(8, Math.round(Math.sqrt(366 * w / h / ratio))), rows = Math.ceil(366 / cols);
    const bw = w / (cols + .5), bh = h / rows, gap = Math.max(1.5, bw * .06);
    g.clearRect(0, 0, w, h);
    for (let i = 0; i < n; i++) {
      const r = i / cols | 0, x = (i % cols + (r % 2) / 2) * bw, y = h - (r + 1) * bh;
      if (temp[i] > .25) { g.fillStyle = "#5e160e"; g.fillRect(x - gap / 2, y - gap / 2, bw + gap, bh + gap); }
    }
    for (let i = 0; i < n; i++) {
      const r = i / cols | 0, x = (i % cols + (r % 2) / 2) * bw, y = h - (r + 1) * bh;
      g.fillStyle = steel(temp[i]); g.fillRect(x + gap / 2, y + gap / 2, bw - gap, bh - gap);
    }
  });
  const tick = now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    let moving = false;
    for (let i = 0; i < 366; i++) {
      const d = target(i) - temp[i];
      if (Math.abs(d) < .004) { temp[i] = target(i); continue; }
      temp[i] += d * (1 - Math.exp(-dt * (d > 0 ? 9 : 1.6 + 3.2 * noise[i]))); moving = true;
    }
    paint(); frame = moving ? requestAnimationFrame(tick) : 0;
  };
  const show = i => {
    at = i; const [y, n, e] = data[i];
    $("f-n").textContent = n; $("f-y").textContent = y; range.value = y;
    range.setAttribute("aria-valuetext", `${y}: ${n} hot nights`);
    $("f-e").textContent = `Reported emissions in ${y}: ${e >= 1e6 ? (e / 1e6).toFixed(2) + " million" : (Math.round(e / 1000) * 1000).toLocaleString("en-US")} tonnes.`;
    if (still.matches) { for (let k = 0; k < 366; k++) temp[k] = target(k); paint(); }
    else if (!frame) { last = performance.now(); frame = requestAnimationFrame(tick); }
  };
  const stop = () => { clearTimeout(timer); timer = 0; play.textContent = "Play"; };
  const run = () => {
    play.textContent = "Pause";
    timer = setTimeout(() => { show(at + 1); data[at][0] < 2016 ? run() : stop(); }, 1000);
  };
  play.hidden = false;
  play.onclick = () => { if (timer) return stop(); if (data[at][0] >= 2016) show(0); run(); };
  range.oninput = () => { stop(); show(range.value - FIRST); };
  for (let k = 0; k < 366; k++) temp[k] = target(k);
  show(0); still.matches ? stop() : run();
}

/* Counted walls: k filled bricks out of n, all bricks the same size within a section */
function counts() {
  document.querySelectorAll(".count").forEach(el => {
    const n = +el.dataset.n, k = +el.dataset.k;
    let was = 0;
    new ResizeObserver(() => {
      const w = el.clientWidth; if (w === was || !w) return; was = w;
      const bw = innerWidth < 1000 ? 24 : 30, bh = bw * .46, cols = Math.floor(w / bw - .5), rows = Math.ceil(n / cols);
      let s = "";
      for (let i = 0; i < n; i++) {
        const r = i / cols | 0, x = (i % cols + r % 2 / 2) * bw + 1, y = r * bh + 1;
        s += i < k ? `<rect class="g" x="${x}" y="${y.toFixed(1)}" width="${bw - 3}" height="${(bh - 3).toFixed(1)}"/>`
          : `<rect class="o" x="${x + .75}" y="${(y + .75).toFixed(2)}" width="${bw - 4.5}" height="${(bh - 4.5).toFixed(1)}"/>`;
      }
      el.innerHTML = `<svg viewBox="0 0 ${w} ${Math.ceil(rows * bh)}" aria-hidden="true">${s}</svg>`;
    }).observe(el);
  });
}

/* Map and site histories */
let sites, byId, fresh, missed, cur;
const HEAT = [null, "#c23a21", "#f27a1a", "#ffd874"], SIZE = [[6, 4], [6.5, 4], [9, 5], [12, 6.5]];
const band = n => n >= 100 ? 3 : n >= 20 ? 2 : n ? 1 : 0;
const flagged = (s, y) => y < 2024 ? "HF".includes(s.mark[y - FIRST]) : fresh.some(f => f[0] === s.id && f[1] === y);

function atlas(land) {
  const range = $("m-range"), zoom = $("zoom"), canvas = $("map"), tip = $("tip"), play = $("m-play");
  let view = [0, 0, 1000, 625], year = 2023, timer = 0, scale = 1;
  const far = [0, -6, 1000, 625], near = [555, 120, 380, 237];
  view = far;
  canvas.style.aspectRatio = "1.6";
  const pos = s => [(s.x - view[0]) * scale, (s.y - view[1]) * scale];
  const paint = fit(canvas, (g, w, h) => {
    scale = w / view[2]; g.clearRect(0, 0, w, h);
    g.fillStyle = "#3a2e2a";
    const bw = land.w * scale, bh = land.h * scale, gap = Math.max(.7, bw * .09);
    land.rows.forEach((runs, r) => runs.forEach(([a, n]) => {
      for (let i = a; i < a + n; i++) g.fillRect((i + r % 2 / 2) * bw - view[0] * scale, r * bh - view[1] * scale, bw - gap, bh - gap);
    }));
    const k = (w < 500 ? .85 : 1.25) * (view === near ? 1.5 : 1);
    const order = sites.slice().sort((a, b) => a.hot[year - FIRST] - b.hot[year - FIRST]);
    for (const s of order) {
      const [x, y] = pos(s), b = band(s.hot[year - FIRST]), [sw, sh] = SIZE[b].map(v => v * k);
      g.fillStyle = "#17110f"; g.fillRect(x - sw / 2 - 1, y - sh / 2 - 1, sw + 2, sh + 2);
      if (b) { g.fillStyle = HEAT[b]; g.fillRect(x - sw / 2, y - sh / 2, sw, sh); }
      else { g.strokeStyle = "#a8988f"; g.lineWidth = 1; g.strokeRect(x - sw / 2 + .5, y - sh / 2 + .5, sw - 1, sh - 1); }
    }
    for (const s of sites) if (flagged(s, year)) {
      const [x, y] = pos(s); g.strokeStyle = "#fff"; g.lineWidth = 2; g.strokeRect(x - 9 * k, y - 6.5 * k, 18 * k, 13 * k);
    }
    if (cur) {
      const [x, y] = pos(cur); g.strokeStyle = "#fff"; g.lineWidth = 2; g.beginPath();
      for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) { g.moveTo(x + dx * 13 * k, y + dy * 11 * k); g.lineTo(x + dx * 24 * k, y + dy * 22 * k); }
      g.stroke();
    }
  });
  const nearest = e => {
    const r = canvas.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
    let best = null, d = 26 ** 2;
    for (const s of sites) { const [x, y] = pos(s), q = (x - px) ** 2 + (y - py) ** 2; if (q < d) { d = q; best = s; } }
    return best;
  };
  canvas.onclick = e => { const s = nearest(e); if (s) pick(s.id); };
  canvas.onpointermove = e => {
    const s = e.pointerType === "mouse" && nearest(e);
    tip.hidden = !s; canvas.style.cursor = s ? "pointer" : "default"; if (!s) return;
    const n = s.hot[year - FIRST];
    tip.textContent = `${s.name}, ${s.st}: ${n} hot night${n === 1 ? "" : "s"} in ${year}`;
    const [x, y] = pos(s); tip.style.left = Math.max(0, Math.min(x - 60, canvas.clientWidth - 232)) + "px"; tip.style.top = y + 16 + "px";
  };
  canvas.onpointerleave = () => tip.hidden = true;
  const set = y => { year = y; range.value = y; $("m-year").textContent = y; paint(); };
  const stop = () => { clearInterval(timer); timer = 0; play.textContent = "Play"; };
  range.oninput = () => { stop(); set(+range.value); };
  play.onclick = () => {
    if (timer) return stop();
    if (year === 2025) set(FIRST);
    play.textContent = "Pause"; timer = setInterval(() => { set(year + 1); if (year === 2025) stop(); }, 900);
  };
  zoom.onclick = () => {
    const on = view === far; view = on ? near : far;
    zoom.setAttribute("aria-pressed", on); tip.hidden = true; paint();
  };
  return {paint, stop};
}

let map;
function nice(max) { const p = 10 ** Math.floor(Math.log10(max || 1)); return [1, 2, 2.5, 5, 10].map(m => m * p).find(v => v >= max); }
const short = v => v >= 1e6 ? +(v / 1e6).toFixed(2) + "M" : v >= 1e4 ? +(v / 1e3).toFixed(1) + "K" : v.toLocaleString("en-US");
const tonnes = v => v >= 1e6 ? (v / 1e6).toFixed(2) + " million tonnes" : (v >= 1e4 ? Math.round(v / 1000) * 1000 : v).toLocaleString("en-US") + " tonnes";

function events(s) {
  const out = [];
  [...s.mark].forEach((m, i) => {
    if (!"HFM".includes(m)) return;
    const y = YEARS[i], a = s.em[i - 1], b = s.em[i], heat = `hot nights ${s.hot[i - 1]} to ${s.hot[i]}`;
    const change = b === null ? "no report followed" : `reported emissions ${b && b / a < .005 ? "down over 99%" : pct(b / a - 1)}`;
    out.push([y, m === "H" ? "gone" : "held", m === "H" ? `Flagged ${y}, and emissions had a big drop: ${heat}, ${change}.`
      : m === "F" ? `Flagged ${y}, but emissions had no big drop: ${heat}, ${change}.` : `Missed ${y}: ${change}, but no flag, with ${heat}.`]);
  });
  for (const [id, y, a, b, r, c] of fresh) if (id === s.id) out.push([y, r === "fell" ? "gone" : r === "held" ? "held" : "wait",
    `Flagged ${y} by NOAA-20: hot nights ${a} to ${b}. ` + (r === "pending" ? "Not scored yet." : `Reported emissions ${c > -.26 && c < -.25 ? "−25.1%" : pct(c)}${r === "fell" ? ", a big drop" : ", not a big drop"} (unofficial copy of EPA reports).`)]);
  for (const [id, c] of missed) if (id === s.id) out.push([2024, "held", `Missed 2024: reported emissions ${c > -.26 ? "−25.1%" : pct(c)} (unofficial copy of EPA reports), but no NOAA-20 flag.`]);
  return out.sort((a, b) => a[0] - b[0]);
}

function chart(s, on) {
  const L = 46, W = 420, step = (W - L) / 14, H = 104, B2 = H + 62, bw = 16, fill = (v, top) => Math.max(v ? 2 : 0, v / top * (H - 14));
  const ht = nice(Math.max(...s.hot, 20)), et = nice(Math.max(...s.em.map(v => v || 0), 1000));
  let g = `<rect class="cur" x="${L + on * step}" y="0" width="${step}" height="${B2 + H}"/>`;
  const axis = (base, top) => [0, .5, 1].map(f => `<line x1="${L}" x2="${W}" y1="${base - f * (H - 14)}" y2="${base - f * (H - 14)}"/><text x="${L - 6}" y="${base - f * (H - 14) + 4}" text-anchor="end">${short(top * f)}</text>`).join("");
  g += axis(H, ht) + axis(B2 + H, et);
  g += `<text x="${L}" y="${H + 48}" class="on">Reported emissions, tonnes of CO2 equivalent</text>`;
  YEARS.forEach((y, i) => {
    const x = L + (i + .5) * step, col = (v, base, top, c) => {
      const h = fill(v, top), r = Math.min(3, h);
      return h ? `<path class="${c}" d="M${x - bw / 2} ${base}v${-(h - r)}q0 ${-r} ${r} ${-r}h${bw - 2 * r}q${r} 0 ${r} ${r}v${h - r}z"/>` : "";
    };
    g += col(s.hot[i], H, ht, "heat") + col(s.em[i] || 0, B2 + H, et, "em");
    if (flagged(s, y)) g += `<rect class="fl${s.mark[i] === "H" || fresh.some(f => f[0] === s.id && f[1] === y && f[4] === "fell") ? " g" : ""}" x="${x - 9}" y="${H + 22}" width="18" height="8"/>`;
    g += `<text x="${x}" y="${H + 16}" text-anchor="middle"${i === on ? ' class="on"' : ""}>${String(y).slice(2)}</text><rect class="hit" data-i="${i}" x="${L + i * step}" y="0" width="${step}" height="${B2 + H}"/>`;
  });
  return `<svg class="chart" viewBox="0 0 ${W} ${B2 + H + 6}" aria-hidden="true">${g}</svg>`;
}

function pick(id, go) {
  const s = byId[id]; if (!s) return;
  cur = s; $("site").value = id; $("now").textContent = `Showing ${s.name}`; map.paint();
  const ev = events(s), lead = ev.find(e => e[1] === "gone") || ev[0];
  let on = lead ? lead[0] - FIRST : 11;
  const emText = i => s.em[i] !== null ? tonnes(s.em[i]) : YEARS[i] > 2023 ? "not published by EPA" : "no report";
  $("panel").innerHTML = `<h3>${esc(s.name)}</h3><p class="kind">${s.ind[0].toUpperCase() + s.ind.slice(1)}, ${s.st}.${s.n > 1 ? ` ${s.n} plants counted as one.` : ""} ${s.held ? "One of the sites held out for the test." : "In the half used to work out the rule, so not part of the test."}</p>
<ul class="events">${ev.length ? ev.map(e => `<li><i class="b ${e[1]}"></i>${e[2]}</li>`).join("") : "<li><i class='b held' hidden></i>No flags, and no big drop in a year the rule could judge.</li>"}</ul>
<h4 id="c-h">Hot nights a year, S-NPP satellite</h4>
<div id="c-box" tabindex="0" role="slider" aria-label="Year in the charts for ${esc(s.name)}" aria-valuemin="2012" aria-valuemax="2025"></div>
<p class="say-year" id="c-say"></p>
<p class="small">Bricks between the charts mark flagged years: filled if emissions fell 25% or more, or no report came, outlined if not or not yet known. EPA has published nothing after 2023. S-NPP lost 25 nights in 2024, so flags for 2024 and 2025 use NOAA-20, whose counts differ a little.</p>
<details><summary>Numbers as a table</summary><table><thead><tr><th scope="col">Year</th><th scope="col">Hot nights</th><th scope="col">Emissions, tonnes</th></tr></thead><tbody>${YEARS.map((y, i) => `<tr><th scope="row">${y}</th><td>${s.hot[i]}</td><td>${s.em[i] !== null ? s.em[i].toLocaleString("en-US") : y > 2023 ? "Not published" : "No report"}</td></tr>`).join("")}</tbody></table></details>`;
  const box = $("c-box"), draw = i => {
    on = Math.max(0, Math.min(13, i)); box.innerHTML = chart(s, on);
    const t = `${YEARS[on]}: ${s.hot[on]} hot night${s.hot[on] === 1 ? "" : "s"}. Emissions: ${emText(on)}.`;
    $("c-say").textContent = t; box.setAttribute("aria-valuenow", YEARS[on]); box.setAttribute("aria-valuetext", t);
  };
  const point = e => { const i = e.target.dataset && e.target.dataset.i; if (i !== undefined && +i !== on) draw(+i); };
  box.onpointermove = point; box.onclick = point;
  box.onkeydown = e => {
    const to = {ArrowLeft: on - 1, ArrowDown: on - 1, ArrowRight: on + 1, ArrowUp: on + 1, Home: 0, End: 13}[e.key];
    if (to !== undefined) { e.preventDefault(); draw(to); }
  };
  draw(on);
  if (go) { $("panel").focus({preventScroll: true}); $("panel").scrollIntoView({behavior: still.matches ? "auto" : "smooth", block: "start"}); }
}

async function explorer() {
  const d = await (await fetch("data.json")).json();
  sites = d.sites.map(([id, name, st, ind, x, y, held, n, hot, em, mark]) => ({id, name, st, ind, x, y, held, n, hot, em, mark}));
  byId = Object.fromEntries(sites.map(s => [s.id, s])); fresh = d.new; missed = d.missed2024;
  const states = [...new Set(sites.map(s => s.st))];
  $("site").innerHTML = states.map(st => `<optgroup label="${st}">${sites.filter(s => s.st === st).map(s => `<option value="${s.id}">${st}: ${esc(s.name)}</option>`).join("")}</optgroup>`).join("");
  $("site").onchange = e => pick(+e.target.value);
  map = atlas(d.land);
  const asked = +new URLSearchParams(location.search).get("site");
  pick(byId[asked] ? asked : 1002431);
}

furnace(); counts();
const ready = explorer().catch(() => { $("panel").innerHTML = '<p>The site histories did not load. The same numbers are in the <a href="https://github.com/FishMan2341/cold-furnace/tree/main/coldfurnace/data">data files</a>.</p>'; });
document.addEventListener("click", e => {
  const b = e.target.closest("[data-site]"); if (b) ready.then(() => pick(+b.dataset.site, true));
});
$("copy").onclick = async () => {
  try { await navigator.clipboard.writeText($("cmd").textContent); $("copy").textContent = "Copied"; }
  catch { getSelection().selectAllChildren($("cmd")); $("copy").textContent = "Selected, now copy"; }
  setTimeout(() => $("copy").textContent = "Copy commands", 2500);
};
