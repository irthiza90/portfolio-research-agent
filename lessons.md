# Lessons

*Updated after the 2026-12-21 outlook, scored Tue 2026-12-22. There are four scorecards but only three independent market windows:*
- *W1: Fri Dec 4 → Tue Dec 8. The Dec 6 and Dec 7 outlooks both cover it; count it once, using the Dec 7 calls.*
- *W2: Fri Dec 11 → Tue Dec 15.*
- *W3: Fri Dec 18 → Tue Dec 22, a holiday-shortened week.*

*Counts are "x of 3 windows" unless stated. Three windows is still a tiny sample, so treat every lesson as a hypothesis.*

## Data and scoring checks
- **Moves and windows:**
  - Score on Fri→Tue moves, not Monday moves. The Monday sign differed from the Fri→Tue sign for CARZ and XLP in W3 and for SMH in W2.
  - "vs S&P" equals the sector's Fri→Tue move minus the S&P's. This checked out for 16 of 16 sectors in W2 and W3.
  - Count a scorecard only if it covers a new window.
  - The W1 crypto call is still unscored.
- **Scoring rule revised: calls appear to be scored on the sector's own (absolute) Fri→Tue move, not vs the S&P.**
  - W3 contradicted relative scoring three times:
    - CARZ was called down and scored wrong at -0.50% vs the S&P (its own move was +0.47%).
    - XLP was called down and scored wrong at -0.83% vs the S&P (own move +0.14%).
    - XLV was called neutral and scored wrong at +0.40% vs the S&P (own move +1.37%).
  - W1 energy (called down, scored right, own move -0.14%, but beat the S&P) also fits absolute scoring, not relative.
  - Up and down calls appear to be scored on the sign of the move, even for tiny moves: XLK +0.30% up-right (W2), XHB -0.27% down-right (W3), XLE -0.14% down-right (W1).
  - Neutral calls were right at -0.44% (W1 banks) but wrong at -0.72%, +1.37% and +1.50% (W3). The neutral band is unclear, and W1 banks is the one call that does not fit cleanly.
  - **Consequence:** market direction decides most outcomes. The old "lags the S&P" lessons are restated in absolute terms below.

## Calibration
- **Overall results:**
  - W1: 5 of 15 right (33%), Brier 0.257.
  - W2: 5 of 16 right (31%), Brier 0.272.
  - W3: 6 of 16 right (38%), Brier 0.249.
  - Combined: 16 of 47 (34%), barely above chance for a three-way call.
  - With average stated probability around 53–54%, the system was overconfident in 3 of 3 windows, though less so in W3.
- **By probability level:**
  - Calls at 56% or higher were right 5 of 9 (W1 2 of 3, W2 1 of 4, W3 2 of 2).
  - Calls at 55% or lower were right 11 of 38 (29%).
  - Top calls may have a small edge, but the sample is tiny. Use 56% or higher for at most 1–2 calls a week and keep the rest at 51–54%.
- **By direction:**
  - Up calls: right 7 of 19 (W3 4 of 4).
  - Down calls: right 8 of 20 (W3 2 of 9).
  - Neutral calls: right 1 of 8 (W3 0 of 3).
  - The hit rate by direction simply tracked the market: down calls won in the two falling windows, and up calls swept the rising one.
  - Neutral is almost always wrong under this scoring. Call neutral only when expecting a move under about 0.4%.
- **Use of this file:**
  - Calls that followed the file were right 4 of 13 (W2 2 of 6, W3 2 of 7).
  - W3's misses came from the relative "lean down" lessons: XLY, XLP, XLI and XLB all rose with the market. Those lessons are dropped.
  - Calls that ignored the file went 0 of 4 in W2 and 3 of 4 in W3 (XLC up, energy up and defense up right; XLU down wrong).

## Market-wide moves
- **S&P moves:** W1 -0.46%, W2 -1.3%, W3 +0.97%.
- **The market moved most sectors together in 3 of 3 windows.**
  - W2: 15 of 16 sectors fell on Monday.
  - W3: 13 of 16 rose Fri→Tue; only SMH, XLK and XHB fell.
- **Get the market direction right first.**
  - W2: 11 up calls in a falling market gave 5 of 16 right.
  - W3: 9 down calls in a rising market gave 6 of 16 right.
  - Set sector calls to match the market call. Deviate only on strong sector-specific news.
- **Momentum vs futures:**
  - The prior week's direction continued in 2 of 2 known cases: W2 followed a 3.19% weekly drop, and W3 followed the best 3-day rally since April 2025. Lean with last week's trend.
  - Rising weekend or Monday futures were right only 1 of 2 times. Do not rely on them alone.
