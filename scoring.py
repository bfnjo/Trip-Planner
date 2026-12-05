import pandas as pd


def scale(s, higher_is_better=True):
    """Min-max scale a Series to 0–100. Flip it when lower values are better."""
    scaled = (s - s.min()) / (s.max() - s.min()) * 100
    return scaled if higher_is_better else 100 - scaled


def temp_score(temp_avg, ideal):
    """100 at the ideal temperature, minus 8 points per degree away."""
    return (100 - 8 * (temp_avg - ideal).abs()).clip(0, 100)


def total_score(data, weights):
    """Weighted average of the factor scores, skipping missing factors."""
    w = pd.Series(weights, dtype=float)
    scores = data[w.index]
    weighted_sum = (scores * w).sum(axis=1)
    weight_used = scores.notna().mul(w).sum(axis=1)
    return (weighted_sum / weight_used).round(1)