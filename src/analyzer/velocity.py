"""
analyzer/velocity.py
球速分析モジュール

対応要件: REQ-006-01〜03
"""

from __future__ import annotations

import pandas as pd


class VelocityAnalyzer:
    """投手の球速傾向を球種別に分析するクラス。"""

    def __init__(self, data: pd.DataFrame) -> None:
        self._data = data.copy()

    def by_pitch_type(self) -> dict[str, dict[str, float]]:
        """
        球種別の球速統計（平均・最速・最遅）を返す。

        Returns:
            {pitch_type: {"mean": float, "max": float, "min": float}}
            データなし・release_speed列なしの場合は空dict（REQ-006-03）
        """
        if self._data.empty:
            return {}
        if "pitch_type" not in self._data.columns or "release_speed" not in self._data.columns:
            return {}

        valid = self._data[["pitch_type", "release_speed"]].dropna()
        if valid.empty:
            return {}

        result: dict[str, dict[str, float]] = {}
        for pitch_type, group in valid.groupby("pitch_type"):
            speeds = group["release_speed"]
            result[str(pitch_type)] = {
                "mean": round(float(speeds.mean()), 1),
                "max":  round(float(speeds.max()),  1),
                "min":  round(float(speeds.min()),  1),
            }
        return result

    def fastest_pitch(self) -> tuple[str, float] | None:
        """
        全投球中の最速球の (pitch_type, speed) を返す。

        Returns:
            (球種コード, 球速[mph]) のタプル。データなしはNone（REQ-006-03）
        """
        if self._data.empty:
            return None
        if "release_speed" not in self._data.columns or "pitch_type" not in self._data.columns:
            return None

        valid = self._data[["pitch_type", "release_speed"]].dropna()
        if valid.empty:
            return None

        idx = valid["release_speed"].idxmax()
        row = valid.loc[idx]
        return (str(row["pitch_type"]), round(float(row["release_speed"]), 1))
