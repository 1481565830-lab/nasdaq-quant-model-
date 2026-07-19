from pathlib import Path
import os
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "nasdaq_quant_matplotlib"))
import matplotlib.pyplot as plt
import pandas as pd


def plot_score(df: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 5))
    df["total_score"].plot(ax=ax, title="NASDAQ Market Score")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Score")
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def plot_equity_curves(curves: dict[str, pd.Series], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 5))
    for name, series in curves.items():
        series.plot(ax=ax, label=name)
    ax.set_title("Strategy Equity Curves")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