- **Macro worries did not stop a risk-on market.** In W3, down calls based on inflation, hikes, oil costs and tariffs went 1 of 7 (XHB right; CARZ, XLY, XLP, XLU, XLI and XLB wrong).
- **Undated tariff threats were ignored.** In W3, Trump was "set to" impose tariffs on 60 partners, yet autos, retail, industrials and China all rose. Seen 1 of 1; lower confidence on tariff threats without a date.
- **Single-company news did not move its sector in 4 of 4 cases:** UNH (W1), Lilly and Medtronic (W2), Boeing (W2), Nike (W3).
- **War and oil headlines worked only in a rising market.**
  - Energy and defense ignored them in W1 and W2, when the market fell.
  - They rose with them in W3, when the market rose and Brent was near $90 and still rising on Monday.
  - Make geopolitical calls only when oil is actually rising and the market is not selling off.
- **Monday overshoots partly reverse by Tuesday:**
  - SMH did so in 3 of 3 windows. Monday: -4.06%, -4.09%, -5.44%. Fri→Tue: -1.14%, +1.23%, -3.77%.
  - XLK did the same in W2 and W3.
  - BTC's Monday jump faded in W3 (+4.99% on Monday, +2.84% Fri→Tue).

## Sector lessons (absolute Fri→Tue moves)
- **AI chips (SMH):** right 3 of 3 (down, up, down).
  - It fell on chip-specific bad news even when the market rose. In W3 that news was the Senate export bills, the blacklist and Micron's sell-off on peak-earnings worries.
  - It rose on an oversold bounce in W2.
  - Export-control headlines preceded a fall 1 of 2 times; the W2 license rule was ignored.
  - Keep calling from chip news plus positioning. 55–56% is justified.
- **Big tech (XLK):** moves were about flat, +0.3% and -0.72%.
  - XLK followed SMH's direction in W2 and W3.
  - The "do not call down" lesson is dropped. Call it with chips when chip news dominates, and avoid neutral.
- **Communication (XLC):** right 1 of 3.
  - W3's up call, based on the Gemini launch and rotation into GOOGL and META, was right (+2.64%).
  - Keep confidence low.
- **Autos (CARZ):** wrong 3 of 3.
  - W3's down call on tariffs and oil failed (+0.47%).
  - No edge. Follow the market at about 51%.
- **Retail (XLY):** wrong 3 of 3.
  - It lagged the S&P in 3 of 3 windows but still rose in W3 (+0.84%) despite the Nike miss.
  - Follow the market at low confidence.
- **Homebuilders (XHB):** right 2 of 3.
  - It fell while hike odds and yields were rising: -5.13% in W2 and -0.27% in W3, even though the market rose in W3.
  - It rose when the hike was already priced in (W1).
  - Call down when hike odds are high and rising.
- **Staples (XLP):** right 1 of 3.
  - It lagged the S&P in 3 of 3 windows but rose in W3.
  - It is low-beta, but its sign follows the market. "Keep leaning down" is dropped.
- **Healthcare (XLV):** calls wrong 3 of 3.
  - Its sign followed the market 3 of 3: -0.85%, -1.74%, +1.37%.
  - Follow the market, and do not call neutral in a trending week.
- **Banks (XLF):** right 1 of 3.
  - Its sign followed the market 3 of 3: -0.44%, about -2.1%, +1.5%.
  - Yields alone are not a reason to call it up.
- **Energy (XLE):** right 2 of 3.
  - The W3 up call at 56% was right (+3.17%).
  - The W2 up call at 60% was wrong during a sell-off.
  - Call up only when oil is rising and the market is not falling.
- **Utilities (XLU):** right 1 of 3.
  - Down calls based on yields were wrong 2 of 2 (W2 +0.36%, W3 +1.71%).
  - Stop calling XLU down on yields.
- **Industrials (XLI):** wrong 3 of 3.
  - W3's down call on oil and tariffs failed (+1.9%).
  - Follow the market.
- **Materials (XLB):** right 1 of 3.
  - The down call was right when the market fell (W2) and wrong when it rose (W3, +1.55%).
  - Follow the market.
- **Defense (ITA):** right 2 of 3.
  - Up calls on war and Taiwan arms news were right in W1 and W3 (+2.81%).
  - The W2 up call was wrong in a sell-off (-4.26%).
  - Market direction decides.
- **China (FXI):** right 1 of 3.
  - The W3 up call on hints of a larger state stock backstop was right (+3.01%).
  - The W2 call on trade-talk headlines failed.
  - Beijing policy support worked 1 of 1; summit and trade-talk news worked 0 of 1.
- **Crypto (BTC):** right 0 of 2 scored windows.
  - It is the highest-beta asset: -6.27% in falling W2 and +2.84% in rising W3.
  - Bear-trend, options-expiry and legislation stories did not matter. Call BTC with the market direction.

## Events after the window
- **Unscored catalysts that land after Tuesday's close:**
  - W3: PCE inflation, the Christmas BTC options expiry and the House vote on the chip export bills.
  - Earlier windows: Micron earnings, the ECB and BoE decisions, the FOMC, the Nvidia hearing, CPI and Broadcom.
- **Oracle:** Oracle earnings fell inside W2. Any link to that Tuesday's tech rebound is unverified.
