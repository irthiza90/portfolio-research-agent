"""Build a static dashboard (docs/index.html) from every report in reports/.

Run after research.py. The output is one self-contained HTML file: no server,
no external scripts. Open it directly or serve docs/ with GitHub Pages.
"""

import html
import json
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).parent
REPORTS = ROOT / "reports"
OUT = ROOT / "docs" / "index.html"
OUTLOOKS = ROOT / "outlook"
SCORECARDS = ROOT / "scorecards"
LESSONS = ROOT / "lessons.md"

SECTION_RE = re.compile(r"^##\s+(.+?)\s+\(([A-Z0-9.\-]{1,10})\)\s*$", re.M)
MOVE_RE = re.compile(r"\*\*Price move this week:?\*\*:?\s*\*\*(?:about\s+|~)?([−\-+]?\d+(?:\.\d+)?)%", re.I)


def md_to_html(text: str) -> str:
    md = markdown.Markdown(extensions=["tables", "sane_lists"])
    # Reports come from web research: drop any raw HTML instead of passing it through.
    md.preprocessors.deregister("html_block")
    md.inlinePatterns.deregister("html")
    out = md.convert(text)
    # Open source links in a new tab.
    return out.replace('<a href="http', '<a target="_blank" rel="noopener" href="http')


def parse_moves(text: str) -> list:
    """Best-effort: pull each asset's weekly % move out of the report."""
    moves = []
    sections = list(SECTION_RE.finditer(text))
    for i, m in enumerate(sections):
        end = sections[i + 1].start() if i + 1 < len(sections) else len(text)
        found = MOVE_RE.search(text, m.end(), end)
        pct = float(found.group(1).replace("−", "-")) if found else None
        moves.append({"name": m.group(1), "ticker": m.group(2), "pct": pct})
    return moves


def load_reports() -> list:
    reports = []
    for path in sorted(REPORTS.glob("*.md"), reverse=True):
        text = path.read_text()
        # Drop the first H1 (the date title) - the dashboard shows the date itself.
        body = re.sub(r"\A#\s+.*\n", "", text, count=1)
        reports.append({
            "date": path.stem,
            "moves": parse_moves(text),
            "html": md_to_html(body),
        })
    return reports


def load_json_dir(folder: pathlib.Path) -> list:
    return [json.loads(f.read_text()) for f in sorted(folder.glob("*.json"), reverse=True)]


def load_outlooks() -> list:
    out = []
    for o in load_json_dir(OUTLOOKS):
        # Keep the page light: headline titles, outlets and links only.
        o["headlines"] = [{k: h.get(k) for k in ("title", "outlet", "link")} for h in o.get("headlines", [])]
        out.append(o)
    return out


