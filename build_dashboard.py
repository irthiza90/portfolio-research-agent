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
COMOVE = ROOT / "ai_comove.json"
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


def load_chains() -> dict:
    import yaml
    path = ROOT / "supply_chains.yaml"
    if not path.exists():
        return {"as_of": "", "chains": []}
    data = yaml.safe_load(path.read_text())
    for c in data["chains"]:  # tickers like 005930.KS must stay strings
        for st in c["stages"]:
            for g in st["groups"]:
                for co in g["companies"]:
                    co["t"] = str(co["t"])
        for r in c["ripples"]:
            r["up"], r["down"] = [str(t) for t in r["up"]], [str(t) for t in r["down"]]
    return data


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
main { padding: 24px 32px 64px; width: 100%; max-width: 1680px; min-width: 0; }
.card { overflow-wrap: anywhere; }
.card table { display: block; overflow-x: auto; }
.tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 12px; margin-bottom: 24px; }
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
.heat { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px; }
.cell { border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; background: var(--panel); cursor: pointer; }
.cell .nm { font-weight: 600; font-size: 14px; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cell .etf { color: var(--muted); font-size: 11px; }
.cell .call { font-size: 20px; font-weight: 650; font-variant-numeric: tabular-nums; margin-top: 2px; }
.cell .res { font-size: 12px; color: var(--muted); margin-top: 2px; font-variant-numeric: tabular-nums; }
.ok { color: var(--up); font-weight: 700; } .bad { color: var(--down); font-weight: 700; }
.banner { background: var(--chip); border-radius: 10px; padding: 10px 14px; margin-bottom: 14px; font-size: 14px; }
table.grid { border-collapse: collapse; width: 100%; font-size: 14px; }
table.grid th, table.grid td { border-bottom: 1px solid var(--line); padding: 8px; text-align: left; vertical-align: top; }
table.grid td:first-child { white-space: nowrap; }
table.grid th { font-size: 12px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }
table.grid td.num, table.grid th.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
tr.hl td { background: color-mix(in srgb, var(--accent) 10%, transparent); }
.event { padding: 10px 0; border-bottom: 1px solid var(--line); } .event:last-child { border-bottom: 0; }
.event .imp { margin-top: 6px; display: flex; gap: 6px; flex-wrap: wrap; }
details summary { cursor: pointer; color: var(--accent); }
.headlines li { margin: 2px 0; font-size: 14px; } .headlines .o { color: var(--muted); font-size: 12px; }
.note { color: var(--muted); font-size: 13px; }
.synopsis { border-left: 4px solid var(--accent); }
.tabs { display: flex; gap: 6px; flex-wrap: wrap; }
.tabs a { padding: 7px 14px; border-radius: 999px; border: 1px solid var(--line); color: var(--text); text-decoration: none; font-size: 14px; font-weight: 600; }
.tabs a:hover { border-color: var(--accent); }
.tabs a.active { background: var(--accent); border-color: var(--accent); color: #fff; }
.chain-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 12px; }
.chain-card { display: block; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px; color: inherit; text-decoration: none; }
.chain-card:hover { border-color: var(--accent); }
.chain-card h3 { margin: 0 0 6px; font-size: 16px; display: flex; justify-content: space-between; gap: 8px; align-items: center; }
.chain-card p { margin: 0; color: var(--muted); font-size: 13px; }
.flow { display: flex; gap: 6px; align-items: stretch; }
.stage { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 10px; }
.stage-h { font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); font-weight: 700; text-align: center; padding: 6px; border-radius: 8px; background: var(--chip); }
.stage.core .stage-h { background: var(--accent); color: #fff; }
.arrow { align-self: center; color: var(--muted); font-size: 22px; padding: 0 2px; }
.grp { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; }
.stage.core .grp { border-color: var(--accent); border-width: 2px; }
.grp .c { font-weight: 650; font-size: 14px; } .grp .w { color: var(--muted); font-size: 12px; margin: 2px 0 8px; }
.tks { display: flex; flex-wrap: wrap; gap: 5px; }
.tk { display: inline-flex; gap: 5px; align-items: baseline; padding: 3px 8px; border-radius: 7px; background: var(--chip); font-size: 12px; white-space: nowrap; }
.tk b { font-size: 12px; } .tk span { color: var(--muted); }
a.tk { text-decoration: none; color: inherit; } a.tk:hover { outline: 1px solid var(--accent); }
.knock { margin-top: 6px; display: flex; gap: 6px; flex-wrap: wrap; align-items: baseline; }
.knock .lbl { font-size: 12px; color: var(--muted); font-weight: 700; }
.tk.hit { outline: 2px solid var(--accent); background: color-mix(in srgb, var(--accent) 15%, var(--panel)); }
.tk.up { background: color-mix(in srgb, var(--up) 15%, var(--panel)); } .tk.up b { color: var(--up); }
.tk.down { background: color-mix(in srgb, var(--down) 15%, var(--panel)); } .tk.down b { color: var(--down); }
.ripples { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 12px; }
.ripple { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px; }
.ripple .if { font-weight: 650; margin-bottom: 8px; } .ripple .row { display: flex; gap: 8px; align-items: baseline; margin: 6px 0; }
.ripple .lbl { font-size: 12px; font-weight: 700; width: 52px; flex: none; }
input.search { width: 100%; max-width: 520px; padding: 10px 14px; border-radius: 10px; border: 1px solid var(--line); background: var(--panel); color: var(--text); font-size: 15px; }
.results li { margin: 4px 0; font-size: 14px; }
.flow.wide { overflow-x: auto; padding-bottom: 8px; } .flow.wide .stage { min-width: 190px; } .flow.wide .tk { white-space: normal; }
.tk.priv { background: transparent; border: 1px dashed var(--line); } .tk.priv span { font-style: italic; }
.cm td { vertical-align: middle; } .cmbar { display: inline-block; height: 10px; border-radius: 5px; background: var(--accent); vertical-align: middle; margin-right: 8px; }
@media (max-width: 1000px) { .flow.wide .stage { min-width: 0; } .flow { flex-direction: column; } .arrow { transform: rotate(90deg); } }
.synopsis ul { padding-left: 20px; } .synopsis li { margin: 6px 0; }
@media (max-width: 760px) { .layout { grid-template-columns: 1fr; } nav { border-right: 0; border-bottom: 1px solid var(--line); }
  nav a { display: inline-block; } nav a .tag { float: none; margin-left: 6px; } main { padding: 16px; } .card { padding: 4px 16px 16px; } }
</style>
</head>
<body>
<header>
  <h1>Portfolio research</h1>
  <nav class="tabs" id="tabs"></nav>
  <span class="meta">last built __BUILT__ · informational only, not financial advice</span>
</header>
<div class="layout">
  <nav><h2>Sector outlook</h2><div id="olist"></div><h2>Supply chains</h2><div id="clist"></div><h2>Holdings reports</h2><div id="list"></div></nav>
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
  let h = `<div class="card synopsis" style="padding:14px 24px">`;
  h += `<p><b>Overall mood: <span class="${dirCls(mood.direction)}">${esc(mood.direction || "?")}</span>.</b> ${esc(firstSentence)}</p><ul>`;
  h += line("Leaning down", "down", group("down")) + line("Leaning up", "up", group("up")) + line("No clear direction", "flat", group("neutral"));
  h += `</ul>`;
  if (drivers) h += `<p><b>Main drivers:</b> ${drivers}.</p>`;
  const knocks = {};
  (o.key_events || []).forEach(e => (e.knock_on || []).forEach(k => { knocks[k.ticker + k.direction] = k; }));
  const kl = Object.values(knocks);
  if (kl.length) h += `<p><b>Knock-on effects to watch (supply chain):</b></p><div class="knock">${kl.map(knockChip).join("")}</div>`;
  if (card) h += `<p><b>Result:</b> ${card.summary.correct} of ${card.summary.scored} calls were right (${card.summary.hit_rate}%), while the S&amp;P 500 moved ${fmtPct(card.benchmark_move)}.</p>`;
  h += `<p class="note"><b>How to read it:</b> ${confidence} ${scored} Informational analysis, not trading advice.</p></div>`;
  return h;
}

