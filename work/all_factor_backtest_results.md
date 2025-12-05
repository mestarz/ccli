# Alpha Factor Backtest Results (Transaction Fee: 0.0%)

## Alpha #12

### Formula
`(sign(delta(volume, 1)) * (-1 * delta(close, 1)))`

### Parameters
*   Initial Capital: $10,000.00
*   Trade Size (Margin): $1,000.00
*   Exit Horizon: 5 hours
*   Transaction Fee: 0.0%
*   Leverage: 1.0x

### Performance Metrics
*   **Total Return:** -26.50%
*   **Max Drawdown:** -43.38%
*   **Total Trades:** 4502
*   **Win Rate:** 49.09%
*   **Profit Factor:** 0.93
*   **Avg. Trade P/L:** $-0.59

### Conclusion
Without transaction fees, the performance of Alpha #12 improved significantly compared to when fees were applied. However, it still resulted in losses, indicating the factor itself or the simple `alpha_value > 0` signal is not consistently profitable under these backtest conditions.

### Equity Curve
[work/capital_backtest_equity_curve_alpha12.html](work/capital_backtest_equity_curve_alpha12.html)

---

## Alpha #1

### Formula
`(rank(Ts_ArgMax(SignedPower(((returns < 0) ? stddev(returns, 20) : close), 2.), 5)) - 0.5)`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** 49.09%
*   **Profit Factor:** 0.93
*   **Avg. Trade P/L:** N/A

### Simplification Note
The use of `rank` implies cross-sectional ranking. `Ts_ArgMax` is a time-series operator.

### Signal Heuristic
Implicit: A higher or lower alpha value (depending on desired directional bias) would suggest a stronger signal. The `-0.5` adjustment centers the output around zero.

### Construction Idea and Analysis
This Alpha combines momentum, volatility, and price information, applying a cross-sectional ranking.
*   **Conditional Input:** It conditionally selects between the 20-period standard deviation of returns (volatility) if returns are negative, or the closing price if returns are non-negative. This suggests an attempt to adapt to different market regimes, potentially focusing on volatility during downturns and price during stable/uptrending periods.
*   **Signed Power Transformation:** The `SignedPower(..., 2.)` function squares the selected input while retaining its sign, which amplifies larger absolute values and could be used to emphasize strong movements.
*   **Time-Series Argument Maximum:** `Ts_ArgMax(..., 5)` identifies the most recent occurrence (within the last 5 periods) of the maximum value of the transformed conditional input. This is a form of short-term momentum or recency bias, favoring assets that recently exhibited the strongest (amplified) signal.
*   **Cross-Sectional Ranking:** The `rank(...)` operator then ranks this recency/strength metric across all assets, aiming to identify assets that show the most recent and strongest signals relative to their peers.
*   **Centering:** Finally, `-0.5` centers the rank around zero.
*   **Overall Intuition:** This factor likely seeks to identify assets that have recently shown a significant and relatively strong signal (either volatility-driven during drops or price-driven otherwise), indicating potential turning points or strong relative performance for short-term trading. It's a complex alpha designed to capture subtle shifts and strengths in the market.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #2

### Formula
`(-1 * correlation(rank(delta(log(volume), 2)), rank(((close - open) / open)), 6))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
The use of `rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha explores the relationship between changes in trading volume and intra-period price movements, relative to peers.
*   **Volume Change as Momentum Indicator:** `delta(log(volume), 2)` measures the 2-period change in the logarithm of trading volume. Logarithm helps to normalize volume data. A positive change indicates increasing trading activity, often associated with momentum or interest in an asset.
*   **Intra-Period Price Movement:** `((close - open) / open)` calculates the percentage change from open to close, capturing the price movement within a single period. This can indicate the strength of buying or selling pressure during that period.
*   **Cross-Sectional Ranking:** Both the volume change and price movement are `rank`ed cross-sectionally. This normalizes these metrics across all available assets, allowing for relative comparison (e.g., which assets are experiencing *relatively* higher volume increases or stronger intra-period moves).
*   **Time-Series Correlation:** `correlation(..., ..., 6)` then computes the 6-period time-series correlation between these two ranked metrics. This helps to identify if there's a persistent positive or negative relationship over recent periods between relative volume activity and relative price movement.
*   **Inverse Correlation (Negative Multiplier):** The `-1 *` multiplier reverses the sign of the correlation. This is a critical design choice.
    *   **Hypothesis (Positive Correlation):** A positive correlation might suggest that strong price movements are typically accompanied by strong volume movements. Depending on the designer's intent, this could be a "healthy" trend confirmation or, conversely, a sign of exhaustion if both are peaking together.
    *   **Hypothesis (Negative Correlation with -1 multiplier):** If the intention is to capture scenarios where, for example, prices are rising *without* a corresponding surge in volume (a potentially bearish divergence, leading to a positive alpha value for shorting after the -1 multiplication), or if prices are falling *with* strong volume (a bearish confirmation, leading to a positive alpha for shorting). Alternatively, if the original correlation is expected to be negative for a bullish signal (e.g., price increase while volume is decreasing could be a reversal sign), then the -1 multiplier would turn this into a positive alpha value for a long signal.
*   **Overall Intuition:** This factor likely seeks to identify assets where the co-movement of relative volume change and relative intra-period price action shows a specific, perhaps contrarian, pattern over the short term. It's a sophisticated attempt to use volume-price relationships as a predictive signal.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #3

### Formula
`(-1 * correlation(rank(open), rank(volume), 10))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
The use of `rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha explores the relationship between the relative opening price and relative trading volume.
*   **Relative Opening Price:** `rank(open)` normalizes the opening price of an asset against its peers, highlighting assets that open significantly higher or lower in a given period.
*   **Relative Trading Volume:** `rank(volume)` similarly normalizes trading volume, indicating assets with unusually high or low trading activity compared to others.
*   **Time-Series Correlation:** `correlation(..., ..., 10)` calculates the 10-period time-series correlation between these two ranked metrics. This checks for a consistent historical relationship between an asset's relative opening strength and its relative trading interest.
*   **Inverse Relationship:** The `-1 *` multiplier indicates that the factor is designed to provide a positive signal when there is an inverse correlation between the relative opening price and relative volume.
    *   **Hypothesis (Positive Alpha for Buy Signal):** This inverse relationship could suggest scenarios like:
        *   Assets opening relatively low (`rank(open)` is low) but experiencing relatively high volume (`rank(volume)` is high). This might indicate strong buying interest on a dip, or a potential capitulation event where a significant amount of trading occurs at depressed prices, which could precede a rebound.
        *   Conversely, assets opening relatively high (`rank(open)` is high) but with relatively low volume (`rank(volume)` is low) would also result in a negative correlation, thus a positive alpha. This might signal a weak or unsustainable rally at the open.
*   **Overall Intuition:** This factor attempts to capitalize on divergences or specific patterns between the relative strength of an asset at the open and the accompanying trading liquidity/interest. It looks for assets that are being accumulated quietly during dips or are struggling to attract interest during rallies.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #4