def load_sectors() -> list:
    import yaml
    return yaml.safe_load((ROOT / "sectors.yaml").read_text())["sectors"]


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Portfolio research dashboard</title>
<style>
:root {
  --bg: #f6f7f9; --panel: #ffffff; --text: #1b1f24; --muted: #5d6673; --line: #e3e6ea;
  --accent: #2f5bd3; --up: #0f7b4b; --down: #c0362c; --chip: #eef1f5;
}
@media (prefers-color-scheme: dark) {
  :root { --bg: #111418; --panel: #191d22; --text: #e7eaee; --muted: #9aa3ad; --line: #2a3038;
          --accent: #7c9cff; --up: #4cc38a; --down: #f0786d; --chip: #222830; }
}
* { box-sizing: border-box; }
body { margin: 0; font: 15px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
       background: var(--bg); color: var(--text); }
header { padding: 20px 28px; border-bottom: 1px solid var(--line); background: var(--panel);
         display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
header h1 { margin: 0; font-size: 20px; }
header .meta { color: var(--muted); font-size: 13px; }
.layout { display: grid; grid-template-columns: 220px 1fr; min-height: calc(100vh - 70px); }
nav { border-right: 1px solid var(--line); padding: 16px 12px; background: var(--panel); }
nav h2 { font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 4px 8px 10px; }
nav a { display: block; padding: 8px 10px; border-radius: 8px; color: var(--text); text-decoration: none; font-size: 14px; }
nav a:hover { background: var(--chip); }
nav a.active { background: var(--accent); color: #fff; }
nav a .tag { float: right; font-size: 11px; opacity: .8; }
main { padding: 24px 32px 64px; max-width: 980px; min-width: 0; }
.card { overflow-wrap: anywhere; }
.card table { display: block; overflow-x: auto; }
.tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 12px; margin-bottom: 24px; }
.tile { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px;
        text-decoration: none; color: inherit; }
.tile:hover { border-color: var(--accent); }
.tile .t { font-weight: 600; font-size: 14px; }
.tile .n { color: var(--muted); font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tile .p { font-size: 22px; font-weight: 650; margin-top: 4px; font-variant-numeric: tabular-nums; }
.up { color: var(--up); } .down { color: var(--down); } .flat { color: var(--muted); }
.card { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 8px 28px 20px; }
.card h1 { font-size: 22px; } .card h2 { font-size: 18px; margin-top: 28px; padding-top: 12px; border-top: 1px solid var(--line); }
.card h2:first-of-type { border-top: 0; }
.card a { color: var(--accent); }
.card blockquote { margin: 12px 0; padding: 8px 14px; border-left: 3px solid var(--accent); background: var(--chip); border-radius: 0 8px 8px 0; color: var(--muted); }
.card hr { border: 0; border-top: 1px solid var(--line); }
.card table, table.history { border-collapse: collapse; width: 100%; font-size: 14px; }
.card th, .card td, table.history th, table.history td { border-bottom: 1px solid var(--line); padding: 6px 8px; text-align: left; }
table.history td.num, table.history th.num { text-align: right; font-variant-numeric: tabular-nums; }
.section-title { font-size: 13px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 28px 0 10px; }
.empty { color: var(--muted); padding: 40px; text-align: center; }
nav h2 + div { margin-bottom: 18px; }
.mood { display: flex; gap: 14px; align-items: flex-start; }
.chip { display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 600; background: var(--chip); color: var(--muted); white-space: nowrap; }
.chip.up { background: color-mix(in srgb, var(--up) 16%, transparent); color: var(--up); }
.chip.down { background: color-mix(in srgb, var(--down) 16%, transparent); color: var(--down); }
.heat { display: grid; grid-template-columns: repeat(auto-fill, minmax(165px, 1fr)); gap: 10px; }
.cell { border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; background: var(--panel); cursor: pointer; }
.cell .nm { font-weight: 600; font-size: 13px; line-height: 1.3; min-height: 34px; }
.cell .etf { color: var(--muted); font-size: 11px; }
.cell .call { font-size: 20px; font-weight: 650; font-variant-numeric: tabular-nums; margin-top: 2px; }
.cell .res { font-size: 12px; color: var(--muted); margin-top: 2px; font-variant-numeric: tabular-nums; }
.ok { color: var(--up); font-weight: 700; } .bad { color: var(--down); font-weight: 700; }
.banner { background: var(--chip); border-radius: 10px; padding: 10px 14px; margin-bottom: 14px; font-size: 14px; }
table.grid { border-collapse: collapse; width: 100%; font-size: 14px; }
table.grid th, table.grid td { border-bottom: 1px solid var(--line); padding: 8px; text-align: left; vertical-align: top; }
table.grid th { font-size: 12px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }
table.grid td.num, table.grid th.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
tr.hl td { background: color-mix(in srgb, var(--accent) 10%, transparent); }
.event { padding: 10px 0; border-bottom: 1px solid var(--line); } .event:last-child { border-bottom: 0; }
.event .imp { margin-top: 6px; display: flex; gap: 6px; flex-wrap: wrap; }
details summary { cursor: pointer; color: var(--accent); }
.headlines li { margin: 2px 0; font-size: 14px; } .headlines .o { color: var(--muted); font-size: 12px; }
.note { color: var(--muted); font-size: 13px; }
.synopsis { border-left: 4px solid var(--accent); }
.synopsis ul { padding-left: 20px; } .synopsis li { margin: 6px 0; }
a.jump { color: var(--accent); white-space: nowrap; font-size: 13px; margin-left: 4px; }
@media (max-width: 760px) { .layout { grid-template-columns: 1fr; } nav { border-right: 0; border-bottom: 1px solid var(--line); }
  nav a { display: inline-block; } nav a .tag { float: none; margin-left: 6px; } main { padding: 16px; } .card { padding: 4px 16px 16px; } }
</style>
</head>
<body>
<header>
  <h1>Portfolio research</h1>
  <span class="meta">last built __BUILT__ · informational only, not financial advice</span>
</header>
<div class="layout">
  <nav><h2>Sector outlook</h2><div id="olist"></div><h2>Holdings reports</h2><div id="list"></div></nav>
  <main id="main"></main>
</div>
<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById("data").textContent);
const reports = DATA.reports, outlooks = DATA.outlooks, cards = DATA.scorecards, sectors = DATA.sectors;
const sectorName = id => (sectors.find(s => s.id === id) || {name: id}).name;
const sectorEtf = id => (sectors.find(s => s.id === id) || {}).etf || "";
const cardFor = d => cards.find(c => c.outlook_date === d);
const arrow = d => d === "up" ? "▲" : d === "down" ? "▼" : "●";
const dirCls = d => d === "up" ? "up" : d === "down" ? "down" : "flat";
const safeUrl = u => /^https?:/.test(u || "") ? u : "#";
const fmtDate = d => new Date(d + "T12:00:00").toLocaleDateString(undefined, {day: "numeric", month: "short", year: "numeric"});
const cls = p => p == null ? "flat" : p > 0 ? "up" : p < 0 ? "down" : "flat";
const fmtPct = p => p == null ? "–" : (p > 0 ? "+" : p < 0 ? "−" : "") + Math.abs(p).toFixed(1) + "%";
const esc = s => s.replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));

