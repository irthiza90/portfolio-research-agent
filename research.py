"""Weekly portfolio research pipeline.

Reads tickers from holdings.yaml, asks Claude (with live web search) to research
each one, and writes the report to reports/YYYY-MM-DD.md.
"""

import datetime
import pathlib
import sys

import anthropic
import yaml

MODEL = "claude-opus-5-5"
ROOT = pathlib.Path(__file__).parent
MAX_CONTINUATIONS = 8

SYSTEM_PROMPT = """You are a research assistant preparing a weekly briefing on a list of \
stocks and crypto assets. Use web search to find what actually happened in the past 7 days.

For each asset, write a section with:
- **Price move this week** (approximate % change and current price, with the date of the figure)
- **Key news** (2-4 bullets, most important first, each with a source link)
- **Upcoming events** in the next two weeks (earnings, product launches, regulatory dates, unlocks)
- **Things to watch** (risks or open questions raised by this week's news)

Start the report with a short "Week at a glance" summary (3-5 bullets) across all assets, \
and end with a "Sources" list.

Rules:
- Report facts and cite them. If you could not find recent information for an asset, say so \
plainly instead of guessing.
- This is informational research, not financial advice: do not tell the reader to buy, sell \
or hold anything.
- Output clean Markdown only, with no preamble about what you are going to do."""


def load_holdings() -> dict:
    data = yaml.safe_load((ROOT / "holdings.yaml").read_text()) or {}
    holdings = {k: [str(t).upper() for t in (data.get(k) or [])] for k in ("stocks", "crypto")}
    if not any(holdings.values()):
        sys.exit("holdings.yaml has no tickers - add some under 'stocks:' or 'crypto:'.")
    return holdings


def run_research(holdings: dict, today: datetime.date) -> str:
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    lines = [f"Today is {today:%A %d %B %Y}. Prepare this week's briefing for:"]
    if holdings["stocks"]:
        lines.append("Stocks/ETFs: " + ", ".join(holdings["stocks"]))
    if holdings["crypto"]:
        lines.append("Crypto: " + ", ".join(holdings["crypto"]))
    messages = [{"role": "user", "content": "\n".join(lines)}]
    tools = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 40}]

    for _ in range(MAX_CONTINUATIONS):
        with client.beta.messages.stream(
            model=MODEL,
            max_tokens=64000,
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=tools,
            thinking={"type": "adaptive"},
            output_config={"effort": "high"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            response = stream.get_final_message()

        if response.stop_reason == "pause_turn":
            # Long web-search turn: send it back so the server resumes where it left off.
            messages = [messages[0], {"role": "assistant", "content": response.content}]
            continue
        if response.stop_reason == "refusal":
            sys.exit(f"Claude declined the request: {response.stop_details}")
        if response.stop_reason == "max_tokens":
            print("Warning: report hit the length limit and may be cut off.", file=sys.stderr)
        break
    else:
        sys.exit("Research did not finish after several continuations.")

    text = "".join(b.text for b in response.content if b.type == "text").strip()
    if not text:
        sys.exit(f"No report text returned (stop_reason={response.stop_reason}).")
    u = response.usage
    print(f"Done. Tokens - input: {u.input_tokens}, output: {u.output_tokens}", file=sys.stderr)
    return text


def main() -> None:
    today = datetime.date.today()
    report = run_research(load_holdings(), today)
    out_dir = ROOT / "reports"
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / f"{today.isoformat()}.md"
    header = (
        f"# Weekly portfolio research - {today:%d %B %Y}\n\n"
        "_Generated automatically with Claude and web search. Informational only, not financial advice._\n\n"
    )
    out_file.write_text(header + report + "\n")
    print(f"Report saved to {out_file.relative_to(ROOT)}")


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
