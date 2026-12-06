# portfolio-research-agent

Weekly AI research pipeline for your stock and crypto holdings, plus a weekly sector
outlook that learns from its own track record.

| When (UTC) | Workflow | What it does |
|---|---|---|
| Sunday 23:00 | Sunday sector outlook | Reads free news headlines; Claude calls each sector up/down/neutral with a probability |
| Monday 07:00 | Weekly portfolio research | Researches your holdings with web search |
| Tuesday 22:30 | Tuesday scorecard | Checks the outlook against real prices and updates `lessons.md` |

Every Monday, GitHub Actions runs `research.py`. It uses Claude (`claude-opus-5-5`) with
live web search to research each ticker in `holdings.yaml`, then commits the report to
`reports/YYYY-MM-DD.md`.

Each report covers, per asset: this week's price move, key news with sources, upcoming
events, and things to watch. It's informational only, not financial advice.

## One-time setup

1. **Edit `holdings.yaml`** with your tickers.
2. **Add your Anthropic API key to GitHub:** repo → Settings → Secrets and variables →
   Actions → New repository secret. Name: `ANTHROPIC_API_KEY`, value: your key from
   https://console.anthropic.com/settings/keys
3. **Test it:** repo → Actions → "Weekly portfolio research" → Run workflow.
   After a few minutes, a new file appears in `reports/`.

## Run it on your Mac (optional)

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
.venv/bin/python research.py
```

## Changing the schedule

Edit the `cron` line in `.github/workflows/weekly-research.yml`. The default is
`0 7 * * 1`, which means Monday 07:00 UTC.

## Cost

Each run makes one Claude request with up to 40 web searches. Expect roughly a few dimes
to a couple of dollars per run, depending on how many tickers you hold.

## Dashboard

After each run, `build_dashboard.py` rebuilds `docs/index.html`: one static page with every
report, a price-move tile per holding, and a week-by-week history table. To view it on your
Mac, pull the latest changes and open the file:

```bash
git pull && open docs/index.html
```

## Sector outlook (learning loop)

- **Sectors:** edit `sectors.yaml` (each sector is checked against an ETF's price).
- **News sources:** edit `news_sources.yaml` (Google News searches and CNBC feeds, free).
- `outlook.py` saves `outlook/YYYY-MM-DD.json`. `scorecard.py` saves `scorecards/YYYY-MM-DD.json`
  and rewrites `lessons.md`, which the next outlook reads before predicting.
- The dashboard's **Track record & lessons** page shows the hit rate, calibration and lessons.
- Try the headline collection without spending anything: `.venv/bin/python outlook.py --headlines-only`

This is informational analysis, not trading advice.