function historyTable() {
  if (reports.length < 2) return "";
  const tickers = [...new Set(reports.flatMap(r => r.moves.map(m => m.ticker)))];
  const cols = reports.slice(0, 8);
  const head = cols.map(r => `<th class="num">${fmtDate(r.date)}</th>`).join("");
  const rows = tickers.map(t => "<tr><td><b>" + esc(t) + "</b></td>" + cols.map(r => {
    const m = r.moves.find(x => x.ticker === t);
    const p = m ? m.pct : null;
    return `<td class="num ${cls(p)}">${fmtPct(p)}</td>`;
  }).join("") + "</tr>").join("");
  return `<div class="section-title">Weekly move history</div>
    <div class="card" style="padding:8px 16px"><table class="history"><tr><th>Asset</th>${head}</tr>${rows}</table></div>`;
}

function heatStyle(c) {
  if (c.direction === "neutral") return "";
  const a = Math.round(8 + (c.probability - 50) / 45 * 30);
  const v = c.direction === "up" ? "--up" : "--down";
  return `background: color-mix(in srgb, var(${v}) ${a}%, var(--panel)); border-color: color-mix(in srgb, var(${v}) 40%, var(--line));`;
}

function synopsisView(o) {
  const card = cardFor(o.date);
  const res = id => card ? card.results.find(r => r.sector_id === id) : null;
  const group = dir => o.sectors.filter(c => c.direction === dir).sort((a, b) => b.probability - a.probability);
  const item = c => {
    const r = res(c.sector_id);
    const mark = r && r.correct !== null ? ` <span class="${r.correct ? "ok" : "bad"}">${r.correct ? "✓" : "✗"} ${fmtPct(r.move)}</span>` : "";
    return `${esc(sectorName(c.sector_id))} (${c.probability}%)${mark}`;
  };
  const line = (label, cls, list) => list.length ? `<li><b class="${cls}">${label}:</b> ${list.map(item).join(", ")}</li>` : "";
  const mood = o.market_mood || {};
  const firstSentence = (mood.summary || "").split(/(?<=\.)\s/)[0];
  const drivers = (o.key_events || []).map(e => esc(e.event.replace(/\s*\([\d,\s]+\)/g, "").split(/:\s|;\s/)[0])).join("; ");
  const probs = o.sectors.map(c => c.probability);
  const avg = probs.length ? probs.reduce((a, b) => a + b, 0) / probs.length : 0;
  const confidence = avg < 58 ? "Almost every probability is in the 50s: the system is saying honestly that the signals are weak or mixed."
    : avg < 68 ? "Probabilities are mostly in the 50s and 60s: some clear signals, but plenty of uncertainty."
    : "Several high-confidence calls: the news points strongly one way this week.";
  const scored = cards.length ? `It has ${cards.length} scored week(s) so far — see Track record.` : "There is no track record yet, so treat these as uncalibrated.";
  let h = `<div class="section-title" id="synopsis">Synopsis · what it says for Monday and Tuesday</div><div class="card synopsis" style="padding:14px 24px">`;
  h += `<p><b>Overall mood: <span class="${dirCls(mood.direction)}">${esc(mood.direction || "?")}</span>.</b> ${esc(firstSentence)}</p><ul>`;
  h += line("Leaning down", "down", group("down")) + line("Leaning up", "up", group("up")) + line("No clear direction", "flat", group("neutral"));
  h += `</ul>`;
  if (drivers) h += `<p><b>Main drivers:</b> ${drivers}.</p>`;
  if (card) h += `<p><b>Result:</b> ${card.summary.correct} of ${card.summary.scored} calls were right (${card.summary.hit_rate}%), while the S&amp;P 500 moved ${fmtPct(card.benchmark_move)}.</p>`;
  h += `<p class="note"><b>How to read it:</b> ${confidence} ${scored} Informational analysis, not trading advice.</p></div>`;
  return h;
}

