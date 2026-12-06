"""Sunday sector outlook.

1. Collects headlines from free news feeds (no Claude cost).
2. Sends them to Claude in ONE request (no web search) along with the sector list,
   lessons.md and recent scorecards.
3. Saves outlook/YYYY-MM-DD.json: the headlines plus a direction and probability per sector.

Informational only - not trading advice.
"""

import datetime as dt
import json
import pathlib
import re
import sys
import urllib.parse

import anthropic
import feedparser
import yaml

MODEL = "claude-opus-5-5"
ROOT = pathlib.Path(__file__).parent
OUTLOOK_DIR = ROOT / "outlook"
SCORECARD_DIR = ROOT / "scorecards"
LESSONS = ROOT / "lessons.md"
LOOKBACK_DAYS = 4
USER_AGENT = "Mozilla/5.0 (portfolio-research-agent)"

CATEGORIES = ["geopolitics", "sanctions_tariffs_trade", "us_policy_government", "ai_tech",
              "central_bank_macro", "energy_commodities", "earnings_company", "regulation_legal",
              "crypto", "other"]


def load_yaml(name: str) -> dict:
    return yaml.safe_load((ROOT / name).read_text())


# ---------- 1. Headlines ----------

def feed_urls(sources: dict) -> list:
    urls = []
    for q in sources.get("google_news_queries", []):
        query = urllib.parse.quote_plus(f"{q} when:3d")
        urls.append(("Google News: " + q, f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"))
    for name, fid in (sources.get("cnbc_feeds") or {}).items():
        urls.append(("CNBC " + name, f"https://www.cnbc.com/id/{fid}/device/rss/rss.html"))
    return urls


def fetch_headlines(sources: dict, now: dt.datetime) -> list:
    cutoff = now - dt.timedelta(days=LOOKBACK_DAYS)
    seen, per_feed = set(), []
    for label, url in feed_urls(sources):
        items = []
        feed = feedparser.parse(url, agent=USER_AGENT)
        if not feed.entries:
            print(f"  (no items from {label})", file=sys.stderr)
        for e in feed.entries:
            title = (e.get("title") or "").strip()
            if not title:
                continue
            published = e.get("published_parsed") or e.get("updated_parsed")
            when = dt.datetime(*published[:6], tzinfo=dt.timezone.utc) if published else None
            if when and when < cutoff:
                continue
            # Google News titles end with " - Outlet"; keep the outlet separately.
            outlet = (e.get("source") or {}).get("title") or ("CNBC" if "cnbc.com" in url else "")
            if outlet and title.endswith(" - " + outlet):
                title = title[: -len(outlet) - 3]
            key = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
            if key in seen:
                continue
            seen.add(key)
            items.append({
                "title": title,
                "outlet": outlet,
                "feed": label,
                "published": when.isoformat() if when else None,
                "link": e.get("link"),
            })
        items.sort(key=lambda x: x["published"] or "", reverse=True)
        per_feed.append(items)
    # Take headlines evenly from every feed (newest first) so no single feed crowds out the rest.
    cap, merged = int(sources.get("max_headlines", 250)), []
    for rank in range(max((len(f) for f in per_feed), default=0)):
        merged += [f[rank] for f in per_feed if rank < len(f)]
    return merged[:cap]


# ---------- 2. Claude ----------

def outlook_schema(sector_ids: list) -> dict:
    def obj(props: dict) -> dict:
        return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}

    direction = {"type": "string", "enum": ["up", "down", "neutral"]}
    return obj({
        "market_mood": obj({
            "direction": {"type": "string", "enum": ["up", "down", "neutral", "mixed"]},
            "summary": {"type": "string"},
        }),
        "key_events": {"type": "array", "items": obj({
            "event": {"type": "string"},
            "category": {"type": "string", "enum": CATEGORIES},
            "headline_numbers": {"type": "array", "items": {"type": "integer"}},
            "knock_on": {"type": "array", "items": obj({
                "ticker": {"type": "string"},
                "direction": {"type": "string", "enum": ["up", "down"]},
                "reason": {"type": "string"},
            })},
            "impacts": {"type": "array", "items": obj({
                "sector_id": {"type": "string", "enum": sector_ids},
                "direction": {"type": "string", "enum": ["up", "down"]},
                "strength": {"type": "string", "enum": ["low", "medium", "high"]},
                "reason": {"type": "string"},
            })},
        })},
        "sectors": {"type": "array", "items": obj({
            "sector_id": {"type": "string", "enum": sector_ids},
            "direction": direction,
            "probability": {"type": "integer"},
            "drivers": {"type": "string"},
            "watch": {"type": "array", "items": {"type": "string"}},
            "what_would_change": {"type": "string"},
        })},
        "caveats": {"type": "string"},
    })


SYSTEM_PROMPT = """You are a careful market analyst. You read a weekend's worth of news headlines \
and work out which market sectors are likely to move up or down over the next two US trading \
sessions (Monday and Tuesday), measured from Friday's close to Tuesday's close.

How to work:
- Read between the lines. Group related headlines into a small number of key events (usually \
5-12). For each event, decide which sectors it helps or hurts and how strongly. One event can \
help one sector and hurt another.
- Then give every sector a call: "up", "down" or "neutral" (expected move within about +/-0.5%).
- "probability" is your honest probability (50-95) that the call is right. Use 50-60 when the \
news is mixed or weak. Use 70+ only when strong, clear news points one way. Most calls should \
be in the 50s and 60s; markets often ignore headlines or have already priced them in.
- When the whole market is likely to move together (for example a major government or Fed \
shock), say so in market_mood and reflect it across sectors.
- "watch" lists 1-4 tickers in that sector most exposed to the drivers.
- Use the supply-chain map to trace knock-on effects: when news hits one company or sector, \
think about its suppliers and customers further along the chain. For each key event, list in \
"knock_on" 0-6 companies from the map that are likely to move as a side effect, with a short \
reason (e.g. "Nvidia shipment halt -> TSMC and Micron sell fewer chips/memory"). Only include \
links that the map or the headlines support, and leave it empty when there are none.
- Use the lessons and past scorecards provided: if earlier calls of a certain kind were wrong, \
adjust. Mention in caveats when a lesson changed a call.
- Headlines can be wrong, duplicated or sensational. Do not invent events that are not in the \
headlines. Refer to headlines by their numbers.
- This is informational analysis, not trading advice. Never tell the reader to buy or sell."""


def supply_chain_text() -> str:
    """Compact version of supply_chains.yaml for the prompt."""
    path = ROOT / "supply_chains.yaml"
    if not path.exists():
        return "No supply-chain map available."
    data = yaml.safe_load(path.read_text())
    lines = []
    for c in data["chains"]:
        lines.append(f"### {c['name']} (sector: {c['sector_id']})")
        for st in c["stages"]:
            parts = [f"{g['component']}: " + ", ".join(f"{co['t']} {co['n']}" for co in g["companies"])
                     for g in st["groups"] if g["companies"]]
            if parts:
                lines.append(f"- {st['stage']}: " + " | ".join(parts))
        for r in c["ripples"]:
            up = ", ".join(map(str, r["up"])) or "-"
            down = ", ".join(map(str, r["down"])) or "-"
            lines.append(f"- If {r['if']}: up {up}; down {down}")
    return "\n".join(lines)


def recent_scorecards(n: int = 4) -> str:
    files = sorted(SCORECARD_DIR.glob("*.json"), reverse=True)[:n]
    if not files:
        return "No scorecards yet - this is one of the first runs."
    lines = []
    for f in files:
        s = json.loads(f.read_text())
        lines.append(f"Outlook {s['outlook_date']}: {s['summary']['correct']}/{s['summary']['scored']} calls right "
                     f"(S&P 500 {s['benchmark_move']:+.2f}%).")
        for r in s["results"]:
            if r["correct"] is not None:
                lines.append(f"  - {r['sector_id']}: called {r['direction']} at {r['probability']}%, "
                             f"actual {r['move']:+.2f}% -> {'right' if r['correct'] else 'WRONG'}")
    return "\n".join(lines)


def run_outlook(headlines: list, sectors: list, today: dt.date) -> dict:
    sector_ids = [s["id"] for s in sectors]
    sector_text = "\n".join(f"- {s['id']}: {s['name']} (tracked by {s['etf']}; e.g. {', '.join(s['examples'])})"
                            for s in sectors)
    lessons = LESSONS.read_text() if LESSONS.exists() else "No lessons yet."
    news = "\n".join(f"[{i}] {h['title']}" + (f" ({h['outlet']})" if h["outlet"] else "")
                     + (f" - {h['published'][:10]}" if h["published"] else "")
                     for i, h in enumerate(headlines, 1))
    user = (f"Today is {today:%A %d %B %Y}.\n\n## Sectors\n{sector_text}\n\n"
            f"## Lessons learned from earlier weeks\n{lessons}\n\n"
            f"## Recent scorecards\n{recent_scorecards()}\n\n"
            f"## Supply-chain map (who supplies whom; typical ripple effects)\n{supply_chain_text()}\n\n"
            f"## Headlines from the last {LOOKBACK_DAYS} days ({len(headlines)})\n{news}\n\n"
            "Give your outlook for every sector listed.")

    client = anthropic.Anthropic()
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=32000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
        thinking={"type": "adaptive"},
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": outlook_schema(sector_ids)}},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    ) as stream:
        response = stream.get_final_message()

    if response.stop_reason == "refusal":
        sys.exit(f"Claude declined the request: {response.stop_details}")
    if response.stop_reason == "max_tokens":
        sys.exit("Outlook was cut off at the length limit.")
    text = "".join(b.text for b in response.content if b.type == "text")
    result = json.loads(text)

    # Tidy up: clamp probabilities, keep one call per sector, in sectors.yaml order.
    by_id = {}
    for s in result["sectors"]:
        s["probability"] = max(50, min(95, int(s["probability"])))
        by_id.setdefault(s["sector_id"], s)
    result["sectors"] = [by_id[i] for i in sector_ids if i in by_id]
    missing = [i for i in sector_ids if i not in by_id]
    if missing:
        print(f"Warning: no call for {', '.join(missing)}", file=sys.stderr)

    u = response.usage
    result["usage"] = {"model": response.model, "input_tokens": u.input_tokens, "output_tokens": u.output_tokens}
    print(f"Tokens - input: {u.input_tokens}, output: {u.output_tokens}", file=sys.stderr)
    return result


def main() -> None:
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date()
    sectors = load_yaml("sectors.yaml")["sectors"]
    headlines = fetch_headlines(load_yaml("news_sources.yaml"), now)
    print(f"Collected {len(headlines)} headlines", file=sys.stderr)
    if len(headlines) < 20:
        sys.exit("Too few headlines collected - the news feeds may be down. Not calling Claude.")
    if "--headlines-only" in sys.argv:
        for h in headlines[:15]:
            print(f"- {h['title']} ({h['outlet']}, {h['published']})")
        return

    result = run_outlook(headlines, sectors, today)
    OUTLOOK_DIR.mkdir(exist_ok=True)
    out = OUTLOOK_DIR / f"{today.isoformat()}.json"
    out.write_text(json.dumps({"date": today.isoformat(), "created_at": now.isoformat(),
                               **result, "headlines": headlines}, indent=1))
    print(f"Outlook saved to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        main()
    except anthropic.AuthenticationError:
        sys.exit("ANTHROPIC_API_KEY is missing or invalid.")
    except anthropic.RateLimitError:
        sys.exit("Rate limited by the Anthropic API - try again later.")
    except anthropic.APIStatusError as e:
        sys.exit(f"Anthropic API error {e.status_code}: {e.message}")
    except anthropic.APIConnectionError:
        sys.exit("Could not reach the Anthropic API - check your internet connection.")