### Formula
`(-1 * Ts_Rank(rank(low), 9))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `Ts_Rank` implies time-series ranking.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction. A high `Ts_Rank(rank(low), 9)` implies an asset has consistently made relatively low lows.

### Construction Idea and Analysis
This Alpha identifies assets that have consistently displayed relatively low lows over a 9-period window.
*   **Relative Lows:** `rank(low)` normalizes the lowest price an asset reached during the current period against its peers. A lower rank indicates the asset experienced a significantly lower low compared to others.
*   **Persistence of Relative Weakness:** `Ts_Rank(rank(low), 9)` then measures the time-series rank of this relative low position over the past 9 periods. A high `Ts_Rank` (close to 1) means the asset has consistently been among the weakest performers in terms of its daily low, relative to its peers.
*   **Inverse Signal:** The `-1 *` multiplier inverts the signal.
    *   If the original intent was to find consistently weak assets (high `Ts_Rank(rank(low), 9)`) to, for example, short them or indicate further weakness, then the `-1` multiplier would make these values negative.
    *   If the intent was to find assets that are in a persistent downtrend relative to peers and potentially due for a reversal (contrarian play), then a very negative alpha value (meaning consistently weak relative lows) could be a buy signal.
*   **Overall Intuition:** This factor seeks to detect assets exhibiting persistent relative weakness. Depending on the trading hypothesis, this could be used as a continuation signal for a downtrend, or a contrarian signal for a potential mean-reversion bounce.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #5

### Formula
`(rank((open - (sum(vwap, 10) / 10))) * (-1 * abs(rank((close - vwap)))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `vwap` is volume-weighted average price.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of two ranked, normalized components.

### Construction Idea and Analysis
This Alpha attempts to identify assets exhibiting significant price displacement relative to their recent average and current period's average traded price.
*   **Opening Price vs. Recent Fair Value:** The first component, `rank((open - (sum(vwap, 10) / 10)))`, measures how the current opening price deviates from a 10-period simple moving average of VWAP, and then ranks this deviation cross-sectionally. A high value means the asset is opening significantly above its recent volume-weighted average price (potentially "overextended" at the open), and vice-versa.
*   **Magnitude of Current Period's Deviation:** The second component, `(-1 * abs(rank((close - vwap))))`, measures the absolute deviation of the closing price from the current period's VWAP, then ranks this magnitude cross-sectionally, and finally negates it. A large absolute deviation (high rank) from VWAP suggests strong intra-period buying or selling pressure that moved the price significantly away from its average traded price for that period. The negation ensures that a larger magnitude deviation contributes a more negative value to this term.
*   **Combined Signal:** The alpha is the product of these two components.
    *   **Scenario 1 (Large Negative Alpha):** Could arise from an asset opening far above its recent fair value (positive first term) AND closing with a large absolute deviation from current VWAP (large negative second term, meaning strong intra-period move). This might indicate an asset that is extremely overextended and could be a candidate for mean-reversion (short signal).
    *   **Scenario 2 (Large Positive Alpha):** Could arise from an asset opening far below its recent fair value (negative first term) AND closing with a large absolute deviation from current VWAP (large negative second term). This might indicate an asset that is extremely oversold and could be a candidate for a bounce (long signal).
*   **Overall Intuition:** This factor seeks to detect assets that are showing extreme price behavior both at the open (relative to recent history) and during the current period (relative to current volume-weighted average). It aims to capture situations of "over-reaction" or significant market imbalance.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #6

### Formula
`(-1 * correlation(open, volume, 10))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
Unlike many other formulaic alphas, this factor directly uses raw `open` price and `volume` without cross-sectional ranking.

### Signal Heuristic
Implicit: A higher positive alpha value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha aims to identify assets where a consistent inverse relationship exists between their raw opening price and their raw trading volume over the past 10 periods.
*   **Direct Correlation:** `correlation(open, volume, 10)` directly measures the time-series correlation between the opening price and total volume for a single asset over the last 10 periods. This assesses whether, historically, high opening prices tend to coincide with high volume (positive correlation) or low volume (negative correlation), and vice-versa.
*   **Inverse Signal:** The `-1 *` multiplier inverts the correlation. A large positive alpha value would thus correspond to a strong *negative* correlation between `open` and `volume`.
    *   **Hypothesis (Strong Negative Correlation):** A strong negative correlation implies that when the asset opens high, its volume tends to be low, and when it opens low, its volume tends to be high.
        *   **Contrarian Signal:** This could be interpreted as a contrarian signal. High volume on low open prices might suggest strong accumulation or buying interest during price dips, potentially preceding a rebound. Conversely, low volume on high open prices might suggest a lack of conviction behind the rally, indicating potential weakness.
*   **Overall Intuition:** This factor seeks to exploit scenarios where the market's conviction (as indicated by volume) contradicts the initial price discovery (opening price). It looks for assets that are being accumulated quietly during dips or are struggling to attract interest during rallies.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #7

### Formula
`((adv20 < volume) ? ((-1 * ts_rank(abs(delta(close, 7)), 60)) * sign(delta(close, 7))) : (-1 * 1))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`adv20` is the average daily dollar volume over 20 days. In backtesting, this is often approximated. `ts_rank` implies time-series ranking.

### Signal Heuristic
The alpha value is conditionally calculated. A positive value would indicate a potential long signal, and a negative (-1) a potential short or flat signal.

### Construction Idea and Analysis
This Alpha is highly conditional on current volume, then it looks for specific momentum patterns.
*   **Liquidity Filter:** `adv20 < volume` acts as a liquidity/interest filter. If current volume is not greater than the 20-day average daily dollar volume, the alpha simply returns `-1`. This effectively means no trading or a constant negative signal when there's insufficient interest.
*   **Conditional Momentum Analysis (when `volume > adv20`):**
    *   `delta(close, 7)` measures 7-period momentum (short-term price change).
    *   `abs(delta(close, 7))` captures the magnitude of this momentum.
    *   `ts_rank(abs(delta(close, 7)), 60)` ranks this magnitude over 60 periods, identifying assets that have historically shown strong absolute price changes.
    *   `sign(delta(close, 7))` captures the direction of the current 7-period momentum.
    *   The core calculation `((-1 * ts_rank(abs(delta(close, 7)), 60)) * sign(delta(close, 7)))` combines these.
        *   If recent momentum is UP (`sign` is +1), and historical absolute moves are strong (`ts_rank` is high), the alpha is negative.
        *   If recent momentum is DOWN (`sign` is -1), and historical absolute moves are strong (`ts_rank` is high), the alpha is positive.
*   **Overall Intuition:** When an asset shows significant trading interest (high volume), this factor seeks to identify assets with strong historical price movements. A positive alpha is generated when these historically volatile assets are currently experiencing *downward* momentum (potential "buy the dip" or mean-reversion on volatile assets). Conversely, it signals negatively for upward momentum in such assets.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #8

### Formula
`(-1 * rank(((sum(open, 5) * sum(returns, 5)) - delay((sum(open, 5) * sum(returns, 5)), 10))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `delay` shifts data by `d` periods.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha looks for assets where a complex metric combining aggregate opening price and short-term momentum has shown a significant change over a 10-period lookback.
*   **Combined Metric:** `(sum(open, 5) * sum(returns, 5))` creates a metric that combines the sum of opening prices over 5 periods with the 5-period sum of returns (momentum). This metric captures both the aggregate price level at the open and the recent price trend.
*   **10-Period Change in Metric:** `(... - delay(..., 10))` calculates the change in this combined metric over the last 10 periods. A positive value means this combined "open price-momentum" has increased significantly.
*   **Cross-Sectional Ranking:** `rank(...)` then ranks this 10-period change cross-sectionally. This identifies assets where this specific metric has experienced a relatively strong increase or decrease compared to their peers.
*   **Inverse Signal:** The `-1 *` multiplier inverts the ranked signal. This suggests that the factor might be looking for assets where this combined metric has *decreased* (or increased minimally) relative to peers, for a positive alpha signal.
    *   **Hypothesis:** A positive alpha could be generated for assets where `(sum(open, 5) * sum(returns, 5))` has shown a relative decline or a very weak increase over 10 periods. This could be a mean-reversion signal, looking to buy assets that have underperformed based on this specific blend of open price and short-term momentum.
*   **Overall Intuition:** This factor is a multi-layered momentum factor, analyzing the change in a short-term momentum blend over a medium-term window, and then ranking these changes cross-sectionally to find relative underperformers (or overperformers depending on the `-1` multiplier's intended effect).

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #9

### Formula
`((0 < ts_min(delta(close, 1), 5)) ? delta(close, 1) : ((ts_max(delta(close, 1), 5) < 0) ? delta(close, 1) : (-1 * delta(close, 1))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`ts_min` and `ts_max` are time-series operators. `delta` calculates period-over-period change.

### Signal Heuristic
The alpha directly outputs a modified `delta(close, 1)`. A positive value indicates a long signal, negative a short signal.

### Construction Idea and Analysis
This Alpha dynamically adapts its signal generation based on the consistency of short-term price trends, acting as a trend-follower or mean-reverter.
*   **Base Momentum:** `delta(close, 1)` is the raw 1-period price change, representing immediate momentum.
*   **Consistent Uptrend Check:** `0 < ts_min(delta(close, 1), 5)`: This condition is true if *all* of the last 5 single-period price changes were positive. If true, it indicates a strong, consistent short-term uptrend. In this case, the alpha returns the current `delta(close, 1)`, effectively following the trend.
*   **Consistent Downtrend Check:** `ts_max(delta(close, 1), 5) < 0`: If the first condition is false, this condition checks if *all* of the last 5 single-period price changes were negative. If true, it indicates a strong, consistent short-term downtrend. The alpha again returns the current `delta(close, 1)`, following the trend.
*   **Choppy/Neutral Market:** If neither of the above conditions is met, it means the last 5 periods have seen mixed price changes (no consistent trend). In this scenario, the alpha returns `(-1 * delta(close, 1))`. This reverses the immediate 1-period price change, effectively acting as a mean-reversion signal (e.g., if price just went up, signal to short; if price just went down, signal to long).
*   **Overall Intuition:** This factor is a state-dependent momentum strategy. It attempts to profit from sustained short-term trends by reinforcing them, but switches to a contrarian stance during periods of inconsistent or sideways short-term movement, potentially exploiting mean-reversion.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #10

### Formula
`rank(((0 < ts_min(delta(close, 1), 4)) ? delta(close, 1) : ((ts_max(delta(close, 1), 4) < 0) ? delta(close, 1) : (-1 * delta(close, 1)))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`ts_min` and `ts_max` are time-series operators. `delta` calculates period-over-period change. `rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit: A higher alpha value would suggest a stronger signal.

### Construction Idea and Analysis
This Alpha adapts its signal based on the consistency of 4-period short-term price trends, then ranks this adaptive signal cross-sectionally.
*   **Internal Adaptive Momentum:** Similar to Alpha #9, it first calculates an adaptive momentum signal:
    *   If all 1-period `delta(close, 1)` over the last 4 periods are positive, it uses `delta(close, 1)` (trend-following).
    *   If all 1-period `delta(close, 1)` over the last 4 periods are negative, it uses `delta(close, 1)` (trend-following).
    *   Otherwise (mixed short-term movements), it uses `(-1 * delta(close, 1))` (mean-reverting).
*   **Cross-Sectional Ranking:** The `rank(...)` operator then normalizes this adaptive momentum signal across all assets.
*   **Overall Intuition:** This factor identifies assets that are exhibiting the strongest (relative to peers) adaptive momentum. It seeks to capture assets that are either showing robust, consistent short-term trends or assets that are providing strong mean-reversion opportunities in choppy markets. The ranking helps to prioritize the most compelling signals across the market.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #11

### Formula
`((rank(ts_max((vwap - close), 3)) + rank(ts_min((vwap - close), 3))) * rank(delta(volume, 3)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `ts_max` and `ts_min` are time-series operators. `vwap` is volume-weighted average price.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of two ranked components.

### Construction Idea and Analysis
This Alpha combines measures of extreme price deviations from VWAP with changes in trading volume to identify potential trading opportunities.
*   **Extreme Price Deviation from VWAP:** The first part, `(rank(ts_max((vwap - close), 3)) + rank(ts_min((vwap - close), 3)))`, focuses on how much the closing price has recently deviated from the Volume-Weighted Average Price (VWAP).
    *   `vwap - close`: A positive value implies the closing price is below VWAP, indicating selling pressure; negative implies closing price is above VWAP, indicating buying pressure.
    *   `ts_max/ts_min(..., 3)`: Identify the historical extremes of this deviation over the last 3 periods.
    *   `rank(...) + rank(...)`: Ranking and summing these extremes cross-sectionally highlights assets that have recently shown very significant and consistent price displacement relative to their VWAP. A high sum of ranks here means the asset has been pushed far from its VWAP, either up or down, relative to its peers.
*   **Volume Change:** The second part, `rank(delta(volume, 3))`, measures the 3-period change in volume, ranked cross-sectionally. This identifies assets experiencing a relative surge or drop in trading activity.
*   **Combined Signal (Product):** The alpha is the product of these two components.
    *   **Overall Intuition:** This factor seeks situations where assets have been exhibiting extreme price behavior both at the open (relative to recent history) and during the current period (relative to current volume-weighted average). It aims to capture situations of "over-reaction" or significant market imbalance.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #13

### Formula
`(-1 * rank(covariance(rank(close), rank(volume), 5)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha investigates the time-series covariance between an asset's relative closing price and its relative trading volume, then ranks this covariance cross-sectionally.
*   **Relative Price and Volume:** `rank(close)` and `rank(volume)` normalize the closing price and trading volume across all assets for the current period, respectively. This allows for comparing an asset's price and volume strength to its peers.
*   **Time-Series Covariance:** `covariance(rank(close), rank(volume), 5)` calculates how these two ranked metrics have moved together (or oppositely) over the last 5 periods.
    *   Positive covariance: Relative high closing prices tend to occur with relative high volumes, and relative low closing prices with relative low volumes.
    *   Negative covariance: Relative high closing prices tend to occur with relative low volumes, and vice-versa.
*   **Cross-Sectional Ranking of Covariance:** `rank(covariance(...))` ranks this 5-period covariance across all assets. This identifies assets where the co-movement pattern between relative price and relative volume is strongest (most positive or most negative) compared to others.
*   **Inverse Relationship:** The `-1 *` multiplier inverts the ranked covariance. Therefore, a high positive alpha from this factor would correspond to assets exhibiting a strongly *negative* covariance between their relative closing price and their relative volume.
    *   **Overall Intuition:** This factor seeks to find assets where high relative closing prices are consistently associated with low relative volume, or low relative closing prices are consistently associated with high relative volume. This could be interpreted as a contrarian signal, where market moves are not being confirmed by broad participation, suggesting potential reversals. For example, a strong positive alpha might flag an asset closing relatively high but with significantly less volume than its peers, hinting at a weak rally.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #14

### Formula
`((-1 * rank(delta(returns, 3))) * correlation(open, volume, 10))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit. This is a product of two terms, one of which is negated. The sign and magnitude will depend on both components.

### Construction Idea and Analysis
This Alpha combines a short-term momentum signal with a price-volume correlation.
*   **Momentum Change:** `delta(returns, 3)` measures the 3-period change in returns, indicating acceleration or deceleration of momentum. `rank(...)` normalizes this across assets. The `-1 *` negates this, so a positive value here means *decreasing* momentum.
*   **Open Price-Volume Correlation:** `correlation(open, volume, 10)` measures the 10-period time-series correlation between raw opening price and raw volume for an asset. This assesses if high opens occur with high volume, or vice-versa.
*   **Combined Signal (Product):** The alpha is the product of the negated ranked momentum change and the open-volume correlation.
    *   **Overall Intuition:** This factor targets assets where momentum is significantly decelerating (or reversing) AND there's a specific price-volume relationship at the open. For instance, a strong positive alpha could arise if an asset's momentum is dropping sharply (large positive first term) and it exhibits a specific positive open-volume correlation (e.g., high opens on high volume). This could signal that the asset is losing steam despite strong initial price action, potentially preceding a trend reversal.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #15

### Formula
`(-1 * sum(rank(correlation(rank(high), rank(volume), 3)), 3))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha identifies assets with a persistent inverse relationship between their relative high prices and relative trading volume, looking for patterns in recent correlation.
*   **Relative High Price & Volume:** `rank(high)` and `rank(volume)` normalize an asset's highest price and trading volume against its peers, respectively.
*   **Short-Term Correlation:** `correlation(rank(high), rank(volume), 3)` calculates the 3-period time-series correlation between these ranked metrics. This checks if relative high prices consistently occur with relative high (or low) volume over a very recent period.
*   **Ranked & Smoothed Correlation:** `rank(correlation(...))` then ranks this short-term correlation cross-sectionally. `sum(..., 3)` further smooths this ranked correlation over 3 periods, adding a layer of persistence.
*   **Inverse Signal:** The `-1 *` multiplier suggests a preference for a strong *negative* and *persistent* correlation between relative high price and relative volume.
    *   **Overall Intuition:** This factor is likely a contrarian signal. A strong positive alpha would highlight assets that, over recent periods, consistently reached relatively high prices but on relatively low volume (suggesting weak rallies) or reached relatively low highs on high volume (suggesting accumulation near the lows). This could signal unsustainable price movements or accumulation for a potential reversal.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #16

### Formula
`(-1 * rank(covariance(rank(high), rank(volume), 5)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha is similar to Alpha #13, focusing on the covariance between relative high prices and relative volume, with an emphasis on inverse relationships.
*   **Relative High Price & Volume:** `rank(high)` and `rank(volume)` normalize the highest price and trading volume across all assets.
*   **Time-Series Covariance:** `covariance(rank(high), rank(volume), 5)` calculates the 5-period time-series covariance between these two ranked metrics. It assesses whether relative high prices tend to occur with relative high volume (positive covariance) or relative low volume (negative covariance).
*   **Ranked Covariance & Inverse Signal:** `rank(covariance(...))` ranks this 5-period covariance cross-sectionally. The `-1 *` multiplier inverts this ranked covariance.
    *   **Overall Intuition:** A high positive alpha from this factor would indicate assets exhibiting a strongly *negative* covariance between their relative high prices and relative volume. This suggests situations where high prices are not accompanied by strong volume, or low prices are accompanied by strong volume. This can be interpreted as a contrarian signal, where rallies with low volume are weak, or pullbacks with high volume represent accumulation, potentially signaling reversals.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #17

### Formula
`(((-1 * rank(ts_rank(close, 10))) * rank(delta(delta(close, 1), 1))) * rank(ts_rank((volume / adv20), 5)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `ts_rank` implies time-series ranking. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. This is a product of three ranked terms, one of which is negated. The sign and magnitude will depend on the signs and magnitudes of all three components.

### Construction Idea and Analysis
This Alpha combines relative price persistence, price acceleration, and relative volume activity to identify potential trading opportunities.
*   **Relative Price Persistence (Negated):** `(-1 * rank(ts_rank(close, 10)))` measures how consistently an asset's closing price has been ranked over the last 10 periods (time-series rank), and then ranks this persistence cross-sectionally. The `-1` multiplier inverts this signal, so a high positive alpha from this component would come from assets that have consistently been among the *lower* ranked in closing price persistence (i.e., less persistent high prices, or more persistent low prices).
*   **Price Acceleration:** `rank(delta(delta(close, 1), 1))` calculates the second derivative of the closing price (acceleration) and ranks it cross-sectionally. A high rank indicates high positive acceleration.
*   **Relative Volume Activity:** `rank(ts_rank((volume / adv20), 5))` measures how current volume compares to its 20-day average (`adv20`), ranks this ratio over 5 periods, and then ranks that time-series rank cross-sectionally. A high rank indicates relatively high recent volume activity.
*   **Combined Signal (Product):** The alpha is the product of these three ranked components.
    *   **Overall Intuition:** This factor likely seeks a specific confluence: assets that have shown *relative weakness or lack of upward persistence* in price (negative price persistence component becomes positive after negation), but are now experiencing *positive price acceleration* AND *high relative volume activity*. This combination could indicate assets that are potentially reversing from a downtrend or consolidation, with new conviction supporting the upward move.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #18

### Formula
`(-1 * rank(((stddev(abs((close - open)), 5) + (close - open)) + correlation(close, open, 10))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `stddev` is standard deviation.

### Signal Heuristic
Implicit: A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha combines intra-bar volatility, intra-bar price movement, and the correlation between close and open prices.
*   **Intra-Bar Volatility & Movement:** `stddev(abs((close - open)), 5)` measures the 5-period volatility of the absolute intra-bar price range. `(close - open)` is the current intra-bar price change. Their sum captures the overall recent dynamism and current direction of price movement within a bar.
*   **Close-Open Correlation:** `correlation(close, open, 10)` assesses the 10-period time-series correlation between the closing and opening prices. A high positive correlation means close and open prices tend to move together consistently.
*   **Combined Metric (Sum):** These three components are summed. A high value of this sum indicates high recent intra-bar volatility, strong current intra-bar movement, and/or a strong positive close-open correlation.
*   **Ranked & Inverted Signal:** `rank(...)` normalizes this sum cross-sectionally. The `-1 *` multiplier inverts the ranked signal.
    *   **Overall Intuition:** This factor likely acts as a contrarian signal. A strong positive alpha would arise from assets that have a relatively *low* sum of these components. This means assets with less recent intra-bar volatility, smaller intra-bar price changes, and/or weaker close-open correlations. Such assets might be considered "quieter" or consolidating, potentially signaling a forthcoming break-out or a reversal of a previous strong trend.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #19

### Formula
`((-1 * sign(((close - delay(close, 7)) + delta(close, 7)))) * (1 + rank((1 + sum(returns, 250)))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `delay` shifts data by `d` periods.

### Signal Heuristic
Implicit. This is a product of two terms, one of which determines the sign of the alpha.

### Construction Idea and Analysis
This Alpha combines a complex short-term momentum direction with a long-term return measure.
*   **Short-Term Momentum Direction (Negated):** `(-1 * sign(((close - delay(close, 7)) + delta(close, 7))))`. The expression `((close - delay(close, 7)) + delta(close, 7))` simplifies to `2 * (close - delay(close, 7))`, which is essentially `2 * delta(close, 7)`. Therefore, `sign(...)` determines the direction of the 7-period price change. The `-1` multiplier inverts this: if the asset is up over 7 periods, this term is -1; if down, it is +1. This term is a contrarian signal to 7-period momentum.
*   **Long-Term Relative Performance:** `(1 + rank((1 + sum(returns, 250))))`. `sum(returns, 250)` is the 250-period (approx. 1 trading year) cumulative return. `rank(...)` normalizes this long-term performance cross-sectionally. The `1 + ...` ensures this component is always positive and scaled. A high rank means strong long-term performance relative to peers.
*   **Combined Signal (Product):** The alpha is the product of the negated short-term momentum direction (contrarian) and the long-term relative performance (always positive).
    *   **Overall Intuition:** This factor is designed to find assets with strong long-term performance that are currently experiencing a short-term pullback. A strong positive alpha would be generated for assets with high long-term relative performance (positive second term) AND negative 7-period momentum (which makes the first term positive). This is a "buy the dip in a long-term uptrend" type of strategy.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #20

### Formula
`((( -1 * rank((open - delay(high, 1)))) * rank((open - delay(close, 1)))) * rank((open - delay(low, 1))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `delay` shifts data by `d` periods.

### Signal Heuristic
Implicit. This is a product of three ranked terms, one of which is negated. The sign and magnitude will depend on the signs and magnitudes of all three components.

### Construction Idea and Analysis
This Alpha aims to identify assets that are gapping up or down relative to their previous day's extreme prices. It's a "gap" strategy.
*   **Gap Measures:** The factor calculates three types of gaps relative to the previous day:
    1.  `open - delay(high, 1)`: Gap relative to yesterday's high. A positive value means opening above yesterday's high.
    2.  `open - delay(close, 1)`: Gap relative to yesterday's close. A positive value means opening above yesterday's close.
    3.  `open - delay(low, 1)`: Gap relative to yesterday's low. A positive value means opening above yesterday's low.
*   **Ranked Gaps:** Each of these three gap measures is ranked cross-sectionally. This normalizes the gap size relative to other assets, allowing for comparison across the market.
*   **Negated First Gap:** The `(-1 * rank((open - delay(high, 1))))` term negates the ranked gap relative to yesterday's high. This means assets with a relatively *small or negative* gap up above yesterday's high (i.e., opening near or below yesterday's high) would contribute a positive value to this term.
*   **Combined Signal (Product):** The alpha is the product of these three ranked and one negated gap measures.
    *   **Overall Intuition:** This factor is highly sensitive to opening price behavior. It seeks a specific combination of relative gap dynamics. For example, a strong positive alpha might occur if an asset opens with a relatively small gap up (or even a gap down) compared to yesterday's high, but simultaneously opens significantly above yesterday's close and low. This combination could signal a "false break" or a specific type of opening strength that the designer believes has predictive power for future price movements.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #21

### Formula
`((((sum(close, 8) / 8) + stddev(close, 8)) < (sum(close, 2) / 2)) ? (-1 * 1) : (((sum(close, 2) / 2) < ((sum(close, 8) / 8) - stddev(close, 8))) ? 1 : (((1 < (volume / adv20)) || ((volume / adv20) == 1)) ? 1 : (-1 * 1))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`stddev` is standard deviation. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
The alpha outputs either 1 (long signal), -1 (short signal), or another -1 (short signal from the volume condition).

### Construction Idea and Analysis
This is a complex conditional alpha that evaluates price momentum, volatility bands, and volume.
*   **Price Averages & Volatility Bands:**
    *   `SMA_8 = sum(close, 8) / 8`: 8-period Simple Moving Average.
    *   `StdDev_8 = stddev(close, 8)`: 8-period Standard Deviation.
    *   `Upper Band = SMA_8 + StdDev_8`
    *   `Lower Band = SMA_8 - StdDev_8`
    *   `SMA_2 = sum(close, 2) / 2`: 2-period Simple Moving Average (very short-term momentum).
*   **Conditional Logic:**
    1.  **Overbought Check:** `((Upper Band) < SMA_2)` - If the very short-term average is *above* the upper volatility band. This suggests an overbought condition.
        *   **If TRUE:** Alpha returns `-1` (a short signal, implying mean-reversion).
    2.  **Oversold Check:** (If not overbought) `(SMA_2 < (Lower Band))` - If the very short-term average is *below* the lower volatility band. This suggests an oversold condition.
        *   **If TRUE:** Alpha returns `1` (a long signal, implying mean-reversion).
    3.  **Volume Confirmation (If not Overbought/Oversold):** `((1 < (volume / adv20)) || ((volume / adv20) == 1))` - If the current volume is greater than or equal to `adv20` (average 20-day dollar volume). This indicates strong current trading activity.
        *   **If TRUE:** Alpha returns `1` (a long signal, possibly confirming a bullish bias when not in extreme overbought/oversold states).
        *   **If FALSE:** Alpha returns `-1` (a short signal).
*   **Overall Intuition:** This factor is a hybrid strategy. It attempts to trade mean-reversion by taking contrarian positions when an asset's very short-term price average moves beyond its 8-period volatility bands (overbought/oversold). If prices are within these bands, it then uses a volume filter to generate signals, possibly leaning bullish if volume is strong, and bearish if volume is weak.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #22

### Formula
`(-1 * (delta(correlation(high, volume, 5), 5) * rank(stddev(close, 20))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `stddev` is standard deviation. `delta` calculates period-over-period change.

### Signal Heuristic
Implicit. This is a product of two terms, one of which is negated. The sign and magnitude will depend on both components.

### Construction Idea and Analysis
This Alpha combines the change in the correlation between high prices and volume with the relative rank of price volatility.
*   **High-Price/Volume Correlation Change:**
    *   `correlation(high, volume, 5)` calculates the 5-period time-series correlation between an asset's high price and its trading volume. This gauges if high prices are consistently associated with high or low volume.
    *   `delta(correlation(high, volume, 5), 5)` then measures the 5-period change in this correlation. A positive value means the high-price/volume correlation is strengthening over the last 5 periods.
*   **Relative Price Volatility:** `rank(stddev(close, 20))` calculates the 20-period standard deviation of closing price (a measure of volatility) and then ranks it cross-sectionally. A high rank means the asset has relatively high price volatility compared to its peers.
*   **Combined Signal (Product & Negation):** The alpha is the product of these two components, multiplied by -1.
    *   **Overall Intuition:** This factor likely targets assets where there is a significant shift in the relationship between high prices and volume, especially within a context of high or low overall volatility. The `-1` multiplier often suggests a contrarian view. For example, a strong positive alpha might be generated if the high-price/volume correlation is *decreasing* (making `delta(...)` negative, and the `-1` multiplier makes the first term positive) in a highly volatile asset (high `rank(stddev(...))`). This could signal that in a volatile market, the previous positive confirmation between high prices and volume is breaking down, potentially indicating a reversal or a loss of upward momentum.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #23

### Formula
`(((sum(high, 20) / 20) < high) ? (-1 * delta(high, 2)) : 0)`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is a conditional alpha. `sum(high, 20) / 20` is a 20-period Simple Moving Average of high prices.

### Signal Heuristic
The alpha outputs either a negated 2-period change in high price, or 0. A non-zero output indicates a potential trading signal.

### Construction Idea and Analysis
This Alpha is designed to capture situations where the current high price is significantly above its recent moving average, indicating potential short-term reversals.
*   **Trend/Breakout Condition:** `(sum(high, 20) / 20) < high` checks if the current high price is greater than the 20-period moving average of high prices. This condition can signify an upward trend, a breakout, or an overextended move.
*   **Conditional Signal:**
    *   **If TRUE (Current high is above its recent average):** The alpha returns `(-1 * delta(high, 2))`.
        *   `delta(high, 2)` measures the 2-period change in high price. If `high` has been increasing, this will be positive.
        *   The `-1 *` inverts this. So, if the asset is in an uptrend/breakout, and its high price has been increasing, the alpha will be negative (potential short signal). If the high price has started to decrease (pullback within the breakout), the alpha will be positive (potential long signal based on mean reversion within the breakout). This is a contrarian signal to the short-term high price movement during an uptrend.
    *   **If FALSE (Current high is not above its recent average):** The alpha returns `0`. No signal is generated.
*   **Overall Intuition:** This factor seems to be a mean-reversion strategy focused on assets that are already in an uptrend (or experiencing a breakout). It looks for pullbacks in the high price within that uptrend to generate a long signal, or further increases in high price to generate a short signal. It selectively trades only when the asset shows strong recent upward movement.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #24

### Formula
`((((delta((sum(close, 100) / 100), 100) / delay(close, 100)) < 0.05) || ((delta((sum(close, 100) / 100), 100) / delay(close, 100)) == 0.05)) ? (-1 * (close - ts_min(close, 100))) : (-1 * delta(close, 3)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is a highly conditional alpha. `sum(close, 100) / 100` is a 100-period Simple Moving Average (SMA). `delay` shifts data. `ts_min` is a time-series operator.

### Signal Heuristic
The alpha outputs either a negated deviation from a 100-period minimum, or a negated 3-period price change. The condition is based on long-term price change relative to a delayed close.

### Construction Idea and Analysis
This Alpha is a complex, regime-switching strategy based on long-term price performance and short-term mean-reversion or momentum.
*   **Long-Term Performance Condition:** The core condition is `((delta((sum(close, 100) / 100), 100) / delay(close, 100)) <= 0.05)`.
    *   `SMA_100 = sum(close, 100) / 100`: The 100-period Simple Moving Average of closing prices.
    *   `delta(SMA_100, 100)`: Change in the 100-period SMA over the last 100 periods, indicating its long-term trend.
    *   `delay(close, 100)`: Closing price 100 periods ago.
    *   The entire expression calculates the percentage change in the 100-period SMA relative to the price 100 periods ago, effectively measuring the *slope* of the long-term trend.
    *   The condition `(... <= 0.05)` means: If the long-term trend (as measured by this percentage change in SMA) is relatively flat or positive by no more than 5%. This condition identifies assets that are either in a mild uptrend, sideways, or downtrend over the long term.
*   **Conditional Signal 1 (Long-Term Flat/Mild Trend):** If the condition is TRUE, the alpha returns `(-1 * (close - ts_min(close, 100)))`.
    *   `close - ts_min(close, 100)`: Current closing price minus the minimum closing price over the last 100 periods. This measures how far the price is from its 100-period low.
    *   The `-1 *` negates this. So, a positive alpha is generated when the price is near its 100-period low, indicating a "buy the dip" within a stable or mildly trending long-term environment.
*   **Conditional Signal 2 (Strong Long-Term Trend):** If the condition is FALSE (meaning the long-term trend is strongly positive, i.e., `> 0.05`), the alpha returns `(-1 * delta(close, 3))`.
    *   `delta(close, 3)`: The 3-period price change.
    *   The `-1 *` negates this. So, in a strong long-term uptrend, if the price *decreases* over the last 3 periods, the alpha is positive (a mean-reversion "buy the short-term dip" signal within a strong uptrend). If the price *increases* over the last 3 periods, the alpha is negative (a "fade the short-term rally" or "don't buy the continued short-term trend" signal).
*   **Overall Intuition:** This sophisticated factor attempts to adapt its trading logic based on the long-term market regime. In stable or mildly trending long-term markets, it looks for assets near their recent lows. In strongly trending long-term markets, it seeks short-term mean-reversion opportunities.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #25

### Formula
`rank(((((-1 * returns) * adv20) * vwap) * (high - close)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. A higher alpha value would suggest a stronger signal.

### Construction Idea and Analysis
This Alpha combines several market micro-structure and momentum indicators into a single ranked signal.
*   **Negated Returns:** `(-1 * returns)`: This term inverts the daily return. If returns are positive (price went up), this becomes negative. If returns are negative (price went down), this becomes positive. This hints at a potential contrarian element.
*   **Average Daily Volume:** `adv20`: Average daily dollar volume over 20 days. This is a measure of liquidity and institutional interest.
*   **VWAP:** `vwap`: Volume-Weighted Average Price. Represents the average price an asset traded at, weighted by volume, during the current period.
*   **Intra-Day Range Component:** `(high - close)`: The difference between the highest price and the closing price. A large positive value means the price moved significantly higher during the day but closed far from its peak, suggesting selling pressure or inability to hold gains. A zero or negative value means the close was at or near the high.
*   **Product of Components:** These four components are multiplied together.
    *   `(-1 * returns)` suggests fading momentum.
    *   `adv20 * vwap` acts as a scaling or liquidity filter.
    *   `(high - close)` adds information about intra-day selling pressure.
*   **Cross-Sectional Ranking:** The entire product is then ranked cross-sectionally.
*   **Overall Intuition:** This factor attempts to identify assets where a "fade" strategy might be effective, particularly for assets with significant liquidity (`adv20`), and where the intra-day price action shows signs of weakness (high `high - close`). For example, if an asset has negative returns (price went down, so `-1 * returns` is positive), is highly liquid, and `high - close` is large (closed far below its high), this would produce a large positive intermediate value, leading to a high rank. This suggests a continuation of downward pressure or that rallies are being sold into. Conversely, if an asset has positive returns (`-1 * returns` is negative) and `high - close` is small, it would contribute to a low (negative) ranked value.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #26

### Formula
`(-1 * ts_max(correlation(ts_rank(volume, 5), ts_rank(high, 5), 5), 3))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`ts_rank` implies time-series ranking. `ts_max` implies time-series maximum.

### Signal Heuristic
Implicit. A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha seeks to identify assets where the recent relationship between time-series ranked volume and time-series ranked high prices shows a specific pattern.
*   **Time-Series Ranked Volume and High:**
    *   `ts_rank(volume, 5)`: Ranks the current volume against its own values over the last 5 periods. A high rank means current volume is high relative to its recent history.
    *   `ts_rank(high, 5)`: Ranks the current high price against its own values over the last 5 periods. A high rank means current high price is high relative to its recent history.
*   **Correlation of Time-Series Ranks:** `correlation(ts_rank(volume, 5), ts_rank(high, 5), 5)` calculates the 5-period time-series correlation between these two time-series ranked metrics. This measures if high relative volume tends to occur with high relative high prices, and vice-versa, over the last 5 periods.
*   **Max Recent Correlation:** `ts_max(..., 3)` finds the maximum value of this 5-period correlation over the last 3 periods. This aims to capture the recent peak strength of this relationship.
*   **Inverted Signal:** The `-1 *` multiplier inverts the entire signal.
*   **Overall Intuition:** This factor seems to be a contrarian signal. A strong positive alpha would arise when the maximum recent correlation between relatively high volume and relatively high prices is *low or negative*. For example, if an asset is hitting high prices with *low* relative volume, or if high volume is occurring during periods of *low* high prices, this might indicate a divergence that could precede a reversal. The factor essentially looks for a recent breakdown in the expected positive relationship between price and volume when both are trending higher, or an unusual relationship when both are trending lower.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #27

### Formula
`((0.5 < rank((sum(correlation(rank(volume), rank(vwap), 6), 2) / 2.0))) ? (-1 * 1) : 1)`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `vwap` is volume-weighted average price. This is a conditional alpha.

### Signal Heuristic
The alpha outputs either -1 (short signal) or 1 (long signal).

### Construction Idea and Analysis
This Alpha is a conditional strategy that assesses the cross-sectional rank of a smoothed correlation between relative volume and relative VWAP.
*   **Relative Volume and VWAP:**
    *   `rank(volume)`: Ranks current trading volume cross-sectionally.
    *   `rank(vwap)`: Ranks current VWAP cross-sectionally.
*   **Correlation of Ranks:** `correlation(rank(volume), rank(vwap), 6)` calculates the 6-period time-series correlation between these two cross-sectionally ranked metrics. This measures the historical co-movement of an asset's relative trading activity and its relative fair value (VWAP).
*   **Smoothed Correlation Average:** `sum(correlation(...), 2) / 2.0` calculates a 2-period simple average of this 6-period correlation. This smoothing helps to reduce noise.
*   **Cross-Sectional Rank of Smoothed Average:** `rank(...)` then ranks this smoothed average correlation cross-sectionally. This identifies assets where this specific correlation pattern is relatively strong or weak compared to peers.
*   **Conditional Signal:**
    *   **If TRUE (`0.5 < rank(...)`):** If the cross-sectional rank of the smoothed correlation is greater than 0.5 (i.e., in the upper half of ranked correlations), the alpha returns `-1 * 1` (a short signal).
    *   **If FALSE (`rank(...) <= 0.5`):** If the cross-sectional rank of the smoothed correlation is not greater than 0.5 (i.e., in the lower half), the alpha returns `1` (a long signal).
*   **Overall Intuition:** This factor seems to be a contrarian strategy based on the relative strength of the relationship between relative volume and relative VWAP. If assets show a relatively *stronger* positive correlation (higher rank) between relative volume and relative VWAP (perhaps suggesting confirmation of a move), it generates a short signal. Conversely, if this correlation is relatively *w`eaker* (lower rank), it generates a long signal. This could be attempting to fade consensus or exploit situations where the market is either overly confident or overly pessimistic about a move.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #28

### Formula
`scale(((correlation(adv20, low, 5) + ((high + low) / 2)) - close))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`adv20` is average daily dollar volume over 20 days. `scale` is a function (likely for normalization).

### Signal Heuristic
Implicit. The alpha outputs a scaled value. A positive value implies a long signal, negative a short.

### Construction Idea and Analysis
This Alpha combines the correlation of average volume with low prices, the mid-point of the price range, and the closing price, then scales the result.
*   **Volume-Low Correlation:** `correlation(adv20, low, 5)` calculates the 5-period time-series correlation between the 20-day average daily dollar volume (`adv20`) and the current low price. This assesses if high liquidity tends to coincide with low prices, or vice-versa, over the recent past.
*   **Mid-Price:** `((high + low) / 2)` is the mid-point of the current period's price range.
*   **Combined Value:** `(correlation(adv20, low, 5) + mid_price - close)` combines these.
    *   A higher value of `correlation(adv20, low, 5)` would mean `adv20` and `low` are positively correlated (e.g., higher volume when prices are low).
    *   The difference `(mid_price - close)` indicates whether the closing price is above or below the mid-point of the daily range. A positive value means close is below mid-price, implying selling pressure.
*   **Scaling:** `scale(...)` normalizes the entire expression, typically to a range between -1 and 1, or 0 and 1, to make it comparable across assets.
*   **Overall Intuition:** This factor aims to capture assets where a particular relationship exists between liquidity, the daily price range, and the closing price. For example, a strong positive alpha could arise from an asset where there's a strong positive correlation between average volume and low prices (suggesting buying interest at dips), and the closing price is below the mid-point of the daily range (implying a slight intraday recovery or accumulation after a dip). This might be a "buy on weakness" type of signal, focusing on assets that show underlying strength or accumulation during intraday pullbacks.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #29

### Formula
`(min(product(rank(rank(scale(log(sum(ts_min(rank(rank((-1 * rank(delta((close - 1), 5))))), 2), 1))))), 1), 5) + ts_rank(delay((-1 * returns), 6), 5))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is an extremely complex alpha with multiple nested functions. `rank` implies cross-sectional ranking. `ts_min` is time-series minimum. `scale` normalizes data. `product` is the product of elements. `delay` shifts data. `ts_rank` is time-series ranking.

### Construction Idea and Analysis
This Alpha is extraordinarily intricate, combining deep nested rankings, scaling, logarithmic transformations, time-series operations, and a long-term return component.
*   **First Term (Intricate Momentum/Reversal Signal):**
    *   `delta((close - 1), 5)`: 5-period change in `(close - 1)`. This is effectively `delta(close, 5)`.
    *   `(-1 * rank(delta(close, 5)))`: Ranks the 5-period price change cross-sectionally and then negates it. This suggests a contrarian view to short-term momentum.
    *   `rank(rank(...))`: Double ranking. This further accentuates differences among the ranks.
    *   `ts_min(..., 2)`: 2-period time-series minimum of the double-ranked value.
    *   `sum(..., 1)`: Sum over 1 period (effectively just the current value).
    *   `log(...)`: Logarithmic transformation.
    *   `scale(...)`: Scaling.
    *   `rank(rank(...))`: Another double ranking.
    *   `product(..., 1)`: Product over 1 period (effectively just the current value).
    *   `min(..., 5)`: 5-period time-series minimum.
    *   **Interpretation of First Term:** This term is designed to find assets with persistent, relative long-term price underperformance, filtered and ranked multiple times to isolate the strongest contrarian candidates.
*   **Second Term (Delayed Inverse Momentum):**
    *   `delay((-1 * returns), 6)`: Inverse of returns, delayed by 6 periods. This means it looks at past price declines (which become positive after negation) with a lag.
    *   `ts_rank(..., 5)`: 5-period time-series rank of this delayed inverse return. This identifies assets that have had consistently higher past price declines (or lower past price increases) relative to their own recent history.
*   **Combined Signal (Sum):** The alpha is the sum of these two terms.
*   **Overall Intuition:** Given its extreme complexity, this factor is likely designed to uncover highly non-linear, multi-faceted relationships, possibly exploiting subtle arbitrage opportunities or persistent behavioral biases not captured by simpler factors. It seems to blend a very convoluted, potentially contrarian short-term signal with a medium-term measure of lagged inverse momentum. Without specific context, dissecting the exact intuition is highly speculative, but it suggests an attempt at finding deep mean-reversion or contrarian signals.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #30

### Formula
`(((1.0 - rank(((sign((close - delay(close, 1))) + sign((delay(close, 1) - delay(close, 2)))) + sign((delay(close, 2) - delay(close, 3)))))) * sum(volume, 5)) / sum(volume, 20))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `delay` shifts data. `sign` returns -1, 0, or 1 based on the sign of the input.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of price momentum and volume ratios.

### Construction Idea and Analysis
This Alpha combines a momentum consistency measure with a short-to-medium term volume ratio.
*   **Momentum Consistency (Numerator, first part):**
    *   `sign((close - delay(close, 1)))`: Direction of today's price change.
    *   `sign((delay(close, 1) - delay(close, 2)))`: Direction of yesterday's price change.
    *   `sign((delay(close, 2) - delay(close, 3)))`: Direction of the price change two days ago.
    *   `sum of signs`: This sums three consecutive daily price direction signals. The sum can range from -3 (three consecutive down days) to +3 (three consecutive up days). A value of 3 or -3 indicates strong consistent momentum. A value of 0 indicates mixed momentum.
    *   `rank(...)`: Ranks this sum of signs cross-sectionally. A higher rank means more positive, consistent momentum relative to peers.
    *   `1.0 - rank(...)`: This term effectively inverts the rank. So, assets with *less* positive consistent momentum (or more negative consistent momentum) will yield a higher value from this part. This suggests a contrarian approach to short-term momentum consistency.
*   **Volume Ratio (Numerator, second part & Denominator):**
    *   `sum(volume, 5)`: Sum of volume over the last 5 periods (short-term volume).
    *   `sum(volume, 20)`: Sum of volume over the last 20 periods (medium-term volume).
    *   `(sum(volume, 5) / sum(volume, 20))`: Ratio of short-term volume to medium-term volume. A value greater than 1 indicates recent acceleration in volume, while less than 1 indicates deceleration.
*   **Combined Signal (Product and Ratio):** The alpha is the product of the inverted momentum consistency rank and the short-to-medium term volume ratio.
*   **Overall Intuition:** This factor likely identifies assets where a recent shift in momentum consistency (e.g., a strong trend faltering) is accompanied by a change in volume dynamics. For instance, a high positive alpha could arise if an asset's short-term momentum consistency is weakening (high value from `1.0 - rank(...)`) AND it is experiencing a recent surge in volume (high `sum(volume, 5) / sum(volume, 20)`). This could signal a potential trend reversal or a significant change in market interest.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #31

### Formula
`((rank(rank(rank(decay_linear((-1 * rank(rank(delta(close, 10)))), 10)))) + rank((-1 * delta(close, 3)))) + sign(scale(correlation(adv20, low, 12))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is another highly complex alpha. `rank` implies cross-sectional ranking. `decay_linear` is a weighted moving average. `delta` calculates change. `scale` normalizes data. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. The alpha value is a sum of three components, making its direction and magnitude complex.

### Construction Idea and Analysis
This Alpha aggregates three distinct, complex signals related to long-term momentum, short-term momentum, and liquidity/price correlation.
*   **First Term (Deeply Processed Long-Term Momentum):** `rank(rank(rank(decay_linear((-1 * rank(rank(delta(close, 10)))), 10))))`
    *   `delta(close, 10)`: 10-period price change (long-term momentum).
    *   `(-1 * rank(rank(...)))`: Double ranked and negated. This is a strong contrarian signal to long-term momentum, emphasizing relative underperformance.
    *   `decay_linear(..., 10)`: A 10-period linearly decaying weighted average of this contrarian momentum signal. This adds smoothing and persistence.
    *   `rank(rank(rank(...)))`: Triple ranking. This further amplifies the cross-sectional differences of this already heavily processed signal.
    *   **Interpretation:** This term is designed to find assets with persistent, relative long-term price underperformance, filtered and ranked multiple times to isolate the strongest contrarian candidates.
*   **Second Term (Inverse Short-Term Momentum):** `rank((-1 * delta(close, 3)))`
    *   `(-1 * delta(close, 3))`: Negated 3-period price change. If price goes up, this is negative; if down, positive.
    *   `rank(...)`: Ranks this cross-sectionally. A high rank means relatively strong negative short-term momentum.
    *   **Interpretation:** This is a short-term mean-reversion signal, favoring assets that have recently experienced a relative price decline.
*   **Third Term (Liquidity-Low Price Correlation):** `sign(scale(correlation(adv20, low, 12)))`
    *   `correlation(adv20, low, 12)`: 12-period time-series correlation between 20-day average daily dollar volume and low price. Assesses if high liquidity tends to coincide with low prices, or vice-versa.
    *   `scale(...)`: Normalizes this correlation.
    *   `sign(...)`: Takes the sign of the scaled correlation. Returns 1 for positive correlation, -1 for negative, 0 for neutral.
    *   **Interpretation:** This term contributes a directional bias based on the relationship between liquidity and price lows. A positive value (from a positive correlation) implies that higher liquidity is associated with lower prices, which could be a bullish sign (accumulation).
*   **Combined Signal (Sum):** The alpha is the sum of these three components.
*   **Overall Intuition:** This factor is an extremely sophisticated blend of contrarian long-term momentum, mean-reverting short-term momentum, and a liquidity-driven directional filter. It attempts to identify assets where sustained long-term underperformance is combined with recent short-term dips, and potentially confirmed by a positive correlation between volume and low prices (suggesting accumulation). It's likely seeking assets poised for a significant rebound.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #32

### Formula
`(scale(((sum(close, 7) / 7) - close)) + (20 * scale(correlation(vwap, delay(close, 5), 230))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`scale` normalizes the input to a range (e.g., -1 to 1 or 0 to 1). `sum(close, 7) / 7` is a 7-period Simple Moving Average (SMA). `delay` shifts data.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of a short-term mean-reversion component and a long-term price-VWAP correlation.

### Construction Idea and Analysis
This Alpha is a composite factor combining a short-term mean-reversion signal with a long-term correlation between VWAP and lagged closing prices.
*   **Component 1 (Short-Term Mean Reversion):** `scale(((sum(close, 7) / 7) - close))`
    *   `SMA_7 = sum(close, 7) / 7`: 7-period Simple Moving Average of closing prices.
    *   `SMA_7 - close`: This measures the deviation of the current closing price from its 7-period average. A positive value means the close is below the SMA (oversold), and a negative value means it's above the SMA (overbought).
    *   `scale(...)`: Normalizes this deviation.
    *   **Intermediate Interpretation (Component 1):** This is a standard short-term mean-reversion signal. A positive scaled value suggests the asset is currently undervalued relative to its recent average, while a negative value suggests it's overvalued.
*   **Component 2 (Long-Term VWAP-Lagged Close Correlation):** `(20 * scale(correlation(vwap, delay(close, 5), 230))))`
    *   `delay(close, 5)`: Closing price delayed by 5 periods. This introduces a lag.
    *   `correlation(vwap, delay(close, 5), 230)`: Calculates the 230-period time-series correlation between the Volume-Weighted Average Price (VWAP) and the 5-period lagged closing price. This is a very long-term correlation measure, indicating if VWAP consistently moves with (or against) past closing prices.
    *   `scale(...)`: Normalizes this long-term correlation.
    *   `20 * ...`: Multiplies the scaled correlation by 20, amplifying its contribution to the overall alpha.
    *   **Intermediate Interpretation (Component 2):** This component assesses the long-term relationship between the market's "fair value" (VWAP) and its own past price movements. A positive correlation implies that fair value tends to follow past price trends, while a negative correlation suggests divergence. The large lookback period (230) makes it a very stable, long-term market structure indicator.
*   **Combined Signal (Sum):** The alpha is the sum of these two components.
    *   **Overall Intuition:** This factor attempts to combine a tactical short-term mean-reversion play with a strategic long-term market characteristic. It might generate a long signal if an asset is currently oversold (positive Component 1) and also exhibits a strong, long-term positive correlation between its VWAP and lagged prices (positive Component 2, suggesting robust price discovery mechanisms). The large multiplier on the second component implies that the long-term market structure plays a dominant role in the overall alpha signal.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #33

### Formula
`rank(((-1 * TSF(20 day ADX, 5)) + rank(delta(close, 5))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`ADX` is the Average Directional Index, a technical indicator of trend strength. `TSF` is Time Series Forecast (often a linear regression forecast). `rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit. A higher alpha value suggests a stronger signal.

### Construction Idea and Analysis
This Alpha combines a short-term forecast of trend strength (ADX) with a short-term price momentum signal, then ranks the combined result cross-sectionally.
*   **Component 1 (Negated Trend Strength Forecast):** `(-1 * TSF(20 day ADX, 5))`
    *   `20 day ADX`: The 20-day Average Directional Index, a popular indicator measuring the strength of a price trend (not its direction). Higher ADX values indicate a stronger trend.
    *   `TSF(..., 5)`: The 5-period Time Series Forecast of the 20-day ADX. This attempts to predict the future strength of the trend based on its recent behavior.
    *   `(-1 * ...)`: Negates the forecast. If the trend strength is predicted to increase, this component will be negative. If it's predicted to decrease, this will be positive. This suggests a contrarian view to future trend strength.
*   **Component 2 (Ranked Short-Term Momentum):** `rank(delta(close, 5))`
    *   `delta(close, 5)`: The 5-period price change, a measure of short-term momentum.
    *   `rank(...)`: Ranks this 5-period momentum cross-sectionally, identifying assets with relatively strong short-term price movements.
*   **Combined Signal (Sum & Rank):** The alpha sums these two components and then ranks the result cross-sectionally.
    *   **Overall Intuition:** This factor attempts to identify assets where a predicted *weakening* of trend strength (from Component 1) is combined with relatively *strong positive momentum* (from Component 2) or vice versa. For example, a high positive alpha could arise from an asset that is showing strong current momentum but whose underlying trend strength is predicted to wane. This could be a contrarian signal for assets with seemingly unsustainable momentum, or a trend-following signal if the components align differently. The cross-sectional ranking normalizes this combined signal across all assets.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #34

### Formula
`((rank(delay((close - open), 5)) + rank((-1 * returns))) * correlation(vwap, adv80, 10))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`delay` shifts data. `rank` implies cross-sectional ranking. `adv80` is average daily dollar volume over 80 days.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of a short-term mean-reversion component and a medium-term VWAP-volume correlation.

### Construction Idea and Analysis
This Alpha is a product of two main parts: a sum of two ranked short-term momentum-related signals and a correlation between VWAP and long-term average volume.
*   **Component 1 (Sum of Ranked Short-Term Signals):** `(rank(delay((close - open), 5)) + rank((-1 * returns)))`
    *   `delay((close - open), 5)`: The intra-bar price movement (close minus open) from 5 periods ago. This captures past intra-day strength/weakness.
    *   `rank(delay(...))`: Ranks this past intra-bar movement cross-sectionally.
    *   `(-1 * returns)`: Negated current daily returns. If returns are positive, this term is negative; if negative, positive. This introduces a contrarian element to current momentum.
    *   `rank((-1 * returns))`: Ranks this negated current return cross-sectionally.
    *   **Intermediate Interpretation (Component 1):** This component sums two ranked short-term signals. The first part looks at the relative strength of past intra-day moves, while the second looks at the relative weakness of current returns. A high sum suggests assets that previously showed strong intra-day moves and are currently experiencing relative negative returns (or vice versa depending on the original `close - open` direction).
*   **Component 2 (VWAP-Long Term Volume Correlation):** `correlation(vwap, adv80, 10)`
    *   `adv80`: Average daily dollar volume over 80 days. This represents long-term trading interest.
    *   `correlation(vwap, adv80, 10)`: Calculates the 10-period time-series correlation between the current Volume-Weighted Average Price (VWAP) and the 80-day average daily dollar volume (`adv80`). This assesses if the market's "fair value" (VWAP) consistently moves with (or against) long-term liquidity.
    *   **Intermediate Interpretation (Component 2):** This component provides context on the relationship between price discovery and sustained trading activity. A positive correlation implies that higher VWAP tends to occur with higher long-term volume, suggesting healthy market participation.
*   **Combined Signal (Product):** The alpha is the product of these two components.
    *   **Overall Intuition:** This factor attempts to find assets where a specific short-term pattern (blend of past intra-day moves and current inverse returns) is either confirmed or contradicted by the relationship between fair value and long-term liquidity. For example, a high positive alpha might arise if an asset is showing relative short-term weakness (positive Component 1) but also has a strong positive correlation between VWAP and long-term average volume (positive Component 2). This could suggest that the current weakness is a temporary dip within a fundamentally healthy, well-supported asset.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #35

### Formula
`((100 * (((close - delay(close, 20)) / delay(close, 20)) - ((close - delay(close, 10)) / delay(close, 10)))) / (1.0 + ((close - delay(close, 10)) / delay(close, 10))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`delay` shifts data. This Alpha calculates percentage price changes over different lookback periods.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the relative strength and acceleration of short-term and medium-term momentum.

### Construction Idea and Analysis
This Alpha is a momentum-based factor that compares a medium-term price change to a short-term price change, normalized by the short-term change. It aims to capture acceleration or deceleration in momentum.
*   **Medium-Term Price Change:** `MOM_20 = (close - delay(close, 20)) / delay(close, 20)`: Calculates the 20-period percentage price change.
*   **Short-Term Price Change:** `MOM_10 = (close - delay(close, 10)) / delay(close, 10)`: Calculates the 10-period percentage price change.
*   **Momentum Difference (Numerator):** `(MOM_20 - MOM_10)`: This term measures the difference between the medium-term and short-term momentum.
    *   If `MOM_20 > MOM_10` (and both are positive), it suggests momentum is accelerating.
    *   If `MOM_20 < MOM_10` (and both are positive), it suggests momentum is decelerating.
    *   If `MOM_20` is positive and `MOM_10` is negative, it suggests a recent reversal.
*   **Normalization (Denominator):** `(1.0 + MOM_10)`: This normalizes the momentum difference by the short-term momentum, effectively making the alpha a percentage of the short-term momentum. The `1.0` prevents division by zero if `MOM_10` is -1.
*   **Scaling:** The entire expression is multiplied by 100, likely to express the result as a percentage.
*   **Overall Intuition:** This factor is essentially a measure of "momentum of momentum" or price acceleration/deceleration.
    *   A positive alpha value indicates that the medium-term momentum is stronger than the short-term momentum, or that short-term momentum is accelerating relative to the medium-term, or reversing positively.
    *   A negative alpha value indicates the opposite.
    *   It seeks to identify turning points or continuation of trends based on the *rate of change* of price momentum rather than just its absolute level.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #36

### Formula
`(rank(sum(correlation(rank(volume), rank(adv20), 6), 2)) - 0.5)`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. The alpha value is centered around zero. A positive value might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha assesses the cross-sectional rank of a smoothed correlation between relative current volume and relative average volume.
*   **Relative Volume Measures:**
    *   `rank(volume)`: Ranks the current trading volume cross-sectionally.
    *   `rank(adv20)`: Ranks the 20-day average daily dollar volume cross-sectionally.
*   **Correlation of Ranks:** `correlation(rank(volume), rank(adv20), 6)` calculates the 6-period time-series correlation between these two cross-sectionally ranked metrics. This measures if current relative volume consistently moves with (or against) long-term average relative volume over the last 6 periods.
*   **Smoothed Correlation:** `sum(correlation(...), 2)` calculates the 2-period sum (or sum over 2 periods) of this 6-period correlation. Dividing by 2 would make it an average, but as written, it's a sum. This smooths the correlation signal.
*   **Cross-Sectional Rank:** `rank(sum(...))` then ranks this smoothed sum of correlations cross-sectionally.
*   **Centering:** Finally, `-0.5` centers the rank around zero.
*   **Overall Intuition:** This factor attempts to identify assets where the co-movement between current relative trading activity and long-term average relative trading activity shows a specific, persistent pattern relative to its peers. A high positive alpha would imply a strong and persistent positive correlation (or a strong negative correlation after rank transformation effects) between an asset's current relative volume and its average relative volume. This could indicate assets where volume patterns are either confirming or diverging from their long-term norms, relative to other assets.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #37

### Formula
`(rank(correlation(delay((open - close), 1), close, 200)) + rank((open - close)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `delay` shifts data.

### Signal Heuristic
Implicit. The alpha value is a sum of two ranked components. A higher value indicates a stronger signal.

### Construction Idea and Analysis
This Alpha combines a long-term correlation of previous day's intra-bar movement with closing prices, and a current day's intra-bar movement.
*   **Component 1 (Long-Term Correlation of Lagged Intra-Bar Move with Close):** `rank(correlation(delay((open - close), 1), close, 200))`
    *   `delay((open - close), 1)`: Yesterday's intra-bar movement (open minus close). A positive value means open was higher than close (selling pressure), negative means open was lower than close (buying pressure).
    *   `correlation(..., close, 200)`: Calculates the 200-period time-series correlation between yesterday's intra-bar movement and today's closing price. This assesses if past intra-day selling/buying pressure consistently precedes certain closing price behaviors over a very long period.
    *   `rank(...)`: Ranks this long-term correlation cross-sectionally.
    *   **Intermediate Interpretation (Component 1):** This component identifies assets where a specific historical relationship exists between the previous day's intra-day price action and the current day's closing price, relative to other assets.
*   **Component 2 (Current Intra-Bar Movement):** `rank((open - close))`
    *   `(open - close)`: Today's intra-bar movement. Positive if open > close, negative if open < close.
    *   `rank(...)`: Ranks this current intra-bar movement cross-sectionally.
    *   **Intermediate Interpretation (Component 2):** This component simply measures the relative current intra-day selling or buying pressure across assets.
*   **Combined Signal (Sum):** The alpha is the sum of these two ranked components.
    *   **Overall Intuition:** This factor seeks to identify assets where a long-term pattern of how past intra-day pressure relates to closing prices is combined with the current day's relative intra-day pressure. For example, a high positive alpha could be generated if an asset has a strong historical tendency for yesterday's selling pressure to lead to today's high closing price (positive long-term correlation, resulting in high rank) AND today's current intra-day pressure is also selling (positive `open - close`, resulting in high rank). This suggests a situation where selling pressure is being absorbed, leading to higher closes, potentially a bullish signal.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #38

### Formula
`((-1 * rank(Ts_Rank(close, 8))) * rank(Ts_Rank(adv20, 15)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `Ts_Rank` implies time-series ranking. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of an inverse price persistence and a volume persistence signal.

### Construction Idea and Analysis
This Alpha combines measures of price persistence and volume persistence, both ranked.
*   **Inverse Price Persistence:** `(-1 * rank(Ts_Rank(close, 8)))`
    *   `Ts_Rank(close, 8)`: Ranks the current closing price against its own values over the last 8 periods. A high rank means the current close is high relative to its recent history.
    *   `rank(...)`: Ranks this time-series rank cross-sectionally. A high rank means the asset has been showing relatively high price persistence compared to peers.
    *   `(-1 * ...)`: Negates this. So, a positive value in this component would come from assets that have shown *lower* relative price persistence (i.e., less consistently high closes). This is a contrarian price persistence signal.
*   **Volume Persistence:** `rank(Ts_Rank(adv20, 15))`
    *   `Ts_Rank(adv20, 15)`: Ranks the 20-day average daily dollar volume (`adv20`) against its own values over the last 15 periods. A high rank means `adv20` is high relative to its recent history, indicating persistent high liquidity.
    *   `rank(...)`: Ranks this time-series rank cross-sectionally. A high rank means the asset has been showing relatively high volume persistence compared to peers.
*   **Combined Signal (Product):** The alpha is the product of these two components.
    *   **Overall Intuition:** This factor attempts to identify assets that are experiencing a specific divergence between price persistence and volume persistence. A strong positive alpha could arise from an asset that is showing *low* relative price persistence (e.g., struggling to maintain high closes) but *high* relative volume persistence (consistently high liquidity). This could be interpreted as a market where strong volume is not translating into sustained higher prices, possibly indicating distribution or a failed rally. Conversely, it could also signal mean-reversion if low price persistence is accompanied by low volume persistence.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #39

### Formula
`((rank(decay_linear(delta((close), 2), 8)) - rank(decay_linear(correlation(((high * low) / 2), adv20, 8), 17))) * (-1 * rank(decay_linear(correlation(sum(high, 14), sum(adv20, 14), 14), 11))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is an extremely complex alpha. `rank` implies cross-sectional ranking. `decay_linear` is a weighted moving average. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the complex interaction of three highly processed terms.

### Construction Idea and Analysis
This Alpha is a highly convoluted, multi-factor blend that combines short-term price momentum, correlation of mid-price with liquidity, and correlation of high prices with liquidity, all processed with linear decay and multiple rankings.
*   **Term 1 (Decayed Price Momentum):** `rank(decay_linear(delta((close), 2), 8))`
    *   `delta(close, 2)`: 2-period price change (short-term momentum).
    *   `decay_linear(..., 8)`: Applies an 8-period linearly decaying weighted average to this momentum.
    *   `rank(...)`: Ranks this decayed momentum cross-sectionally.
    *   **Intermediate Interpretation:** Identifies assets with relatively strong recent price momentum, giving more weight to newer data.
*   **Term 2 (Decayed Mid-Price/Liquidity Correlation):** `rank(decay_linear(correlation(((high * low) / 2), adv20, 8), 17))`
    *   `((high * low) / 2)`: Approximates the mid-price of the daily range.
    *   `correlation(mid_price, adv20, 8)`: Calculates the 8-period correlation between this mid-price approximation and `adv20`. This checks the relationship between the daily price center and liquidity.
    *   `decay_linear(..., 17)`: Applies a 17-period linearly decaying weighted average to this correlation.
    *   `rank(...)`: Ranks this decayed correlation cross-sectionally.
    *   **Intermediate Interpretation:** Identifies assets where the relationship between their mid-price and long-term liquidity is relatively strong and persistent, giving more weight to recent correlation trends.
*   **Term 3 (Decayed High Price/Liquidity Correlation, Negated):** `(-1 * rank(decay_linear(correlation(sum(high, 14), sum(adv20, 14), 14), 11)))`
    *   `sum(high, 14)`: Sum of high prices over 14 periods.
    *   `sum(adv20, 14)`: Sum of `adv20` over 14 periods.
    *   `correlation(sum(high, 14), sum(adv20, 14), 14)`: Calculates the 14-period correlation between these summed values. This looks for a medium-term relationship between sustained high prices and sustained liquidity.
    *   `decay_linear(..., 11)`: Applies an 11-period linearly decaying weighted average.
    *   `rank(...)`: Ranks this decayed correlation cross-sectionally.
    *   `(-1 * ...)`: Negates this entire sub-term.
    *   **Intermediate Interpretation:** Identifies assets where the relationship between sustained high prices and sustained liquidity shows a specific *inverse* pattern relative to peers.
*   **Combined Signal:** The alpha is `(Term 1 - Term 2) * Term 3`.
    *   **Overall Intuition:** This factor is an extremely complex attempt to synthesize various momentum and volume/liquidity relationships across different timeframes. It's likely designed to capture subtle market inefficiencies that arise from the interaction of short-term price movements, mid-price formation, and liquidity dynamics. The extensive use of `decay_linear` suggests an emphasis on recent trends within these various components. A precise financial interpretation without extensive backtesting is very challenging.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #40

### Formula
`((rank(Ts_Rank(vwap, 9)) * rank(Ts_Rank(volume, 5))) * correlation(sum(high, 5), sum(adv20, 22), 7))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `Ts_Rank` implies time-series ranking. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. The alpha value's direction and magnitude depend on the interaction of ranked VWAP persistence, ranked volume persistence, and a correlation between summed high prices and summed average volume.

### Construction Idea and Analysis
This Alpha combines measures of VWAP persistence, volume persistence, and a correlation between aggregate high prices and aggregate liquidity.
*   **Term 1 (VWAP Persistence):** `rank(Ts_Rank(vwap, 9))`
    *   `Ts_Rank(vwap, 9)`: Ranks the current VWAP against its own values over the last 9 periods. A high rank means current VWAP is high relative to its recent history.
    *   `rank(...)`: Ranks this time-series rank cross-sectionally.
    *   **Intermediate Interpretation:** Identifies assets where VWAP has been consistently high relative to its recent history, indicating persistent buying interest at "fair value."
*   **Term 2 (Volume Persistence):** `rank(Ts_Rank(volume, 5))`
    *   `Ts_Rank(volume, 5)`: Ranks the current volume against its own values over the last 5 periods. A high rank means current volume is high relative to its recent history.
    *   `rank(...)`: Ranks this time-series rank cross-sectionally.
    *   **Intermediate Interpretation:** Identifies assets where current trading volume is consistently high relative to its very recent history, indicating persistent activity.
*   **Term 3 (High Price/Aggregate Liquidity Correlation):** `correlation(sum(high, 5), sum(adv20, 22), 7)`
    *   `sum(high, 5)`: Sum of high prices over 5 periods.
    *   `sum(adv20, 22)`: Sum of `adv20` (20-day average daily dollar volume) over 22 periods. This gives a long-term aggregate liquidity measure.
    *   `correlation(..., ..., 7)`: Calculates the 7-period time-series correlation between these summed values. This assesses the relationship between aggregate recent high prices and very long-term aggregate liquidity.
    *   **Intermediate Interpretation:** This component provides context on how aggregate high prices behave relative to sustained long-term liquidity. A positive correlation implies that periods of high aggregate highs tend to coincide with periods of high aggregate liquidity.
*   **Combined Signal (Product):** The alpha is the product of these three terms.
    *   **Overall Intuition:** This factor attempts to capture assets where persistent "fair value" (VWAP) and trading activity (volume) are combined with a specific relationship between aggregate high prices and long-term liquidity. For example, a strong positive alpha could arise from assets with high VWAP persistence, high volume persistence, AND a strong positive correlation between aggregated high prices and long-term liquidity. This could indicate assets in a robust uptrend, where price advances are confirmed by continuous buying at fair value and supported by ample liquidity.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #41

### Formula
`(((high * low)^0.5) - vwap)`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`((high * low)^0.5)` is the geometric mean of high and low prices, often used as a proxy for a "typical price" or "mid-point" of the daily range.

### Signal Heuristic
Implicit. A positive value implies the geometric mean of high/low is above VWAP.

### Construction Idea and Analysis
This Alpha calculates the difference between the geometric mean of the day's high and low prices and the Volume-Weighted Average Price (VWAP).
*   **Geometric Mean of High and Low:** `((high * low)^0.5)`
    *   This value represents a form of the "typical price" for the day, taking into account the full trading range. It tends to be lower than the arithmetic mean `(high + low) / 2`.
*   **Volume-Weighted Average Price (VWAP):** `vwap`
    *   Represents the average price an asset traded at, weighted by volume, during the current period. It's often considered a benchmark for the day's "fair value."
*   **Difference:** The alpha is the difference between these two values.
    *   **Positive Alpha:** If `(((high * low)^0.5) - vwap)` is positive, it means the geometric mean of the high and low prices was *above* the VWAP. This could suggest that the typical price during the day was generally higher than the price at which most volume was traded, potentially indicating that buying interest pushed prices higher but the bulk of trading happened at lower levels, or vice-versa depending on the interpretation of "typical price" vs "fair value". It could also imply that during the course of the day, prices were sustained at higher levels relative to where the majority of trading volume occurred.
    *   **Negative Alpha:** If the alpha is negative, it means the geometric mean was *below* the VWAP.
*   **Overall Intuition:** This factor attempts to capture the subtle relationship between the daily price range and the volume-weighted average price. It might be looking for divergences where the price action (reflected in high/low) is not fully supported or confirmed by the volume profile (VWAP).

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #42

### Formula
`(rank((vwap - close)) / rank((vwap + close)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `vwap` is volume-weighted average price.

### Signal Heuristic
Implicit. The alpha value is a ratio of two ranked components.

### Construction Idea and Analysis
This Alpha compares the ranked deviation of closing price from VWAP with the ranked sum of VWAP and closing price.
*   **Numerator (Ranked VWAP - Close):** `rank((vwap - close))`
    *   `vwap - close`: Measures how far the closing price is from VWAP. A positive value means close is below VWAP (selling pressure), negative means close is above VWAP (buying pressure).
    *   `rank(...)`: Ranks this deviation cross-sectionally. A high rank means the asset has a relatively large positive `vwap - close` (closed well below VWAP) or a relatively small negative `vwap - close`.
*   **Denominator (Ranked VWAP + Close):** `rank((vwap + close))`
    *   `vwap + close`: This is simply the sum of VWAP and close. It generally reflects the overall price level.
    *   `rank(...)`: Ranks this sum cross-sectionally. A high rank means the asset has a relatively high combined price level compared to others.
*   **Ratio:** The alpha is the ratio of these two ranked values.
    *   **Overall Intuition:** This factor attempts to normalize the importance of the VWAP-close deviation by the overall price level. A high positive alpha might occur when an asset closes significantly below its VWAP (high numerator rank) AND has a relatively lower overall price level (lower denominator rank, which would make the ratio larger). This could be a "buy on weakness" signal, emphasizing assets that are selling off from their "fair value" but are generally cheaper. Conversely, a low or negative alpha would imply the opposite. It is important to note that division by zero or near-zero values in the denominator's rank could lead to extreme values, so the context of the `rank` function implementation (e.g., handling ties, scaling) is crucial.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #43

### Formula
`(ts_rank((volume / adv20), 20) * ts_rank((-1 * delta(close, 7)), 8))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`ts_rank` implies time-series ranking. `adv20` is average daily dollar volume over 20 days.

### Signal Heuristic
Implicit. The alpha value is a product of two time-series ranked components.

### Construction Idea and Analysis
This Alpha combines a measure of persistent relative volume with a measure of persistent inverse short-term momentum.
*   **Persistent Relative Volume:** `ts_rank((volume / adv20), 20)`
    *   `(volume / adv20)`: Current volume divided by its 20-day average daily dollar volume. A value greater than 1 means current volume is above average.
    *   `ts_rank(..., 20)`: Ranks this ratio over the last 20 periods. A high `ts_rank` means the asset has consistently been trading at a relatively high volume compared to its 20-day average over the last 20 periods.
*   **Persistent Inverse Short-Term Momentum:** `ts_rank((-1 * delta(close, 7)), 8)`
    *   `delta(close, 7)`: The 7-period price change (short-term momentum).
    *   `(-1 * delta(close, 7))`: Negates this momentum. If price went up, this is negative; if down, positive.
    *   `ts_rank(..., 8)`: Ranks this negated momentum over the last 8 periods. A high `ts_rank` here means the asset has consistently been experiencing *negative* 7-period momentum (i.e., persistent price declines over 7-day windows) relative to its own recent history.
*   **Combined Signal (Product):** The alpha is the product of these two time-series ranked components.
    *   **Overall Intuition:** This factor seeks assets that are exhibiting a persistent pattern of high volume activity concurrent with a persistent pattern of short-term price declines. A strong positive alpha would arise when an asset has both consistently high relative volume AND consistently negative short-term momentum. This could indicate a scenario of heavy selling pressure or distribution, or perhaps a capitulation leading to a potential rebound if interpreted contrarian. It might also signal a strong downtrend being confirmed by volume.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #44

### Formula
`(-1 * correlation(high, rank(volume), 5))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking.

### Signal Heuristic
Implicit. A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha analyzes the short-term time-series correlation between the high price and the cross-sectionally ranked volume, then inverts the signal.
*   **Relative Volume:** `rank(volume)`: Ranks the current trading volume cross-sectionally, identifying assets with relatively high or low trading activity compared to peers.
*   **High Price:** `high`: The highest price reached during the period.
*   **Correlation:** `correlation(high, rank(volume), 5)`: Calculates the 5-period time-series correlation between the high price and the ranked volume. This assesses whether high prices tend to coincide with high relative volume (positive correlation) or low relative volume (negative correlation) over the last 5 periods.
*   **Inverse Signal:** The `-1 *` multiplier inverts this correlation. A strong positive alpha would correspond to a strong *negative* correlation.
*   **Overall Intuition:** This factor is likely a contrarian indicator. A strong positive alpha would occur when high prices are consistently associated with *low* relative volume over the last 5 periods. This could signal weak rallies where high prices are not being confirmed by broad market participation, suggesting potential reversals. Conversely, if high prices are consistently associated with high relative volume, this correlation would be positive, leading to a negative alpha.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #45

### Formula
`(-1 * ((rank((sum(delay(close, 5), 20) / 20)) * correlation(close, volume, 2)) * rank(correlation(sum(close, 5), sum(close, 20), 2))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `delay` shifts data. `sum(..., 20)/20` is a Simple Moving Average (SMA).

### Signal Heuristic
Implicit. The alpha value is a product of three terms, one of which is negated.

### Construction Idea and Analysis
This Alpha combines a lagged moving average, a short-term price-volume correlation, and a correlation of short-term and medium-term summed prices.
*   **Term 1 (Lagged SMA Rank):** `rank((sum(delay(close, 5), 20) / 20))`
    *   `delay(close, 5)`: Closing price lagged by 5 periods.
    *   `sum(delay(close, 5), 20) / 20`: 20-period SMA of the lagged closing price. This represents a smoothed view of past prices.
    *   `rank(...)`: Ranks this lagged SMA cross-sectionally. A high rank means the asset has a relatively high smoothed past price compared to peers.
*   **Term 2 (Short-Term Price-Volume Correlation):** `correlation(close, volume, 2)`
    *   Measures the 2-period time-series correlation between current closing price and current volume. This gauges if price and volume are moving together very recently.
*   **Term 3 (Ranked Price Sum Correlation):** `rank(correlation(sum(close, 5), sum(close, 20), 2))`
    *   `sum(close, 5)`: Sum of closing prices over 5 periods (short-term aggregate price).
    *   `sum(close, 20)`: Sum of closing prices over 20 periods (medium-term aggregate price).
    *   `correlation(..., ..., 2)`: Measures the 2-period time-series correlation between these two aggregate price sums. This checks for recent co-movement between short-term and medium-term price trends.
    *   `rank(...)`: Ranks this correlation cross-sectionally.
*   **Combined Signal (Product & Negation):** The alpha is the product of these three terms, multiplied by -1.
    *   **Overall Intuition:** This factor is highly complex, seeking to identify a specific confluence of factors. The `-1` suggests a contrarian or mean-reversion element. For example, a strong positive alpha might occur if:
        *   The lagged smoothed price is relatively low (low rank of Term 1, making it a smaller multiplier).
        *   The current price and volume are positively correlated (positive Term 2).
        *   The recent co-movement of short-term and medium-term aggregate prices shows a specific, perhaps negative, pattern (Term 3's rank might be low, implying a strong negative correlation after ranking effects, making it a smaller multiplier).
        The overall goal is likely to find assets where longer-term smoothed trends are diverging from very short-term price-volume action, and these divergences are themselves confirmed by a correlation between different summation periods.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #46

### Formula
`((0.25 < (((delay(close, 20) - delay(close, 10)) / 10) - ((delay(close, 10) - close) / 10))) ? (-1 * 1) : (((((delay(close, 20) - delay(close, 10)) / 10) - ((delay(close, 10) - close) / 10)) < 0) ? 1 : ((-1 * 1) * (close - delay(close, 1)))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is a highly conditional alpha. `delay` shifts data. The core component involves comparing average daily price changes over different lagged periods.

### Signal Heuristic
The alpha outputs either -1 (short signal), 1 (long signal), or a negated 1-period price change (potential mean-reversion).

### Construction Idea and Analysis
This Alpha is a complex, multi-condition regime-switching factor that analyzes price acceleration/deceleration over medium and short-term lagged periods.
*   **Core Momentum Component:** Let `MOM_AVG_20_10 = (delay(close, 20) - delay(close, 10)) / 10`. This is the average daily price change over the period 20 to 10 days ago.
*   Let `MOM_AVG_10_0 = (delay(close, 10) - close) / 10`. This is the average daily price change over the period 10 days ago to today.
*   The difference `(MOM_AVG_20_10 - MOM_AVG_10_0)` essentially measures the *acceleration* or *deceleration* of the average daily price change from an earlier period to a more recent period.
    *   A large positive value means the earlier average daily price change was significantly higher than the more recent one (momentum has slowed or reversed downwards).
    *   A large negative value means the earlier average daily price change was significantly lower than the more recent one (momentum has accelerated or reversed upwards).
*   **Conditional Logic:**
    1.  **Strong Deceleration/Reversal Downwards:** `(0.25 < (MOM_AVG_20_10 - MOM_AVG_10_0))`
        *   If the momentum has strongly decelerated or reversed downwards (the difference is greater than 0.25), the alpha returns `-1 * 1` (a short signal).
    2.  **Strong Acceleration/Reversal Upwards:** (If not condition 1) `((MOM_AVG_20_10 - MOM_AVG_10_0) < 0)`
        *   If the momentum has strongly accelerated or reversed upwards (the difference is negative), the alpha returns `1` (a long signal).
    3.  **Neutral/Moderate Momentum:** (If neither of the above) The alpha returns `(-1 * 1) * (close - delay(close, 1)))`.
        *   `close - delay(close, 1)` is the 1-period price change.
        *   `(-1 * ...)` negates this. So, in a neutral momentum environment, it acts as a short-term mean-reversion signal: long if price just went down, short if price just went up.
*   **Overall Intuition:** This factor dynamically switches between trend-following and mean-reversion based on a multi-period momentum acceleration metric. It attempts to short when upward momentum is rapidly decelerating or reversing downwards, and long when downward momentum is rapidly accelerating or reversing upwards. In more neutral states, it plays short-term mean-reversion.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #47

### Formula
`((((rank((1 / close)) * volume) / adv20) * ((high * rank((high - close))) / (sum(high, 5) / 5))) - rank((vwap - delay(vwap, 5))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `adv20` is average daily dollar volume over 20 days. `sum(high, 5)/5` is a 5-period SMA of high.

### Signal Heuristic
Implicit. The alpha value is a difference between two complex terms.

### Construction Idea and Analysis
This Alpha is an extremely complex blend of price inverse ranking, volume activity, price range analysis, and VWAP momentum.
*   **Term 1 (Price-Volume-Range Confluence):** `(((rank((1 / close)) * volume) / adv20) * ((high * rank((high - close))) / (sum(high, 5) / 5)))`
    *   `rank((1 / close))`: Ranks the inverse of closing price cross-sectionally. A high rank means the asset has a relatively *low* closing price.
    *   `* volume / adv20`: Multiplies by current volume, normalized by average volume. This adds liquidity and activity context.
    *   `high * rank((high - close))`: Combines the absolute high price with the rank of the intra-bar spread (`high - close`). A high `rank((high - close))` implies significant selling pressure during the day (closed far below high).
    *   `/ (sum(high, 5) / 5)`: Divides by the 5-period SMA of high prices, potentially normalizing this intra-bar component by recent high levels.
    *   **Interpretation of Term 1:** This is a highly convoluted measure that seems to look for assets that are relatively cheap (low close), have high volume activity relative to their average, and show signs of significant intra-day selling pressure from the highs.
*   **Term 2 (VWAP Momentum):** `rank((vwap - delay(vwap, 5)))`
    *   `vwap - delay(vwap, 5)`: The 5-period change in VWAP, representing VWAP momentum.
    *   `rank(...)`: Ranks this VWAP momentum cross-sectionally. A high rank means the asset has relatively strong positive VWAP momentum.
*   **Combined Signal (Difference):** The alpha is `Term 1 - Term 2`.
    *   **Overall Intuition:** This factor is highly specialized and difficult to interpret without deeper context. It essentially looks for a situation where assets exhibit a particular pattern of relative cheapness, high activity, and intra-day weakness (Term 1) AND a specific type of VWAP momentum (Term 2). For instance, a strong positive alpha might arise if assets are "cheap, active, and weak intraday" (positive Term 1) while experiencing relatively *low* VWAP momentum (low rank of Term 2). This could be a complex contrarian signal or a very niche momentum strategy.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #48

### Formula
`(indneutralize(((correlation(delta(close, 1), delta(delay(close, 1), 1), 250) * delta(close, 1)) / close), IndClass.subindustry) / sum(((delta(close, 1) / delay(close, 1))^2), 250))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`indneutralize` removes industry-specific biases. `delta` calculates change. `delay` shifts data.

### Signal Heuristic
Implicit. The alpha value is a ratio of two complex terms, after industry neutralization.

### Construction Idea and Analysis
This Alpha measures industry-neutralized long-term momentum consistency, normalized by historical volatility.
*   **Numerator (Industry-Neutralized Momentum Consistency):** `indneutralize(((correlation(delta(close, 1), delta(delay(close, 1), 1), 250) * delta(close, 1)) / close), IndClass.subindustry)`
    *   `delta(close, 1)`: Current 1-period price change.
    *   `delta(delay(close, 1), 1)`: Previous 1-period price change.
    *   `correlation(..., ..., 250)`: Calculates the 250-period (long-term) time-series correlation between today's price change and yesterday's price change. This measures the persistence of daily price movements. A high positive correlation means price changes are persistent (trending), while a negative correlation means they are mean-reverting.
    *   `* delta(close, 1) / close`: Multiplies this correlation by the current daily return. This combines the direction of current momentum with the persistence of momentum.
    *   `indneutralize(..., IndClass.subindustry)`: Removes the sub-industry bias from this momentum consistency measure. This ensures the signal is specific to the asset, not just its industry.
    *   **Interpretation of Numerator:** This term assesses assets that exhibit a strong and *industry-neutralized* long-term consistency in their daily price movements, magnified by their current daily return.
*   **Denominator (Historical Volatility):** `sum(((delta(close, 1) / delay(close, 1))^2), 250)`
    *   `delta(close, 1) / delay(close, 1)`: Daily percentage return.
    *   `(...)^2`: Squares the daily percentage return (related to variance).
    *   `sum(..., 250)`: Sums these squared returns over 250 periods. This is proportional to the 250-period historical variance (or squared volatility).
    *   **Interpretation of Denominator:** This term acts as a normalization factor, scaling the numerator by the asset's historical volatility.
*   **Combined Signal (Ratio):** The alpha is the numerator divided by the denominator.
    *   **Overall Intuition:** This factor attempts to find assets with highly persistent (trending) or mean-reverting daily price movements, adjusted for their industry and normalized by their own historical volatility. A strong positive alpha would likely signal assets with highly persistent daily price movements (e.g., strong positive trend continuation) that are also currently moving in that direction, adjusted for their risk level. Conversely, a negative alpha might indicate assets with consistent mean-reversion patterns.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #49

### Formula
`(((delay(close, 20) - delay(close, 10)) / 10) - ((delay(close, 10) - close) / 10)) < (-1 * 0.1)) ? 1 : ((-1 * 1) * (close - delay(close, 1))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is a conditional alpha. `delay` shifts data. The core component involves comparing average daily price changes over different lagged periods.

### Signal Heuristic
The alpha outputs either 1 (long signal) or a negated 1-period price change (potential mean-reversion).

### Construction Idea and Analysis
This Alpha is a conditional strategy similar to Alpha #46, but with a different threshold and simplified conditions. It analyzes price acceleration/deceleration over medium and short-term lagged periods.
*   **Core Momentum Component:** Let `MOM_AVG_20_10 = (delay(close, 20) - delay(close, 10)) / 10`. This is the average daily price change over the period 20 to 10 days ago.
*   Let `MOM_AVG_10_0 = (delay(close, 10) - close) / 10`. This is the average daily price change over the period 10 days ago to today.
*   The difference `(MOM_AVG_20_10 - MOM_AVG_10_0)` measures the *acceleration* or *deceleration* of the average daily price change from an earlier period to a more recent period.
*   **Conditional Logic:**
    1.  **Strong Acceleration/Reversal Upwards:** `((MOM_AVG_20_10 - MOM_AVG_10_0) < (-1 * 0.1))`
        *   If the momentum has strongly accelerated or reversed upwards (the difference is less than -0.1), the alpha returns `1` (a long signal). This is a strong bullish signal, indicating that recent average price changes are significantly more positive (or less negative) than earlier average price changes.
    2.  **Neutral/Moderate Momentum:** (If not condition 1) The alpha returns `((-1 * 1) * (close - delay(close, 1)))`.
        *   `close - delay(close, 1)` is the 1-period price change.
        *   `(-1 * ...)` negates this. So, in a neutral momentum environment, it acts as a short-term mean-reversion signal: long if price just went down, short if price just went up.
*   **Overall Intuition:** This factor primarily seeks to identify assets experiencing a strong upward acceleration in their average daily price change (momentum of momentum), generating a long signal. In other, less extreme momentum states, it defaults to a short-term mean-reversion strategy. It attempts to capture assets where momentum is significantly improving.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #50

### Formula
`(-1 * ts_max(rank(correlation(rank(volume), rank(vwap), 5)), 5))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `ts_max` implies time-series maximum. `vwap` is volume-weighted average price.

### Signal Heuristic
Implicit. A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha is designed to identify assets where the recent peak cross-sectional correlation between relative volume and relative VWAP is low or negative, indicating a divergence.
*   **Relative Volume and VWAP:**
    *   `rank(volume)`: Ranks current trading volume cross-sectionally.
    *   `rank(vwap)`: Ranks current VWAP cross-sectionally.
*   **Correlation of Ranks:** `correlation(rank(volume), rank(vwap), 5)` calculates the 5-period time-series correlation between these two cross-sectionally ranked metrics. This measures if relative volume tends to move with (or against) relative VWAP over the last 5 periods.
*   **Ranked Correlation:** `rank(correlation(...))` then ranks this 5-period correlation cross-sectionally. A high rank means the correlation is relatively strong and positive compared to other assets.
*   **Max Recent Ranked Correlation:** `ts_max(rank(correlation(...)), 5)` finds the maximum value of this ranked correlation over the last 5 periods. This captures the peak strength of this relationship recently.
*   **Inverted Signal:** The `-1 *` multiplier inverts the entire signal.
*   **Overall Intuition:** This factor seems to be a contrarian signal. A strong positive alpha would arise when the maximum recent cross-sectional rank of the correlation between relative volume and relative VWAP is *low or negative*. This indicates situations where a positive co-movement between relative volume and relative VWAP has been weak or absent recently. For example, if an asset's VWAP has been increasing but its volume has not been relatively high (or vice-versa), leading to a low or negative correlation, this might be a bearish divergence signal which, after inversion, becomes a bullish alpha. It essentially looks for a recent breakdown in the expected positive relationship between "fair value" and trading activity.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #51

### Formula
`(((delay(close, 20) - delay(close, 10)) / 10) - ((delay(close, 10) - close) / 10)) < (-1 * 0.05)) ? 1 : ((-1 * 1) * (close - delay(close, 1))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This is a conditional alpha, almost identical to Alpha #49, but with a different threshold for the momentum acceleration. `delay` shifts data.

### Signal Heuristic
The alpha outputs either 1 (long signal) or a negated 1-period price change (potential mean-reversion).

### Construction Idea and Analysis
This Alpha is a conditional strategy very similar to Alpha #49, analyzing price acceleration/deceleration over medium and short-term lagged periods, but with a less aggressive threshold.
*   **Core Momentum Component:** Let `MOM_AVG_20_10 = (delay(close, 20) - delay(close, 10)) / 10`. This is the average daily price change over the period 20 to 10 days ago.
*   Let `MOM_AVG_10_0 = (delay(close, 10) - close) / 10`. This is the average daily price change over the period 10 days ago to today.
*   The difference `(MOM_AVG_20_10 - MOM_AVG_10_0)` measures the *acceleration* or *deceleration* of the average daily price change.
*   **Conditional Logic:**
    1.  **Significant Acceleration/Reversal Upwards:** `((MOM_AVG_20_10 - MOM_AVG_10_0) < (-1 * 0.05))`
        *   If the momentum has significantly accelerated or reversed upwards (the difference is less than -0.05), the alpha returns `1` (a long signal). This is a bullish signal, indicating that recent average price changes are more positive (or less negative) than earlier average price changes.
    2.  **Neutral/Moderate Momentum:** (If not condition 1) The alpha returns `((-1 * 1) * (close - delay(close, 1)))`.
        *   As in Alpha #49, this acts as a short-term mean-reversion signal in less extreme momentum environments.
*   **Overall Intuition:** This factor is fundamentally the same as Alpha #49 but uses a less stringent threshold (`-0.05` instead of `-0.1`) for generating the strong long signal based on momentum acceleration. This means it will likely trigger the long signal more frequently or under less extreme conditions of momentum improvement.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #52

### Formula
`(((-1 * ts_min(low, 5)) + delay(ts_min(low, 5), 5)) * rank(((sum(returns, 240) - sum(returns, 20)) / 220))) * ts_rank(volume, 5)`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`ts_min` implies time-series minimum. `delay` shifts data. `rank` implies cross-sectional ranking. `ts_rank` implies time-series ranking.

### Signal Heuristic
Implicit. The alpha value is a product of three complex terms.

### Construction Idea and Analysis
This Alpha combines a short-term low-price trend, a long-term momentum difference, and short-term volume persistence.
*   **Term 1 (Low Price Trend):** `(-1 * ts_min(low, 5)) + delay(ts_min(low, 5), 5))`
    *   `ts_min(low, 5)`: The minimum low price over the last 5 periods.
    *   `delay(ts_min(low, 5), 5)`: The minimum low price over the 5 periods ending 5 days ago.
    *   This term effectively measures the change in the 5-day rolling minimum low price over the last 5 days, but inverted due to the `-1 *`. A positive value here means the current 5-day minimum low is *higher* than the previous 5-day minimum low, indicating an upward trend in recent lows (or less negative movement).
    *   **Term 2 (Long-Term Momentum Difference Rank):** `rank(((sum(returns, 240) - sum(returns, 20)) / 220))`
        *   `sum(returns, 240)`: 240-period cumulative return (approximately 1 year).
        *   `sum(returns, 20)`: 20-period cumulative return (short-term).
        *   `((sum(returns, 240) - sum(returns, 20)) / 220)`: This calculates the average return over the period from 240 days ago to 20 days ago (excluding the most recent 20 days). This is a long-term momentum measure that excludes the very recent past.
        *   `rank(...)`: Ranks this long-term momentum measure cross-sectionally. A high rank means strong long-term momentum (excluding recent).
    *   **Term 3 (Short-Term Volume Persistence):** `ts_rank(volume, 5)`
        *   Ranks current volume against its own values over the last 5 periods. A high rank means current volume is high relative to its recent history.
    *   **Combined Signal (Product):** The alpha is the product of these three terms.
        *   **Overall Intuition:** This factor looks for assets that are showing:
            1.  An upward trend in their recent minimum low prices (positive Term 1).
            2.  Strong long-term momentum (excluding the very recent past) relative to peers (high rank of Term 2).
            3.  Consistent high trading volume relative to their own recent history (high rank of Term 3).
            This combination might signal assets that are in a sustained long-term uptrend (confirmed by earlier momentum), consolidating constructively (rising lows), and attracting continued trading interest (volume persistence). This appears to be a multi-faceted trend-following or momentum-continuation signal.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #53

### Formula
`(-1 * delta((((close - low) - (high - close)) / (close - low)), 9))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
The term `((close - low) - (high - close))` is related to the close price relative to the daily range, and can be simplified. `delta` calculates the change over a period.

### Signal Heuristic
Implicit. The alpha's value depends on the 9-period change in a normalized price range metric, inverted.

### Construction Idea and Analysis
This Alpha measures the 9-period change in a metric that reflects the closing price's position within the daily range, normalized by the range from low to close.
*   **Core Metric (Numerator):** `(close - low) - (high - close)`
    *   `close - low`: Distance from the day's low to the close.
    *   `high - close`: Distance from the day's high to the close.
    *   The difference `(close - low) - (high - close)` can be positive (closed closer to high than low), negative (closed closer to low than high), or zero (closed exactly in the middle of high and low relative to close). It effectively indicates whether buying pressure (`close - low` dominates) or selling pressure (`high - close` dominates) drove the close within the range.
*   **Normalization (Denominator):** `(close - low)`
    *   This normalizes the numerator by the distance from the day's low to the close. This makes the overall ratio reflect how significant the closing price's position within the range is, relative to the upward movement from the low.
*   **Overall Ratio:** `(((close - low) - (high - close)) / (close - low))`
    *   This ratio indicates the relative strength or weakness of the close within the day's range, weighted by the `close - low` movement.
*   **9-Period Change:** `delta(Ratio, 9)` calculates the 9-period change in this ratio. A positive `delta` means the ratio has increased over 9 periods, suggesting a shift towards stronger closes relative to the low-to-close range.
*   **Inverted Signal:** The `(-1 * ...)` inverts the 9-period change.
*   **Overall Intuition:** This factor is likely a mean-reversion or momentum continuation signal based on the persistence of intra-day closing behavior. A strong positive alpha would arise if this ratio has *decreased* significantly over the last 9 periods. This means the asset has been consistently closing weaker relative to its low-to-close range. The inversion suggests that a decrease in this "relative closing strength" might be a buy signal (anticipating a bounce after a period of weak closes), or vice-versa.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #54

### Formula
`((-1 * ((low - close) * (open^5))) / ((low - high) * (close^5)))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
This alpha involves powers of `open` and `close` prices, amplifying their magnitudes. The terms `low - close` and `low - high` are measures of intra-day price differences.

### Signal Heuristic
Implicit. The alpha's value depends on the ratio of two intra-day price metrics, scaled by high powers of `open` and `close`, and inverted.

### Construction Idea and Analysis
This Alpha is a complex ratio that captures the interaction between intra-day price movements (`low - close`, `low - high`) and the relative magnitudes of the `open` and `close` prices.
*   **Numerator Component:** `(-1 * (low - close) * (open^5))`
    *   `low - close`: This term is positive if the close is above the low, and negative if the close is below the low. It measures the distance the price moved from the low to the close.
    *   `open^5`: The opening price raised to the power of 5. This term will significantly amplify the influence of the opening price, making the alpha sensitive to assets with higher opening prices.
    *   The `(-1 * ...)` multiplier inverts the sign of this product. So, if `low - close` is positive (close above low), and `open` is high, this part becomes a large negative number.
*   **Denominator Component:** `((low - high) * (close^5))`
    *   `low - high`: This term is always negative (or zero), representing the daily range as a negative value.
    *   `close^5`: The closing price raised to the power of 5, amplifying the influence of the closing price.
*   **Ratio:** The alpha is the ratio of these two components.
*   **Overall Intuition:** This factor is a micro-structure alpha that looks for specific intra-day price patterns combined with the absolute levels of open and close. The high powers (`^5`) on `open` and `close` mean it will strongly favor or penalize assets with higher nominal prices.
    *   Consider the sign: `(low - high)` is always negative. So the denominator is always negative.
    *   If `(low - close)` is positive (close above low), the `(-1 * (low - close))` becomes negative. A negative numerator divided by a negative denominator results in a *positive* alpha. This occurs when the close is above the low.
    *   If `(low - close)` is negative (close below low), the `(-1 * (low - close))` becomes positive. A positive numerator divided by a negative denominator results in a *negative* alpha. This occurs when the close is below the low.
    *   Therefore, a positive alpha generally signals that the closing price was above the day's low, while a negative alpha signals the closing price was below the day's low. The scaling by `open^5` and `close^5` will introduce a strong bias towards higher-priced stocks.
    *   It likely aims to find assets with specific intra-day closing strengths or weaknesses, particularly for higher-priced securities.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #55

### Formula
`(-1 * correlation(rank(((close - ts_min(low, 12)) / (ts_max(high, 12) - ts_min(low, 12)))), rank(volume), 6))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `ts_min` and `ts_max` are time-series operators. The term `((close - ts_min(low, 12)) / (ts_max(high, 12) - ts_min(low, 12)))` is a form of Stochastic Oscillator or a price position relative to its 12-period high-low range.

### Signal Heuristic
Implicit. A higher positive value (due to the -1 multiplier) might indicate a stronger signal for the intended direction.

### Construction Idea and Analysis
This Alpha measures the 6-period time-series correlation between the cross-sectionally ranked position of the closing price within its recent 12-period range and the cross-sectionally ranked trading volume.
*   **Price Position within Range (Stochastic-like):** Let `Price_Oscillator = ((close - ts_min(low, 12)) / (ts_max(high, 12) - ts_min(low, 12)))`
    *   `ts_min(low, 12)`: The lowest low over the last 12 periods.
    *   `ts_max(high, 12)`: The highest high over the last 12 periods.
    *   This oscillator calculates where the current `close` stands within the 12-period high-low range. A value near 1 means `close` is near the 12-period high, and near 0 means `close` is near the 12-period low.
*   **Ranked Price Position:** `rank(Price_Oscillator)`: Ranks this oscillator value cross-sectionally. A high rank means the asset's close is relatively high within its 12-period range compared to other assets.
*   **Ranked Volume:** `rank(volume)`: Ranks the current trading volume cross-sectionally.
*   **Correlation of Ranks:** `correlation(rank(Price_Oscillator), rank(volume), 6)`: Calculates the 6-period time-series correlation between these two ranked metrics. This checks if the relative position of the close within its range consistently moves with (or against) relative trading volume over the last 6 periods.
*   **Inverted Signal:** The `(-1 * ...)` multiplier inverts the correlation.
*   **Overall Intuition:** This factor is likely a contrarian signal. A strong positive alpha would arise when there is a strong *negative* correlation between the relative position of the closing price within its recent range and the relative trading volume. For example, if an asset is closing high within its 12-period range (high `rank(Price_Oscillator)`) but on relatively low volume (low `rank(volume)`), this would create a negative correlation. The inversion would make this a positive alpha, suggesting a potential short signal for an unconfirmed rally, or vice versa for a potential long signal during an unconfirmed dip. It looks for divergences between relative price strength and relative market participation.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)

---

## Alpha #56

### Formula
`(0 - (1 * (rank((sum(returns, 10) / sum(sum(returns, 2), 3))) * rank((returns * cap)))))`

### Parameters
*   Initial Capital: N/A
*   Trade Size (Margin): N/A
*   Exit Horizon: N/A
*   Transaction Fee: N/A
*   Leverage: N/A

### Performance Metrics
*   **Total Return:** N/A
*   **Max Drawdown:** N/A
*   **Total Trades:** N/A
*   **Win Rate:** N/A
*   **Profit Factor:** N/A
*   **Avg. Trade P/L:** N/A

### Simplification Note
`rank` implies cross-sectional ranking. `cap` likely refers to market capitalization.

### Signal Heuristic
Implicit. The alpha is a negated product of two ranked terms.

### Construction Idea and Analysis
This Alpha combines a relative short-to-very-short term momentum ratio with a relative market-cap-weighted return.
*   **Term 1 (Momentum Ratio Rank):** `rank((sum(returns, 10) / sum(sum(returns, 2), 3)))`
    *   `sum(returns, 10)`: 10-period cumulative return (short-term momentum).
    *   `sum(returns, 2)`: 2-period cumulative return (very short-term momentum).
    *   `sum(sum(returns, 2), 3)`: Sum of the 2-period returns over the last 3 periods. This creates a smoothed very short-term momentum.
    *   `(sum(returns, 10) / sum(sum(returns, 2), 3))`: Ratio of short-term momentum to smoothed very short-term momentum. This highlights assets where short-term momentum is strong relative to the very immediate past.
    *   `rank(...)`: Ranks this ratio cross-sectionally. A high rank means the asset's short-term momentum is relatively strong compared to its very short-term momentum.
*   **Term 2 (Market-Cap Weighted Returns Rank):** `rank((returns * cap))`
    *   `returns * cap`: Current daily return multiplied by market capitalization. This gives a measure of the dollar impact of the daily return.
    *   `rank(...)`: Ranks this market-cap weighted return cross-sectionally. A high rank means the asset has a relatively high dollar impact return.
*   **Combined Signal (Negated Product):** The alpha is `(0 - (1 * (Ranked_Momentum_Ratio * Ranked_Market_Cap_Returns)))`. This effectively negates the product of the two ranked terms.
*   **Overall Intuition:** This factor is designed to find assets where a specific relationship exists between their short-term momentum profile and the dollar impact of their recent returns. The negation suggests a contrarian approach. A strong positive alpha would arise when the product of the two ranked terms is *low or negative*.
    *   This could happen if an asset has weak short-term momentum relative to very short-term momentum (low rank in Term 1) AND a low market-cap weighted return (low rank in Term 2). This might target smaller, underperforming assets.
    *   Conversely, if an asset has high momentum (high rank in Term 1) and high dollar impact returns (high rank in Term 2), the product would be large and positive, leading to a large negative alpha.
    *   The factor appears to be seeking out situations that are *not* strongly confirming, potentially for mean-reversion.

### Conclusion
N/A (Performance data not available from source)

### Equity Curve
N/A (equity curve not available from source)