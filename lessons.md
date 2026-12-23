# Lessons

*Updated after the 2026-12-14 outlook, scored Tue 2026-12-15. There are three scorecards but only two independent market windows:*
- *W1: Fri Dec 4 → Tue Dec 8 (the Dec 6 and Dec 7 outlooks both cover it; count it once, using the Dec 7 calls).*
- *W2: Fri Dec 11 → Tue Dec 15.*

*Counts below are "x of 2 windows" unless stated. Two windows is still a very small sample, so treat every lesson as a hypothesis.*

## Data and scoring checks
- Score on Fri→Tue moves, not Monday moves. The old file once used Monday-only numbers by mistake.
- "vs S&P" equals the sector's Fri→Tue move minus the S&P's Fri→Tue move. This checked out for 16 of 16 sectors in W2.
- Before counting a scorecard, check whether it covers a new window. Do not double-count repeated windows.
- **The scoring rule is most likely relative to the S&P, with a narrow neutral band.**
  - Relative scoring fits 30 of 31 independent-window calls. The only exception is W1 energy (called down, scored right, but XLE beat the S&P by 0.32%).
  - Absolute scoring needs a neutral band below 0.3%, because XLK up at +0.3% scored right in W2. That contradicts W1 banks scoring neutral-right at -0.44%.
  - The neutral band appears to be under 0.45%: XLP was scored down-right at -0.45% vs the S&P.
  - Working assumption: each call asks "will this sector beat or lag the S&P?", not "will it rise?"
- Crypto price data was back in W2. The W1 crypto call is still unscored.

## Calibration
- **Overall results:**
  - W2: 5 of 16 right (31%), Brier 0.272, average stated probability about 54%.
  - W1: 5 of 15 right (33%), Brier 0.257.
  - Combined: 10 of 31 (32%). That is about chance for a three-way call, so the system was **overconfident in 2 of 2 windows**.
- **By probability level:**
  - Calls at 56% or higher: right 3 of 7 (W1 2 of 3, W2 1 of 4).
  - Calls at 55% or lower: right 7 of 24.
  - The W2 top call (energy up, 60%) was wrong; the W1 top call was right.
  - There is no reliable edge at any level yet. Keep most calls at 52–55% until the hit rate clearly exceeds 40%.
- **By direction:**
  - Up calls: right 3 of 15 (W1 1 of 4, W2 2 of 11).
  - Down calls: right 6 of 11 (W1 3 of 6, W2 3 of 5).
  - Neutral calls: right 1 of 5 (W1 only).
  - Down is the best direction in 2 of 2 windows, and up is the worst.
- **Use of this file:**
  - In W2, calls that followed the lessons were right 2 of 6 (materials and staples right; autos, communication, utilities and China wrong).
  - Calls that ignored the lessons were right 0 of 4 (retail up, industrials up, healthcare up, energy at 60%).
  - In W1, ignored lessons also failed.
  - Apply the file, but drop lessons that failed (see the sector section).

## Market-wide moves
- **The S&P fell in 2 of 2 windows:** W1 -0.46%, W2 -1.3%. W2 followed a 3.19% weekly drop.
- **W2's "relief bounce" call failed.** The outlook based it on rising Monday futures and Asian AI stocks steadying.
  - 15 of 16 sectors fell on Monday; only XLU rose.
  - The outlook made 11 up calls, mostly on bounce logic, and only 2 were right.
  - One market-direction view set most of the calls and sank the week.
  - Do not trust weekend or early-Monday futures. Do not let one macro view set most sector directions.
- **A Monday sell-off partly reversed by Tuesday in chips and tech in 2 of 2 windows:**
  - SMH on Monday: -4.06% in W1, -4.09% in W2.
  - SMH Fri→Tue: -1.14% in W1, +1.23% in W2.
  - In W2, XLK and CARZ also recovered to about flat.
  - Rate-sensitive and high-beta sectors kept falling into Tuesday (W2: XHB, ITA, XLB, BTC).
- **Consistent beat/lag patterns vs the S&P:**
  - XLK beat the S&P in 2 of 2 windows (+0.5%, +1.6%).
  - XLY, XLI, XLB, XLP and XLV lagged the S&P in 2 of 2 windows.
  - Most other sectors flipped between windows (XLC, XHB, ITA, XLU, CARZ, FXI, XLE).
- **Geopolitical war headlines were ignored by the market.**
  - In W2, talk of an Iran offensive and Houthi/Hormuz attacks came with energy -2.77% and defense -4.26%.
  - In W1, oil-glut news beat Hormuz headlines.
  - Seen 2 of 2 windows for energy. Lower confidence on war-headline calls.
- **Hawkish Fed hike plus rising yields (W2):** homebuilders fell 5.1%, but utilities beat the S&P by 1.66%. Rate logic worked for housing but not for utilities. Seen 1 window.

