"""Cross-asset correlations, PCA and causal multivariate anomaly monitoring."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def analyze(returns, window=60):
    if len(returns) <= window or window <= returns.shape[1]:
        raise ValueError("Need more observations than the window, and window > asset count")
    if not np.isfinite(returns.to_numpy()).all():
        raise ValueError("Returns must be finite")
    scores = pd.Series(np.nan, index=returns.index, name="Mahalanobis_distance")
    for i in range(window, len(returns)):
        past = returns.iloc[i-window:i]
        delta = returns.iloc[i].to_numpy() - past.mean().to_numpy()
        cov = past.cov().to_numpy()
        # Small diagonal shrinkage stabilizes the inverse.
        cov = .9 * cov + .1 * np.diag(np.diag(cov))
        if np.linalg.matrix_rank(cov) < len(delta):
            continue
        scores.iloc[i] = np.sqrt(max(0, delta @ np.linalg.solve(cov, delta)))
    # Empirical alert threshold uses only earlier scores.
    threshold = scores.shift(1).rolling(window, min_periods=window).quantile(.95)
    alerts = scores.gt(threshold) & threshold.notna()
    rolling = returns.iloc[:, 0].rolling(window).corr(returns.iloc[:, 1])
    corr = returns.corr()
    eigenvalues = np.linalg.eigvalsh(corr.to_numpy())[::-1]
    explained = eigenvalues / eigenvalues.sum()
    return corr, rolling, scores, threshold, alerts, explained

def synthetic():
    rng = np.random.default_rng(42)
    n = 360
    market = rng.normal(0, .009, n)
    noise = rng.normal(0, .005, (n, 5))
    values = market[:, None] * np.array([1, .8, -.65, .15, -.2]) + noise
    values[180:] += market[180:, None] * np.array([0, -.6, .3, .6, .2])
    values[255] += np.array([-.04, -.035, .05, .025, -.02])
    return pd.DataFrame(values, index=pd.date_range("2024-01-01", periods=n, freq="B"),
                        columns=["Equity US", "Equity EU", "Volatility", "FX", "Gold"])

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tickers", nargs="+", default=["^GSPC", "^STOXX50E", "^VIX", "EURUSD=X", "GC=F"])
    p.add_argument("--period", default="3y")
    p.add_argument("--window", type=int, default=60)
    p.add_argument("--demo", action="store_true")
    p.add_argument("--show", action="store_true")
    args = p.parse_args()
    if len(set(args.tickers)) < 2 or args.window < 5:
        p.error("Provide at least two distinct tickers and window >= 5")
    if args.demo:
        returns = synthetic()
    else:
        import yfinance as yf
        data = yf.download(args.tickers, period=args.period, auto_adjust=True, progress=False)
        if data.empty:
            p.error("No data returned")
        prices = data["Close"].reindex(columns=args.tickers).dropna()
        if prices.empty or (prices <= 0).any().any():
            p.error("Missing common observations or non-positive prices")
        returns = np.log(prices).diff().dropna()
    corr, rolling, scores, threshold, alerts, explained = analyze(returns, args.window)
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    im = ax[0,0].imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
    ax[0,0].set_xticks(range(len(corr)), corr.columns, rotation=35, ha="right")
    ax[0,0].set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax[0,0].text(j,i,f"{corr.iloc[i,j]:.2f}",ha="center",va="center")
    fig.colorbar(im, ax=ax[0,0])
    ax[0,0].set_title("Full-sample return correlation")
    rolling.plot(ax=ax[0,1], title=f"Rolling correlation: {returns.columns[0]} / {returns.columns[1]}")
    ax[0,1].set_ylim(-1,1)
    scores.plot(ax=ax[1,0], label="Distance")
    threshold.plot(ax=ax[1,0], label="Past 95th percentile", linestyle="--")
    ax[1,0].scatter(scores[alerts].index, scores[alerts], c="red", s=15, label="Alert")
    ax[1,0].legend()
    ax[1,0].set_title("Multivariate anomalies")
    ax[1,1].bar(range(1,len(explained)+1), explained*100)
    ax[1,1].set(title="Full-sample PCA explained variance", xlabel="Component", ylabel="%")
    fig.suptitle("Synthetic demonstration" if args.demo else "Historical market analysis")
    fig.tight_layout()
    out = Path("outputs")
    out.mkdir(exist_ok=True)
    tag = "demo" if args.demo else "historical"
    fig.savefig(out / f"cross_asset_risk_{tag}.svg")
    pd.DataFrame({"distance":scores,"threshold":threshold,"alert":alerts,"rolling_correlation":rolling}).to_csv(out / f"cross_asset_risk_{tag}.csv")
    print(corr.round(3))
    print("Alerts:", int(alerts.sum()))
    if args.show:
        plt.show()
    plt.close(fig)

if __name__ == "__main__":
    main()