function outlookView(o) {
  const card = cardFor(o.date);
  const res = id => card ? card.results.find(r => r.sector_id === id) : null;
  const mood = o.market_mood || {};
  let h = `<div class="section-title">Outlook from ${fmtDate(o.date)} · what it says for Monday and Tuesday (Friday close → Tuesday close)</div>`;
  h += synopsisView(o);
  h += `<div class="section-title">Market picture</div><div class="card" style="padding:16px 20px"><div class="mood"><span class="chip ${dirCls(mood.direction)}">Market: ${esc(mood.direction || "?")}</span><div>${esc(mood.summary || "")}</div></div></div>`;
  if (card) {
    h += `<div class="section-title">Result</div><div class="banner"><b>${card.summary.correct} of ${card.summary.scored} calls right (${card.summary.hit_rate}%)</b> · S&amp;P 500 ${fmtPct(card.benchmark_move)} from ${fmtDate(card.window.base)} to ${fmtDate(card.window.tuesday)} · Brier score ${card.summary.brier} (lower is better; 0.25 = coin flip)</div>`;
  } else {
    h += `<div class="banner">Not scored yet. The scorecard runs after Tuesday's close.</div>`;
  }
  h += `<div class="section-title">Sector calls · probability the call is right</div><div class="heat">` + o.sectors.map((c, i) => {
    const r = res(c.sector_id);
    const result = r && r.correct !== null ? `<div class="res">actual ${fmtPct(r.move)} <span class="${r.correct ? "ok" : "bad"}">${r.correct ? "✓" : "✗"}</span></div>` : "";
    return `<div class="cell" style="${heatStyle(c)}" data-row="${i}"><div class="nm" title="${esc(sectorName(c.sector_id))}">${esc(sectorName(c.sector_id))}</div><div class="etf">${esc(sectorEtf(c.sector_id))}</div>
      <div class="call ${dirCls(c.direction)}">${arrow(c.direction)} ${c.probability}%</div>${result}</div>`;
  }).join("") + `</div>`;
  h += `<div class="section-title">Why · click a sector above to jump here</div><div class="card" style="padding:4px 12px; overflow-x:auto"><table class="grid">
    <tr><th>Sector</th><th>Call</th><th>Drivers</th><th>Watch</th><th>What would change it</th></tr>` +
    o.sectors.map((c, i) => `<tr id="row${i}"><td><b>${esc(sectorName(c.sector_id))}</b></td>
      <td class="num ${dirCls(c.direction)}">${arrow(c.direction)} ${esc(c.direction)} ${c.probability}%</td>
      <td>${esc(c.drivers)}</td><td>${c.watch.map(esc).join(", ")}</td><td class="note">${esc(c.what_would_change)}</td></tr>`).join("") + `</table></div>`;
  h += `<div class="section-title">Key events</div><div class="card" style="padding:4px 20px">` + (o.key_events || []).map(e =>
    `<div class="event"><span class="chip">${esc(e.category.replace(/_/g, " "))}</span> ${esc(e.event)}
      <div class="imp">${e.impacts.map(i => `<span class="chip ${dirCls(i.direction)}" title="${esc(i.reason)}">${arrow(i.direction)} ${esc(sectorName(i.sector_id))} · ${esc(i.strength)}</span>`).join("")}</div>
      ${(e.knock_on || []).length ? `<div class="knock"><span class="lbl">Knock-on via supply chain:</span>${e.knock_on.map(knockChip).join("")}</div>
      <ul class="note" style="margin:4px 0 0; padding-left:18px">${e.knock_on.map(k => `<li><b>${esc(k.ticker)}</b>: ${esc(k.reason)}</li>`).join("")}</ul>` : ""}</div>`).join("") + `</div>`;
  if (o.caveats) h += `<div class="section-title">Caveats</div><div class="card note" style="padding:12px 20px">${esc(o.caveats)}</div>`;
  h += `<div class="section-title">Headlines read (${o.headlines.length})</div><div class="card" style="padding:12px 20px"><details><summary>Show all headlines</summary><ol class="headlines">` +
    o.headlines.map(x => `<li><a target="_blank" rel="noopener" href="${esc(safeUrl(x.link))}">${esc(x.title)}</a> <span class="o">${esc(x.outlet || "")}</span></li>`).join("") + `</ol></details></div>`;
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

const CH = DATA.chains || {chains: []};
const allCompanies = () => {
  const map = {};
  CH.chains.forEach(c => c.stages.forEach(st => st.groups.forEach(g => g.companies.forEach(co => {
    (map[co.t] = map[co.t] || {t: co.t, n: co.n, where: []}).where.push({chain: c, stage: st.stage, group: g.component});
  }))));
  return map;
};
const coName = t => (allCompanies()[t] || {}).n || "";
const chainLink = t => { const c = allCompanies()[t]; return c ? `#chains/${c.where[0].chain.id}/${encodeURIComponent(t)}` : null; };
function knockChip(k) {
  const href = chainLink(k.ticker), name = coName(k.ticker);
  const inner = `<b>${esc(k.ticker)}</b>${name ? `<span>${esc(name)}</span>` : ""}`;
  return href ? `<a class="tk ${dirCls(k.direction)}" href="${href}" title="${esc(k.reason)}">${arrow(k.direction)} ${inner}</a>`
              : `<span class="tk ${dirCls(k.direction)}" title="${esc(k.reason)}">${arrow(k.direction)} ${inner}</span>`;
}
const CM = DATA.comove;
const cmTip = t => { const v = CM && CM.tickers[t]; return v ? ` · moves with NVIDIA: ${v.corr_nvda.toFixed(2)}` + (v.deepseek != null ? ` · DeepSeek day: ${v.deepseek > 0 ? "+" : ""}${v.deepseek}%` : "") : ""; };
const tkChip = (t, n, extra = "", tip = "") => `<span class="tk ${extra}" title="${esc((n || "") + tip)}"><b>${esc(t)}</b>${n ? `<span>${esc(n)}</span>` : ""}</span>`;
const latestCall = sectorId => {
  const o = outlooks[0];
  const c = o && o.sectors.find(s => s.sector_id === sectorId);
  return c ? `<span class="chip ${dirCls(c.direction)}" title="Latest sector outlook (${fmtDate(o.date)})">${arrow(c.direction)} ${esc(c.direction)} ${c.probability}%</span>` : "";
};

function chainsIndex() {
  let h = `<div class="section-title">Supply chains · who supplies whom</div>
    <div class="card" style="padding:14px 20px"><p style="margin:0 0 10px">Each chain shows the companies behind a sector, from raw materials through suppliers to the core companies and their customers, plus <b>ripple effects</b>: if something happens in one part of the chain, who tends to benefit and who gets hurt. The badge shows the latest sector-outlook call.</p>
    <input class="search" id="q" placeholder="Find a company or ticker, e.g. NVDA, Goodyear, lithium…" autocomplete="off"><ul class="results" id="results"></ul>
    <p class="note" style="margin:6px 0 0">Reference data compiled ${esc(CH.as_of || "")}. Supply relationships change, so check before relying on them. Not trading advice.</p></div>`;
  h += `<div class="section-title">Chains</div><div class="chain-cards">` + CH.chains.map(c => {
    const n = new Set(c.stages.flatMap(st => st.groups.flatMap(g => g.companies.map(co => co.t)))).size;
    return `<a class="chain-card" href="#chains/${c.id}"><h3>${esc(c.name)} ${latestCall(c.sector_id)}</h3><p>${esc(c.summary)}</p><p style="margin-top:8px"><b>${n}</b> companies · ${c.ripples.length} ripple effects</p></a>`;
  }).join("") + `</div>`;
  return h;
}

function wireSearch() {
  const q = document.getElementById("q"), out = document.getElementById("results");
  if (!q) return;
  const all = Object.values(allCompanies());
  q.addEventListener("input", () => {
    const term = q.value.trim().toLowerCase();
    if (term.length < 2) { out.innerHTML = ""; return; }
    const hits = [];
    all.forEach(co => co.where.forEach(w => {
      if (co.t.toLowerCase().includes(term) || co.n.toLowerCase().includes(term) || w.group.toLowerCase().includes(term))
        hits.push(`<li>${tkChip(co.t, co.n)} → <a href="#chains/${w.chain.id}/${encodeURIComponent(co.t)}">${esc(w.chain.name)}</a> › ${esc(w.stage)} › ${esc(w.group)}</li>`);
    }));
    out.innerHTML = hits.slice(0, 40).join("") || `<li class="note">No match.</li>`;
  });
  q.focus();
}

function comoveSection(c) {
  const pct = v => v == null ? "–" : `<span class="${v < 0 ? "down" : "up"}">${v > 0 ? "+" : ""}${v.toFixed(1)}%</span>`;
  const avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  const rows = c.stages.map(st => {
    const ts = [...new Set(st.groups.flatMap(g => g.companies.map(co => co.t)))].filter(t => CM.tickers[t]);
    const corr = avg(ts.filter(t => t !== "NVDA").map(t => CM.tickers[t].corr_nvda));
    const dsl = ts.filter(t => CM.tickers[t].deepseek != null);
    const worst = dsl.sort((a, b) => CM.tickers[a].deepseek - CM.tickers[b].deepseek)[0];
    return `<tr><td><b>${esc(st.stage)}</b></td>
      <td>${corr == null ? "–" : `<span class="cmbar" style="width:${Math.max(2, corr * 120)}px"></span>${corr.toFixed(2)}`}</td>
      <td>${pct(avg(dsl.map(t => CM.tickers[t].deepseek)))}</td>
      <td>${worst ? `${tkChip(worst, coName(worst))} ${pct(CM.tickers[worst].deepseek)}` : "–"}</td></tr>`;
  }).join("");
  return `<div class="section-title">Do they fall together? · measured from real prices</div>
    <div class="card" style="padding:14px 20px">
    <p style="margin:0 0 10px"><b>Moves with NVIDIA</b> runs from 0 (no link) to 1 (moves in lockstep), using daily price changes over the ${esc(CM.period.replace(", daily returns", ""))}. <b>DeepSeek day</b> is 27 Jan 2025, when a cheap Chinese AI model made investors doubt how many chips and how much power AI needs. The S&P 500 fell ${Math.abs(CM.deepseek_spy)}% that day.</p>
    <table class="cm"><thead><tr><th>Floor of the stack</th><th>Moves with NVIDIA (average)</th><th>DeepSeek day (average)</th><th>Biggest faller</th></tr></thead><tbody>${rows}</tbody></table>
    <p class="note" style="margin:10px 0 0">Reading it: the middle floors (chip making, hardware, power, neoclouds) move most with NVIDIA and fell hardest on DeepSeek day. Software and the companies that pay for AI barely moved, and firms AI might replace tend to move the opposite way. Hover any company above for its own figures. Measured ${esc(fmtDate(CM.as_of))}; re-run <code>comove.py</code> to refresh. Past behaviour, not a forecast.</p></div>`;
}

function chainView(c, highlight) {
  let h = `<div class="section-title"><a href="#chains">Supply chains</a> › ${esc(c.name)}</div>`;
  h += `<div class="card" style="padding:14px 20px"><div class="mood">${latestCall(c.sector_id) || ""}<div>${esc(c.summary)}</div></div></div>`;
  h += `<div class="section-title">${esc(c.flow_label || "Lineage · raw materials → suppliers → core companies → customers")}</div><div class="flow ${c.stages.length > 5 ? "wide" : ""}">` +
    c.stages.map((st, i) => {
      const core = /core/i.test(st.stage);
      return (i ? `<div class="arrow">→</div>` : "") + `<div class="stage ${core ? "core" : ""}"><div class="stage-h">${esc(st.stage)}</div>` +
        st.groups.map(g => `<div class="grp"><div class="c">${esc(g.component)}</div><div class="w">${esc(g.why)}</div><div class="tks">` +
          g.companies.map(co => tkChip(co.t, co.n, co.t === highlight ? "hit" : "", cmTip(co.t))).join("") +
          (g.private || []).map(n => `<span class="tk priv" title="Private company: not on the stock market"><span>${esc(n)} · private</span></span>`).join("") +
          (g.companies.length || (g.private || []).length ? "" : `<span class="note">Not listed companies</span>`) +
          `</div></div>`).join("") + `</div>`;
    }).join("") + `</div>`;
  if (c.id === "ai_stack" && CM) h += comoveSection(c);
  h += `<div class="section-title">Ripple effects · if this happens, who tends to move</div><div class="ripples">` + c.ripples.map(r =>
    `<div class="ripple"><div class="if">If: ${esc(r.if)}</div>` +
    (r.up.length ? `<div class="row"><span class="lbl up">▲ Up</span><div class="tks">${r.up.map(t => tkChip(t, coName(t), "up")).join("")}</div></div>` : "") +
    (r.down.length ? `<div class="row"><span class="lbl down">▼ Down</span><div class="tks">${r.down.map(t => tkChip(t, coName(t), "down")).join("")}</div></div>` : "") +
    `<div class="note" style="margin-top:6px">${esc(r.note)}</div></div>`).join("") + `</div>`;
  h += `<p class="note" style="margin-top:18px">Reference data compiled ${esc(CH.as_of || "")}; not updated by the weekly runs. Tendencies, not guarantees. Not trading advice.</p>`;
  return h;
}

function render() {
  const list = document.getElementById("list"), olist = document.getElementById("olist"), main = document.getElementById("main");
  let [kind, date, extra] = location.hash.slice(1).split("/").map(decodeURIComponent);
  if (!kind) kind = outlooks.length ? "outlook" : "report";
  const tab = kind === "outlook" ? "outlook" : kind;
  document.getElementById("tabs").innerHTML = [["outlook", "Sector outlook"], ["chains", "Supply chains"], ["track", "Track record"], ["report", "Holdings reports"]]
    .map(([k, label]) => `<a href="#${k}" class="${tab === k ? "active" : ""}">${label}</a>`).join("");
  document.getElementById("clist").innerHTML = (CH.chains || []).map(c =>
    `<a href="#chains/${c.id}" class="${kind === "chains" && date === c.id ? "active" : ""}">${esc(c.name)}</a>`).join("");
  const o = kind === "outlook" ? (outlooks.find(x => x.date === date) || outlooks[0]) : null;
  const r = kind === "report" ? (reports.find(x => x.date === date) || reports[0]) : null;
  olist.innerHTML = outlooks.map((x, i) => `<a href="#outlook/${x.date}" class="${x === o ? "active" : ""}">${fmtDate(x.date)}${i === 0 ? '<span class="tag">latest</span>' : ""}</a>`).join("") +
    `<a href="#track" class="${kind === "track" ? "active" : ""}">Track record &amp; lessons</a>`;
  list.innerHTML = reports.map((x, i) => `<a href="#report/${x.date}" class="${x === r ? "active" : ""}">${fmtDate(x.date)}${i === 0 ? '<span class="tag">latest</span>' : ""}</a>`).join("") || '<span class="note" style="padding:0 10px">None yet</span>';
  if (kind === "track") main.innerHTML = trackView();
  else if (kind === "chains") {
    const c = CH.chains.find(x => x.id === date);
    main.innerHTML = c ? chainView(c, extra) : chainsIndex();
    if (!c) wireSearch();
    const hit = main.querySelector(".tk.hit");
    if (hit) { hit.scrollIntoView({block: "center"}); return; }
  }
  else if (o) main.innerHTML = outlookView(o);
  else if (r) main.innerHTML = reportView(r);
  else main.innerHTML = '<div class="empty">Nothing here yet. Outlooks and reports appear after the workflows run.</div>';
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
        "chains": load_chains(),
        "comove": json.loads(COMOVE.read_text()) if COMOVE.exists() else None,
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
