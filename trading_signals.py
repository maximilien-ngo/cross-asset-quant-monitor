"""Historical return anomaly and momentum monitor (research only)."""
import argparse
from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

def detect(prices, window=20, threshold=2.0):
    prices = prices.dropna().sort_index()
    if len(prices) < window + 2 or (prices <= 0).any():
        raise ValueError("Insufficient observations or non-positive prices")
    r = np.log(prices).diff()
    history = r.shift(1).rolling(window)
    z = (r - history.mean()) / history.std().replace(0, np.nan)
    momentum = prices.pct_change(window)
    df = pd.DataFrame({"price": prices, "return": r, "z": z,
                       "momentum": momentum,
                       "volatility": r.rolling(window).std() * np.sqrt(252)})
    df["event"] = np.select([z >= threshold, z <= -threshold],
                            ["UP_SHOCK", "DOWN_SHOCK"], default="NORMAL")
    df.loc[z.isna(), "event"] = "UNAVAILABLE"
    df["trend"] = np.select([momentum > 0, momentum < 0],
                            ["POSITIVE", "NEGATIVE"], default="FLAT")
    df.loc[momentum.isna(), "trend"] = "UNAVAILABLE"
    return df

def plot(df, ticker, threshold, output, show=False):
    fig, ax = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
    ax[0].plot(df.index, df.price, label="Adjusted close")
    for event, color, marker in [("UP_SHOCK", "green", "^"), ("DOWN_SHOCK", "red", "v")]:
        hits = df[df.event == event]
        ax[0].scatter(hits.index, hits.price, color=color, marker=marker, label=event)
    ax[0].legend()
    ax[0].set_title(f"{ticker} | Trading signal detection")
    ax[1].plot(df.index, df.z, label="Return Z-score")
    for level in [-threshold, threshold]:
        ax[1].axhline(level, linestyle="--", color="gray")
    ax[1].legend()
    ax[2].plot(df.index, df.momentum * 100, label="Momentum (%)")
    ax[2].plot(df.index, df.volatility * 100, label="Annualized volatility (%)")
    ax[2].axhline(0, color="gray", linewidth=0.8)
    ax[2].legend()
    for axis in ax:
        axis.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    if show:
        plt.show()
    plt.close(fig)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ticker", default="^GSPC")
    p.add_argument("--period", default="1y")
    p.add_argument("--window", type=int, default=20)
    p.add_argument("--threshold", type=float, default=2.0)
    p.add_argument("--show", action="store_true")
    args = p.parse_args()
    if args.window < 2 or not np.isfinite(args.threshold) or args.threshold <= 0:
        p.error("window must be >= 2 and threshold must be positive and finite")
    data = yf.download(args.ticker, period=args.period, auto_adjust=True, progress=False)
    if data.empty:
        p.error("No market data returned")
    prices = data["Close"].squeeze()
    df = detect(prices, args.window, args.threshold)
    folder = Path("outputs")
    folder.mkdir(exist_ok=True)
    stem = re.sub(r"[^A-Za-z0-9_-]", "_", args.ticker)
    df.to_csv(folder / f"{stem}_signals.csv")
    plot(df, args.ticker, args.threshold, folder / f"{stem}_signals.png", args.show)
    print(df.tail(10).to_string())
    print("\nEvent counts:\n", df.event.value_counts().to_string())
    print(f"Chart and CSV saved in {folder.resolve()}")

if __name__ == "__main__":
    main()