function outlookView(o) {
  const card = cardFor(o.date);
  const res = id => card ? card.results.find(r => r.sector_id === id) : null;
  const mood = o.market_mood || {};
  let h = `<div class="section-title">Outlook from ${fmtDate(o.date)} · Friday close → Tuesday close</div>`;
  h += `<div class="card" style="padding:16px 20px"><div class="mood"><span class="chip ${dirCls(mood.direction)}">Market: ${esc(mood.direction || "?")}</span><div>${esc(mood.summary || "")} <a href="#" class="jump">Plain-English summary ↓</a></div></div></div>`;
  if (card) {
    h += `<div class="section-title">Result</div><div class="banner"><b>${card.summary.correct} of ${card.summary.scored} calls right (${card.summary.hit_rate}%)</b> · S&amp;P 500 ${fmtPct(card.benchmark_move)} from ${fmtDate(card.window.base)} to ${fmtDate(card.window.tuesday)} · Brier score ${card.summary.brier} (lower is better; 0.25 = coin flip)</div>`;
  } else {
    h += `<div class="banner">Not scored yet. The scorecard runs after Tuesday's close.</div>`;
  }
  h += `<div class="section-title">Sector calls · probability the call is right</div><div class="heat">` + o.sectors.map((c, i) => {
    const r = res(c.sector_id);
    const result = r && r.correct !== null ? `<div class="res">actual ${fmtPct(r.move)} <span class="${r.correct ? "ok" : "bad"}">${r.correct ? "✓" : "✗"}</span></div>` : "";
    return `<div class="cell" style="${heatStyle(c)}" data-row="${i}"><div class="nm">${esc(sectorName(c.sector_id))}</div><div class="etf">${esc(sectorEtf(c.sector_id))}</div>
      <div class="call ${dirCls(c.direction)}">${arrow(c.direction)} ${c.probability}%</div>${result}</div>`;
  }).join("") + `</div>`;
  h += `<div class="section-title">Why · click a sector above to jump here</div><div class="card" style="padding:4px 12px; overflow-x:auto"><table class="grid">
    <tr><th>Sector</th><th>Call</th><th>Drivers</th><th>Watch</th><th>What would change it</th></tr>` +
    o.sectors.map((c, i) => `<tr id="row${i}"><td><b>${esc(sectorName(c.sector_id))}</b></td>
      <td class="num ${dirCls(c.direction)}">${arrow(c.direction)} ${esc(c.direction)} ${c.probability}%</td>
      <td>${esc(c.drivers)}</td><td>${c.watch.map(esc).join(", ")}</td><td class="note">${esc(c.what_would_change)}</td></tr>`).join("") + `</table></div>`;
  h += `<div class="section-title">Key events</div><div class="card" style="padding:4px 20px">` + (o.key_events || []).map(e =>
    `<div class="event"><span class="chip">${esc(e.category.replace(/_/g, " "))}</span> ${esc(e.event)}
      <div class="imp">${e.impacts.map(i => `<span class="chip ${dirCls(i.direction)}" title="${esc(i.reason)}">${arrow(i.direction)} ${esc(sectorName(i.sector_id))} · ${esc(i.strength)}</span>`).join("")}</div></div>`).join("") + `</div>`;
  if (o.caveats) h += `<div class="section-title">Caveats</div><div class="card note" style="padding:12px 20px">${esc(o.caveats)}</div>`;
  h += `<div class="section-title">Headlines read (${o.headlines.length})</div><div class="card" style="padding:12px 20px"><details><summary>Show all headlines</summary><ol class="headlines">` +
    o.headlines.map(x => `<li><a target="_blank" rel="noopener" href="${esc(safeUrl(x.link))}">${esc(x.title)}</a> <span class="o">${esc(x.outlet || "")}</span></li>`).join("") + `</ol></details></div>`;
  h += synopsisView(o);
  return h;
}

