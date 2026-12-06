"""Tuesday scorecard + lessons.

For every outlook in outlook/ that has no scorecard yet and whose Monday and Tuesday
closes are available:
1. Pulls free daily prices (Yahoo Finance) for each sector's ETF and the S&P 500.
2. Scores each call from Friday's close (the last close before the outlook) to Tuesday's close.
3. Saves scorecards/YYYY-MM-DD.json.
4. Asks Claude (small request, no web search) to update lessons.md, which the next
   outlook reads before it predicts.

Rules: "up" is right if the sector rose, "down" if it fell, "neutral" if it moved
within +/-0.5%.
"""

import datetime as dt
import json
import pathlib
import sys

import anthropic
import yfinance as yf

from outlook import LESSONS, MODEL, OUTLOOK_DIR, ROOT, SCORECARD_DIR, load_yaml

NEUTRAL_BAND = 0.5  # percent


def pct(a: float, b: float) -> float:
    return (b / a - 1) * 100


def trading_window(spy_closes, outlook_date: dt.date):
    """Return (base, day1, day2): the last close before the outlook, then the next two."""
    days = [d.date() for d in spy_closes.dropna().index]
    before = [d for d in days if d < outlook_date]
    after = [d for d in days if d > outlook_date]
    if not before or len(after) < 2:
        return None
    return before[-1], after[0], after[1]


def close_on(series, day: dt.date):
    s = series.dropna()
    s = s[[d.date() <= day for d in s.index]]
    return float(s.iloc[-1]) if len(s) else None


def score_outlook(outlook: dict, cfg: dict):
    date = dt.date.fromisoformat(outlook["date"])
    etfs = {s["id"]: s["etf"] for s in cfg["sectors"]}
    tickers = sorted(set(etfs.values()) | {cfg["benchmark"]})
    start, end = date - dt.timedelta(days=10), date + dt.timedelta(days=10)
    prices = yf.download(tickers, start=start.isoformat(), end=end.isoformat(),
                         progress=False, auto_adjust=True)["Close"]
    window = trading_window(prices[cfg["benchmark"]], date)
    if window is None:
        return None  # Monday/Tuesday closes not available yet
    base, day1, day2 = window

    def move(ticker, day):
        a, b = close_on(prices[ticker], base), close_on(prices[ticker], day)
        return round(pct(a, b), 2) if a and b else None

    bench = move(cfg["benchmark"], day2)
    results = []
    for call in outlook["sectors"]:
        etf = etfs.get(call["sector_id"])
        m, m1 = (move(etf, day2), move(etf, day1)) if etf else (None, None)
        if m is None:
            correct = None
        elif call["direction"] == "up":
            correct = m > 0
        elif call["direction"] == "down":
            correct = m < 0
        else:
            correct = abs(m) <= NEUTRAL_BAND
        results.append({
            "sector_id": call["sector_id"], "etf": etf, "direction": call["direction"],
            "probability": call["probability"], "move_monday": m1, "move": m,
            "vs_market": round(m - bench, 2) if m is not None and bench is not None else None,
            "correct": correct,
        })
    scored = [r for r in results if r["correct"] is not None]
    right = sum(r["correct"] for r in scored)
    brier = (sum((r["probability"] / 100 - (1 if r["correct"] else 0)) ** 2 for r in scored) / len(scored)
             if scored else None)
    return {
        "outlook_date": outlook["date"],
        "window": {"base": base.isoformat(), "monday": day1.isoformat(), "tuesday": day2.isoformat()},
        "benchmark": cfg["benchmark"],
        "benchmark_move": bench,
        "results": results,
        "summary": {"scored": len(scored), "correct": right,
                    "hit_rate": round(right / len(scored) * 100, 1) if scored else None,
                    "brier": round(brier, 3) if brier is not None else None},
    }


