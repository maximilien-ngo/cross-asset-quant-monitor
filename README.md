# Cross-Asset Quant Monitor

A Python quantitative research project for cross-asset market monitoring, statistical signal detection, systematic backtesting and FX risk analysis.

## Project overview

The framework transforms historical market prices into interpretable quantitative indicators, identifies unusual market movements and evaluates a simple systematic trading strategy against a benchmark.

**Research workflow:** Market data → Feature engineering → Signal detection → Backtesting → Risk assessment

## Market universe

| Asset class | Instrument | Yahoo Finance ticker |
|---|---|---|
| Equity | S&P 500 | `^GSPC` |
| Equity | Euro Stoxx 50 | `^STOXX50E` |
| Volatility | VIX | `^VIX` |
| FX | EUR/USD | `EURUSD=X` |

The standalone signal detector also accepts other supported tickers, including LVMH, gold and the Nasdaq 100.

## 1. Quantitative market indicators

| Indicator | Definition | Purpose |
|---|---|---|
| Daily log return | ln(P(t)/P(t−1)) | Daily market movement |
| 20-day momentum | P(t)/P(t−20) − 1 | Directional trend |
| Annualized realized volatility | std(last 20 log returns) × √252 | Market risk |
| Return Z-score | (return − rolling mean) / rolling standard deviation | Statistical anomaly detection |

Run the cross-asset monitor with `python main.py`.

## 2. Trading Signal Detection

The standalone detector calculates the return Z-score using the previous 20 daily returns, excluding the current observation. Momentum and realized volatility provide additional market context.

| Condition (default) | Classification |
|---|---|
| Z ≥ +2 | Upward shock |
| −2 < Z < +2 | Normal movement |
| Z ≤ −2 | Downward shock |

![Trading signal detection: price, anomaly markers, Z-score, momentum and volatility](trading_signal_detection_example.svg)

**Illustrative visualization — synthetic prices, not historical market observations.** The chart uses 120 simulated sessions, a 20-session window and thresholds of ±2. Green and red markers identify upward and downward shocks respectively. The lower panels show the return Z-score, momentum and annualized volatility. This illustration is separate from the live-data script output.

### Run on historical market data

```bash
python trading_signals.py --ticker "^GSPC" --period 1y --window 20 --threshold 2 --show
```

The detector downloads adjusted prices from Yahoo Finance and exports a PNG chart and a CSV of daily signals to `outputs/`. Change the ticker, period, window or threshold to customize the analysis. Omit `--show` for headless execution.

Shock labels describe unusual observations; they are not validated predictive signals or buy/sell recommendations.

## 3. Systematic Momentum Backtest

A five-year S&P 500 momentum strategy takes long exposure when 20-day momentum is positive and short exposure when it is negative. Positions are shifted by one session to avoid using the current signal for the current return. The implementation models transaction costs of five basis points per unit of turnover.

![Momentum strategy versus S&P 500 benchmark](momentum_backtest.png)

### Previously recorded results

| Metric | Result |
|---|---:|
| Annualized arithmetic return | 5.21% |
| Annualized volatility | 17.06% |
| Sharpe ratio (zero risk-free rate) | 0.31 |
| Maximum drawdown | −15.35% |
| Hit ratio | 51.59% |

These are the previously documented results, not a newly verified run. Historical performance is not a forecast. The backtest is an educational baseline and requires further validation, including warm-up handling and execution assumptions.

## 4. FX Hedging | Corporate Treasury

A hypothetical forward hedge for a USD 10 million receivable at 1.10 USD per EUR, assuming full hedging, no fees and no discounting.

![Illustrative USD receivable hedge](fx_hedging_scenario.svg)

The unhedged EUR value changes with the settlement exchange rate, while the fully hedged value remains fixed under the assumptions. The hedge reduces downside exposure but sacrifices favorable FX upside.

## 5. LVMH | Reported Financial History

![LVMH reported group and selective retailing revenue](lvmh_financial_history.svg)

The chart shows reported financial data rather than simulated prices: group revenue rose from EUR 37.6bn in 2016 to EUR 86.15bn in 2023 before declining to EUR 80.81bn in 2025. Selective Retailing revenue was EUR 17.89bn, 18.26bn and 18.35bn in 2023–2025 respectively.

Sources: [LVMH investor key figures](https://www.lvmh.com/en/investors/key-figures) and [historical group revenue](https://pea.fr/societes/lvmh/).

## Getting started

```bash
git clone https://github.com/maximilien-ngo/cross-asset-quant-monitor.git
cd cross-asset-quant-monitor
pip install -r requirements.txt
python main.py
python trading_signals.py --ticker MC.PA --period 2y --show
```

## Repository structure

| File | Role |
|---|---|
| `main.py` | Cross-asset monitoring and momentum backtest |
| `trading_signals.py` | Configurable anomaly detection and chart/CSV export |
| `trading_signal_detection_example.svg` | Synthetic signal visualization |
| `momentum_backtest.png` | Previously generated backtest chart |
| `fx_hedging_scenario.py` | FX hedge scenario |
| `fx_hedging_scenario.svg` | FX hedge visualization |
| `lvmh_financial_history.svg` | Reported LVMH revenue visualization |
| `requirements.txt` | Python dependencies |

## Research roadmap

- Cross-asset rolling correlations and regime analysis.
- Out-of-sample validation of trading signals.
- Unsupervised multivariate anomaly detection (Isolation Forest).
- Portfolio risk analysis and interactive visualization.

**Technology:** Python · NumPy · pandas · Matplotlib · yfinance

This project is intended for quantitative finance research and education.
