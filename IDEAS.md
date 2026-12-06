# Ideas to improve the pipeline

Ordered by priority. Nothing here is built yet.

## Must do first
1. **Real tickers in `holdings.yaml`.** The reports still cover the placeholders (AAPL, MSFT, NVDA, BTC, ETH).

## Make the reports more useful
2. **Position sizes.** Store rough sizes or percentages as a GitHub secret, not in the repo, so the report can show what each move did to the whole portfolio.
3. **Real price data.** Pull exact weekly prices from a free market data source (such as Yahoo Finance or CoinGecko) and let Claude write the news around them.
4. **Watchlist.** Tickers you don't own, covered in a separate, shorter section.
5. **Benchmarks.** Compare each holding against the S&P 500 and Bitcoin.

## Make the dashboard better
6. **Price charts.** A small line chart of weekly moves for each holding.
7. **Alerts.** Highlight moves bigger than ±10% and earnings due in the next 7 days.
8. **Search and filter.** Show one ticker's sections across every past report.

## Get it to you automatically
9. **Monday email.** Send the report by email (needs an email app password stored as a GitHub secret).
10. **More frequent runs.** A short daily summary on weekdays plus the weekly report.

## Keep it reliable and cheap
11. **Failure notifications.** Get told when a run fails.
12. **Cost check.** Measure the real cost per run and tune searches or model choice.

**Suggested order:** 1, then 3 and 9.

---

# Plan: weekly sector outlook with a learning loop (in progress)

**Goal:** turn the week's news into a clear map of which sectors are likely to move up or
down on Monday/Tuesday, with a confidence level. Then check what really happened and learn
from it every week ("hit, learn, rebuild"). It's informational only, not trading advice.

**How it works**
1. **Collect headlines for free.** Google News search feeds (sanctions, tariffs, AI, Fed,
   geopolitics…) plus CNBC feeds, gathered by a script. No Claude cost.
2. **Sunday evening outlook.** Claude reads every headline in one request, with no web
   search. It gives each sector in `sectors.yaml` a direction (up/down/neutral), a confidence
   level and the news behind it. It also reads `lessons.md` and past scorecards first.
3. **Tuesday scorecard.** Free Yahoo Finance prices measure each sector fund from Friday's
   close to Tuesday's close and mark each call right or wrong.
4. **Learn.** Claude reads the scorecard and updates `lessons.md`. Next Sunday's run uses
   those lessons.
5. **Dashboard.** A sector heatmap, the drivers behind it, and the hit rate over time.

**Expected cost:** about $0.20–0.60 per outlook and a few cents per scorecard, so roughly
$1–3/month when run weekly. Set a monthly spend limit in the Anthropic Console.

**Later, if the scorecard shows we need it**
- Hybrid: 3–5 targeted web searches on the biggest stories.
- Alpha Vantage News & Sentiment (free key) for news already tagged by ticker.
- Daily weekday runs (about $5–12/month).
- After 8–12 weeks: statistics per event type ("this kind of news → this sector fell 7 of 10 times").
