"""
analyzer/pitch_mix.py
球種分析モジュール

対応要件: REQ-002-01〜04
"""

from __future__ import annotations

import pandas as pd


class PitchMixAnalyzer:
    """投手の球種使用傾向を分析するクラス。"""

    def __init__(self, data: pd.DataFrame) -> None:
        """
        Args:
            data: Statcastデータ（pitch_type列必須）
        """
        self._data = data.copy()

    def overall_mix(self) -> dict[str, float]:
        """
        球種別使用率を返す。

        Returns:
            {pitch_type: 使用率(0.0〜1.0)} 使用率降順でソート済み
        """
        if self._data.empty or "pitch_type" not in self._data.columns:
            return {}
        counts = self._data["pitch_type"].dropna().value_counts()
        total = counts.sum()
        if total == 0:
            return {}
        return {pt: round(cnt / total, 4) for pt, cnt in counts.items()}

    def by_count(self, balls: int, strikes: int) -> dict[str, float]:
        """
        指定カウント（ボール-ストライク）での球種使用率を返す。

        Args:
            balls: ボール数 (0-3)
            strikes: ストライク数 (0-2)
        """
        filtered = self._data[
            (self._data["balls"] == balls) & (self._data["strikes"] == strikes)
        ]
        analyzer = PitchMixAnalyzer(filtered)
        return analyzer.overall_mix()

    def by_batter_side(self, side: str) -> dict[str, float]:
        """
        左右打者別の球種使用率を返す。

        Args:
            side: 'L'（左打者）or 'R'（右打者）
        """
        if side not in ("L", "R"):
            raise ValueError(f"side must be 'L' or 'R', got '{side}'")
        filtered = self._data[self._data["stand"] == side]
        return PitchMixAnalyzer(filtered).overall_mix()

    def strikeout_pitch(self) -> dict[str, float]:
        """
        奪三振時の決め球（最終球）の球種割合を返す。

        奪三振イベント（events == 'strikeout'）の球種を集計。
        """
        so_pitches = self._data[self._data["events"] == "strikeout"]
        return PitchMixAnalyzer(so_pitches).overall_mix()
