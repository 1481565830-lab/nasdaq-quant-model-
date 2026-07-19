import numpy as np
import pandas as pd


def score_to_position(scores: pd.Series, mode: str = "linear") -> pd.Series:
    scores = scores.astype(float).clip(0, 100)
    if mode == "linear":
        return scores / 100
    if mode == "bucket":
        return pd.Series(
            np.select(
                [scores < 40, scores < 60, scores < 80, scores <= 100],
                [0.10, 0.35, 0.65, 0.90],
                default=0.0,
            ),
            index=scores.index,
            dtype="float64",
        )
    raise ValueError(f"unsupported position mode: {mode}")