function trackView() {
  let h = `<div class="section-title">Track record</div>`;
  if (!cards.length) return h + `<div class="card empty">No scored weeks yet. The first scorecard appears after the first outlook's Tuesday close.</div>` + lessonsBlock();
  const all = cards.flatMap(c => c.results.filter(r => r.correct !== null));
  const hit = all.filter(r => r.correct).length;
  h += `<div class="banner"><b>Overall: ${hit} of ${all.length} calls right (${(hit / all.length * 100).toFixed(1)}%)</b> over ${cards.length} week(s). Small samples are noisy, so give it 8–12 weeks before trusting the numbers.</div>`;
  h += `<div class="card" style="padding:4px 12px; overflow-x:auto"><table class="grid"><tr><th>Outlook</th><th class="num">Right</th><th class="num">Hit rate</th><th class="num">Brier</th><th class="num">S&amp;P 500</th></tr>` +
    cards.map(c => `<tr><td><a href="#outlook/${c.outlook_date}">${fmtDate(c.outlook_date)}</a></td><td class="num">${c.summary.correct}/${c.summary.scored}</td><td class="num">${c.summary.hit_rate}%</td><td class="num">${c.summary.brier}</td><td class="num ${cls(c.benchmark_move)}">${fmtPct(c.benchmark_move)}</td></tr>`).join("") + `</table></div>`;
  const buckets = [[50, 59], [60, 69], [70, 79], [80, 95]].map(([lo, hi]) => {
    const rs = all.filter(r => r.probability >= lo && r.probability <= hi);
    return {lo, hi, n: rs.length, rate: rs.length ? rs.filter(r => r.correct).length / rs.length * 100 : null};
  });
  h += `<div class="section-title">Calibration · when it says X%, is it right X% of the time?</div><div class="card" style="padding:4px 12px"><table class="grid"><tr><th>Stated probability</th><th class="num">Calls</th><th class="num">Actually right</th></tr>` +
    buckets.map(b => `<tr><td>${b.lo}–${b.hi}%</td><td class="num">${b.n}</td><td class="num">${b.rate == null ? "–" : b.rate.toFixed(0) + "%"}</td></tr>`).join("") + `</table></div>`;
  const bySector = sectors.map(s => {
    const rs = all.filter(r => r.sector_id === s.id);
    return {s, n: rs.length, k: rs.filter(r => r.correct).length};
  }).filter(x => x.n).sort((a, b) => b.k / b.n - a.k / a.n);
  h += `<div class="section-title">By sector</div><div class="card" style="padding:4px 12px"><table class="grid"><tr><th>Sector</th><th class="num">Right</th><th class="num">Hit rate</th></tr>` +
    bySector.map(x => `<tr><td>${esc(x.s.name)}</td><td class="num">${x.k}/${x.n}</td><td class="num">${(x.k / x.n * 100).toFixed(0)}%</td></tr>`).join("") + `</table></div>`;
  return h + lessonsBlock();
}

