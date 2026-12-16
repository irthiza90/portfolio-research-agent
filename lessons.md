# Lessons

*Updated after the 2026-12-07 outlook, scored Tue 2026-12-08. There are two scorecards so far, but both appear to cover the same Fri Dec 4 → Tue Dec 8 window. That makes them one week of market data, not two. Counts read "x of 2 scorecards" and are not independent confirmations. Treat everything here as a hypothesis.*

## Data and scoring checks
- **The previous lessons file appears to have used Monday-only moves.** The Dec 7 scorecard's "Mon" column matches the old file's numbers almost exactly (SMH -4.06%, XLC +3.46%, CARZ -3.01%, XLE -0.4%). The Fri→Tue moves differ a lot:
  - XHB: -1.9% → +0.69%
  - ITA: -0.92% → +1.13%
  - XLK: -0.78% → +0.04%
  - XLV: -0.15% → -0.85%
  - The sector lessons below use Fri→Tue numbers.
- Each week, check whether consecutive outlooks cover the same window, and do not double-count them.
- The "vs S&P" column equals the sector's Fri→Tue move minus the S&P's Fri→Tue move (-0.46%).
- **The scoring rule is unresolved.** The earlier "absolute move" inference relied on Monday numbers, so it is withdrawn.
  - Relative-to-S&P scoring with a narrow neutral band fits 14 of 15 calls. The only exception is energy, which was called down and scored right even though XLE beat the S&P by 0.32%.
  - Absolute scoring also fits 14 of 15. However, banks (neutral, right at -0.44%) and energy (down, right at -0.14%) cannot both be right under any single neutral band.
  - Until this is resolved, prefer calls that would be right under both rules. For example, don't call a defensive sector "up" in an expected down market unless it should also gain outright.

## Calibration
- Dec 7: 5 of 15 right (33%), Brier 0.257. That is worse than always saying 50% (0.25). The average stated probability was about 54%, so the system was **overconfident**.
- Across both scorecards: 11 of 31 right (35%) against about 54% stated. The Dec 6 tally may also have been based on Monday data.
- By probability level, Dec 7:
  - Top call (ai_chips down, 62%): right, and right 2 of 2 overall.
  - Calls at 57-58%: right 1 of 2.
  - Calls at 50-55%: right 3 of 12.
  - Only the top call shows an edge so far. The sample is tiny.
- **Neutral calls:** right 1 of 5 on Dec 7 and 2 of 11 overall (banks both times). Most sectors moved more than 1%.
- **Up calls:** right 1 of 4 on Dec 7 (defense) and 2 of 9 overall.
- **Down calls:** right 3 of 6 on Dec 7 and 7 of 11 overall. Down is still the best direction, but its edge shrank on Fri→Tue data because XLK and XHB recovered by Tuesday.
- **The outlook ignored existing lessons:**
  - It kept retail and industrials neutral, and both fell again.
  - It called autos up on tariff relief, and autos fell 1.9%.
  - Where it applied a lesson (utilities moved from neutral to down), the call was right.

## Market-wide moves
- **Dec 4→8:** the S&P fell 0.46%. A broad Monday sell-off partly reversed on Tuesday in the AI- and rate-sensitive names:
  - SMH: Mon -4.06%, Fri→Tue -1.14%
  - XHB: Mon -1.9%, Fri→Tue +0.69%
  - ITA: Mon -0.92%, Fri→Tue +1.13%
  - Staples, healthcare, retail and banks kept falling into Tuesday.
- **Monday direction differed from the Fri→Tue direction for 3 of 15 sectors** (XHB, ITA, XLK). Do not anchor on weekend or Monday futures; sharp Monday drops can halve or reverse by Tuesday.
- **Cyclicals were weakest:** autos, retail, industrials and materials fell 1.2-2.7%. Defensives fell too: staples, healthcare and utilities were down 0.85-1.55%. 8 of 15 sectors lagged the S&P.
- **Applying "downside skew" to cyclicals rather than calling them neutral** held for 1 of 1 window.