LESSONS_PROMPT = """You maintain a short lessons file for a weekly sector-outlook system. Each \
Sunday the system reads weekend headlines and calls each sector up, down or neutral for Friday's \
close to Tuesday's close, with a probability. Each Tuesday the calls are scored against real prices.

Update the lessons file using the newest scorecard and the outlook's reasoning. Rules:
- Keep lessons concrete and testable, e.g. "Export-control headlines: chips fell 3 of 3 times - keep \
calling down" or "Tariff threats without a date were ignored by the market - lower confidence".
- Note calibration: were high-probability calls right more often than low ones? Was the system \
over- or under-confident?
- Note when the whole market moved together and swamped sector news.
- Keep counts ("2 of 3 weeks") so patterns can be confirmed or dropped over time. Merge with \
existing lessons instead of repeating them; drop lessons that the evidence no longer supports.
- One week is a small sample - say so rather than over-generalising.
- At most about 40 bullet points. Output only the Markdown for the new lessons file, starting \
with "# Lessons"."""


def update_lessons(outlook: dict, card: dict) -> None:
    old = LESSONS.read_text() if LESSONS.exists() else "# Lessons\n\n(none yet)"
    calls = "\n".join(
        f"- {r['sector_id']} ({r['etf']}): called {r['direction']} at {r['probability']}%, "
        f"Mon {r['move_monday']}%, Fri->Tue {r['move']}%, vs S&P {r['vs_market']}% -> "
        f"{'right' if r['correct'] else 'WRONG' if r['correct'] is not None else 'not scored'}"
        for r in card["results"])
    drivers = "\n".join(f"- {s['sector_id']}: {s['drivers']}" for s in outlook["sectors"])
    events = "\n".join(f"- [{e['category']}] {e['event']}" for e in outlook.get("key_events", []))
    user = (f"## Current lessons file\n{old}\n\n"
            f"## Outlook of {outlook['date']}: market mood\n{outlook['market_mood']['summary']}\n\n"
            f"## Key events it used\n{events}\n\n## Reasoning per sector\n{drivers}\n\n"
            f"## Scorecard (S&P 500 moved {card['benchmark_move']}%; "
            f"{card['summary']['correct']}/{card['summary']['scored']} right, Brier {card['summary']['brier']})\n{calls}")
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL, max_tokens=16000, system=LESSONS_PROMPT,
        messages=[{"role": "user", "content": user}],
        thinking={"type": "adaptive"}, output_config={"effort": "medium"},
    )
    if response.stop_reason == "refusal":
        print("Claude declined to update lessons; keeping the old file.", file=sys.stderr)
        return
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    if text.startswith("# Lessons"):
        LESSONS.write_text(text + "\n")
        print("lessons.md updated", file=sys.stderr)
    else:
        print("Unexpected lessons output; keeping the old file.", file=sys.stderr)


def main() -> None:
    cfg = load_yaml("sectors.yaml")
    SCORECARD_DIR.mkdir(exist_ok=True)
    pending = [f for f in sorted(OUTLOOK_DIR.glob("*.json"))
               if not (SCORECARD_DIR / f.name).exists()]
    if not pending:
        print("No outlooks waiting to be scored.")
        return
    for f in pending:
        outlook = json.loads(f.read_text())
        card = score_outlook(outlook, cfg)
        if card is None:
            print(f"{f.stem}: Monday/Tuesday prices not available yet - skipping.")
            continue
        (SCORECARD_DIR / f.name).write_text(json.dumps(card, indent=1))
        s = card["summary"]
        print(f"{f.stem}: {s['correct']}/{s['scored']} right ({s['hit_rate']}%), Brier {s['brier']}")
        if "--no-lessons" not in sys.argv:
            update_lessons(outlook, card)


if __name__ == "__main__":
    try:
        main()
    except anthropic.AuthenticationError:
        sys.exit("ANTHROPIC_API_KEY is missing or invalid.")
    except anthropic.APIStatusError as e:
        sys.exit(f"Anthropic API error {e.status_code}: {e.message}")
    except anthropic.APIConnectionError:
        sys.exit("Could not reach the Anthropic API.")