function lessonsBlock() {
  return `<div class="section-title">Lessons learned · read by every new outlook</div><div class="card">${DATA.lessons_html || "<p class='note'>No lessons yet. They are written after each scorecard.</p>"}</div>`;
}

function reportView(r) {
  const tiles = r.moves.map((m, i) =>
    `<a class="tile" href="#report/${r.date}" data-sec="${i}"><div class="t">${esc(m.ticker)}</div><div class="n">${esc(m.name)}</div>
     <div class="p ${cls(m.pct)}">${fmtPct(m.pct)}</div></a>`).join("");
  return (tiles ? `<div class="section-title">Week ending ${fmtDate(r.date)} · price move</div><div class="tiles">${tiles}</div>` : "") +
    (r === reports[0] ? historyTable() : "") +
    `<div class="section-title">Full report</div><div class="card" id="report">${r.html}</div>`;
}

function render() {
  const list = document.getElementById("list"), olist = document.getElementById("olist"), main = document.getElementById("main");
  let [kind, date] = location.hash.slice(1).split("/");
  if (!kind) kind = outlooks.length ? "outlook" : "report";
  const o = kind === "outlook" ? (outlooks.find(x => x.date === date) || outlooks[0]) : null;
  const r = kind === "report" ? (reports.find(x => x.date === date) || reports[0]) : null;
  olist.innerHTML = outlooks.map((x, i) => `<a href="#outlook/${x.date}" class="${x === o ? "active" : ""}">${fmtDate(x.date)}${i === 0 ? '<span class="tag">latest</span>' : ""}</a>`).join("") +
    `<a href="#track" class="${kind === "track" ? "active" : ""}">Track record &amp; lessons</a>`;
  list.innerHTML = reports.map((x, i) => `<a href="#report/${x.date}" class="${x === r ? "active" : ""}">${fmtDate(x.date)}${i === 0 ? '<span class="tag">latest</span>' : ""}</a>`).join("") || '<span class="note" style="padding:0 10px">None yet</span>';
  if (kind === "track") main.innerHTML = trackView();
  else if (o) main.innerHTML = outlookView(o);
  else if (r) main.innerHTML = reportView(r);
  else main.innerHTML = '<div class="empty">Nothing here yet. Outlooks and reports appear after the workflows run.</div>';
  main.querySelectorAll("a.jump").forEach(el => el.addEventListener("click", e => {
    e.preventDefault();
    const t = document.getElementById("synopsis");
    if (t) t.scrollIntoView({behavior: "smooth"});
  }));
  main.querySelectorAll(".cell").forEach(el => el.addEventListener("click", () => {
    const row = document.getElementById("row" + el.dataset.row);
    main.querySelectorAll("tr.hl").forEach(t => t.classList.remove("hl"));
    if (row) { row.classList.add("hl"); row.scrollIntoView({behavior: "smooth", block: "center"}); }
  }));
  main.querySelectorAll(".tile").forEach(el => el.addEventListener("click", e => {
    e.preventDefault();
    const m = r.moves[+el.dataset.sec];
    const h = [...main.querySelectorAll("#report h2")].find(h => h.textContent.includes("(" + m.ticker + ")"));
    if (h) h.scrollIntoView({behavior: "smooth"});
  }));
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", render);
render();
</script>
</body>
</html>
"""


def main() -> None:
    import datetime

    reports = load_reports()
    outlooks = load_outlooks()
    bundle = {
        "reports": reports,
        "outlooks": outlooks,
        "scorecards": load_json_dir(SCORECARDS),
        "sectors": load_sectors(),
        "lessons_html": md_to_html(LESSONS.read_text()) if LESSONS.exists() else "",
    }
    data = json.dumps(bundle).replace("</", "<\\/")  # keep it safe inside <script>
    page = (PAGE.replace("__DATA__", data)
                .replace("__BUILT__", html.escape(datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y %H:%M UTC"))))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page)
    print(f"Dashboard built: {OUT} ({len(reports)} report(s), {len(outlooks)} outlook(s))")


if __name__ == "__main__":
    main()