## Sector lessons (Fri→Tue, one market window)
- **AI chips (SMH):** fell 1.14%. Called down, right 2 of 2.
  - Keep calling down on export-control, smuggling or AI-revenue-doubt headlines.
  - Expect a Monday overshoot to partly retrace.
- **Big tech (XLK):** rose 0.04%. Called down, wrong; the earlier "right" was based on Monday data.
  - AI doubts hit chips, not XLK.
  - Prefer neutral for XLK when only chips have direct news. Seen in 1 window.
- **Communication (XLC):** rose 3.06%. Wrong 2 of 2 (neutral, then down).
  - Never call XLC down on AI capex doubts alone; money may be rotating into GOOGL and META.
  - Consider up.
- **Autos (CARZ):** fell 1.89%. Wrong 2 of 2 (neutral, then up). Tariff-ruling relief did not offset weak jobs and the risk-off mood. Lean down after weak payrolls.
- **Retail (XLY):** fell 2.7%. Called neutral, wrong 2 of 2. Lean down in risk-off weeks with weak labor data.
- **Industrials (XLI):** fell 1.21%. Called neutral, wrong 2 of 2. Tariff relief and permitting reform did not offset the risk-off move. Lean down.
- **Materials (XLB):** fell 1.54%. Wrong 2 of 2 (up, then neutral). The sector traded as a cyclical, and gold and tariff headlines were ignored. Lean down in risk-off weeks.
- **Homebuilders (XHB):** rose 0.69% after -1.9% on Monday. Called down, wrong; the earlier "right" was Monday data.
  - A Fed hike that markets already price in may not add pressure, and weak jobs may cap rates.
  - Prefer neutral or low-confidence calls.
- **Staples (XLP):** fell 1.33%. Called up, wrong 2 of 2. The "defensive rotation" story produced no gain. Stop calling up on rotation alone.
- **Healthcare (XLV):** fell 0.85%. Called up, wrong 2 of 2.
  - UNH's guidance raise did not lift the sector.
  - XLV lagged the S&P, so the call was wrong under either scoring rule.
  - Prefer neutral or down.
- **Utilities (XLU):** fell 1.55%. Called down this time, right; the earlier neutral call was wrong. The AI-power unwind plus hike pressure outweighed permitting reform. Keep calling down while the AI trade is under pressure.
- **Banks (XLF):** fell 0.44%. Called neutral, right 2 of 2. The rate-hike margin boost and credit worries offset each other.
- **Energy (XLE):** fell 0.14%. Called down, right 2 of 2.
  - The win is marginal and sits oddly with the scoring rule.
  - Oil-glut news (the Aramco price cut) beat Hormuz headlines.
  - Keep probability modest.
- **Defense (ITA):** rose 1.13% after -0.92% on Monday. Called up, right; the earlier "wrong" was Monday data.
  - Ongoing Iran and Houthi hostilities supported the sector by Tuesday.
  - Keep calling up at modest probability. Seen in 1 window.
- **China (FXI):** rose 0.77%. Wrong 2 of 2 (down, then neutral).
  - Tension rhetoric was ignored, and the Supreme Court tariff ruling may have helped.
  - Consider up when there is concrete tariff relief and the opposing news is only talk of curbs.
- **Crypto (BTC):** the Dec 7 down call at 52% was not scored because price data was missing. The Dec 6 up call, made after the Sunday rebound, was right.
  - The call flipped between outlooks with no new evidence. Avoid flipping without a new catalyst.
  - Check why the data was missing.

## Events after the window
- Catalysts landing after Tuesday's close (FOMC Dec 9-10, the Nvidia House hearing Dec 10, CPI, Broadcom earnings) cannot be scored directly. Their run-up seemed to add to Monday's risk-off move, which partly unwound by Tuesday. Seen in 1 window.