## Sector lessons (relative to S&P)
- **AI chips (SMH):** right in 2 of 2 windows.
  - W1: called down, right.
  - W2: called up as an oversold bounce, right (+2.53% vs S&P), despite Nvidia's political troubles and the new license rule.
  - Expect a Monday overshoot to retrace (2 of 2).
  - Keep calling direction from oversold/overbought positioning plus chip-specific news, at modest probability.
- **Big tech (XLK):** beat the S&P in 2 of 2 windows.
  - W1: called down, wrong.
  - W2: called up, right.
  - Do not call XLK down. Lean up vs the S&P in risk-off windows.
- **Communication (XLC):** wrong in 2 of 2 windows (3 of 3 scorecards).
  - W1: +3.5% vs S&P. W2: called up, -0.66% vs S&P.
  - The earlier "consider up" lesson failed, so it is dropped.
  - No edge. Use about 50–52% and avoid strong views.
- **Autos (CARZ):** wrong in 2 of 2 windows.
  - W2: called down on oil, yields and retail sales, but autos beat the S&P by 1.31%.
  - In W2, CARZ moved like high-beta tech (Monday -2.4%, Tuesday rebound to flat).
  - The "lean down after weak payrolls" lesson is dropped. No edge.
- **Retail (XLY):** lagged the S&P in 2 of 2 windows; calls were wrong 2 of 2.
  - W2's up call ignored the file and the sector fell 1.68%.
  - Lean down. Holiday-spending and AMZN-bounce stories did not help.
- **Homebuilders (XHB):** right in 1 of 2 windows.
  - W1: called down, but rose 0.69%; the hike was already priced in.
  - W2: called down after a hawkish hike with yields rising, and fell 5.13% (right).
  - Call down when yields are actively rising after a hawkish surprise. Otherwise use low confidence.
- **Staples (XLP):** fell and lagged the S&P in 2 of 2 windows.
  - W1: called up, wrong.
  - W2: called down, right.
  - "Defensive rotation" has not helped. Keep leaning down.
- **Healthcare (XLV):** up calls wrong in 2 of 2 windows; lagged the S&P both times (-0.39%, -0.44%).
  - Single-company news did not lift the sector (UNH in W1; Lilly and Medtronic in W2).
  - Stop calling up on company news. Lean down vs the S&P.
- **Banks (XLF):** right in 1 of 2 windows.
  - W1: neutral, right.
  - W2: called up on net-interest-margin and bounce logic, wrong (-0.8% vs S&P).
  - Higher yields did not help in risk-off. Do not call up on yields alone.
- **Energy (XLE):** right in 1 of 2 windows.
  - W2's top call (up, 60%) on the oil rebound and war headlines failed: -1.47% vs S&P.
  - The W1 down call was right only marginally.
  - War headlines have not lifted XLE (2 of 2). Never make energy a top-confidence call on geopolitics.
- **Utilities (XLU):** right in 1 of 2 windows.
  - W1: called down, right.
  - W2: called down on yields, but XLU was the only sector up on Monday, finishing +1.66% vs S&P.
  - The "keep calling down" lesson is dropped. In sharp sell-offs XLU may act defensive.
- **Industrials (XLI):** lagged the S&P in 2 of 2 windows; calls were wrong 2 of 2.
  - W2's up call (Boeing order, bounce) ignored the file and failed.
  - Lean down in risk-off windows.
- **Materials (XLB):** lagged the S&P in 2 of 2 windows.
  - W2's down call followed the file and was right (-2.55% vs S&P).
  - Keep leaning down in risk-off windows.
- **Defense (ITA):** right in 1 of 2 windows.
  - W1: called up, right.
  - W2: called up on Iran-offensive talk and the funding bill, and fell 4.26% (-2.96% vs S&P).
  - War talk is not enough. Use low confidence.
- **China (FXI):** wrong in 2 of 2 windows.
  - W2: called up on G20 tariff "common ground", but fell 2.09%.
  - Summit and trade-talk headlines were not reliable. No edge.
- **Crypto (BTC):** W2 called up at 55% on the end of the losing streak, the 401(k) rule and Saylor buying. It fell 6.27%, the worst result vs the S&P.
  - BTC acts as the highest-beta asset in risk-off windows. Seen 1 scored window.
  - Avoid up calls when the market mood is uncertain.

## Events after the window
- Some catalysts land after Tuesday's close and cannot be scored directly: Micron earnings (Thu), the ECB and BoE decisions, and earlier the FOMC, the Nvidia hearing, CPI and Broadcom.
- Their run-up coincided with Monday risk-off moves that partly unwound by Tuesday in chips and tech (2 of 2 windows).
- Oracle earnings fell inside W2. The Tuesday chips/tech rebound may relate to them, but this is unverified.
