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


PAGE = """<!DOCTYPE html>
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
@media (max-width: 760px) { .layout { grid-template-columns: 1fr; } nav { border-right: 0; border-bottom: 1px solid var(--line); }
  nav a { display: inline-block; } nav a .tag { float: none; margin-left: 6px; } main { padding: 16px; } .card { padding: 4px 16px 16px; } }
</style>
</head>
<body>
<header>
  <h1>Portfolio research</h1>
  <span class="meta">__COUNT__ weekly report(s) · last built __BUILT__ · informational only, not financial advice</span>
</header>
<div class="layout">
  <nav><h2>Reports</h2><div id="list"></div></nav>
  <main id="main"></main>
</div>
<script id="data" type="application/json">__DATA__</script>
<script>
const reports = JSON.parse(document.getElementById("data").textContent);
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

function render() {
  const list = document.getElementById("list"), main = document.getElementById("main");
  if (!reports.length) { main.innerHTML = '<div class="empty">No reports yet. They appear here after the weekly workflow runs.</div>'; return; }
  const wanted = location.hash.slice(1);
  const r = reports.find(x => x.date === wanted) || reports[0];
  list.innerHTML = reports.map((x, i) =>
    `<a href="#${x.date}" class="${x === r ? "active" : ""}">${fmtDate(x.date)}${i === 0 ? '<span class="tag">latest</span>' : ""}</a>`).join("");
  const tiles = r.moves.map((m, i) =>
    `<a class="tile" href="#${r.date}" data-sec="${i}"><div class="t">${esc(m.ticker)}</div><div class="n">${esc(m.name)}</div>
     <div class="p ${cls(m.pct)}">${fmtPct(m.pct)}</div></a>`).join("");
  main.innerHTML =
    (tiles ? `<div class="section-title">Week ending ${fmtDate(r.date)} · price move</div><div class="tiles">${tiles}</div>` : "") +
    (r === reports[0] ? historyTable() : "") +
    `<div class="section-title">Full report</div><div class="card" id="report">${r.html}</div>`;
  // Tiles jump to that asset's section in the report.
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
    data = json.dumps(reports).replace("</", "<\\/")  # keep it safe inside <script>
    page = (PAGE.replace("__DATA__", data)
                .replace("__COUNT__", str(len(reports)))
                .replace("__BUILT__", html.escape(datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y %H:%M UTC"))))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page)
    print(f"Dashboard built: {OUT} ({len(reports)} report(s))")


if __name__ == "__main__":
    main()
