"""
analyzer/sequence.py
配球シーケンス分析モジュール

対応要件: REQ-003-01, REQ-003-02
"""

from __future__ import annotations

import pandas as pd


class SequenceAnalyzer:
    """配球の連続パターン（前球→今球）を分析するクラス。"""

    def __init__(self, data: pd.DataFrame) -> None:
        self._data = data.copy()

    def transition_matrix(self) -> pd.DataFrame:
        """
        前球→今球の遷移確率行列を返す。

        Returns:
            行=前球, 列=今球, 値=遷移確率(0.0〜1.0) のDataFrame
            データが不足の場合は空のDataFrame
        """
        if self._data.empty or "pitch_type" not in self._data.columns:
            return pd.DataFrame()

        pitches = self._data["pitch_type"].dropna()
        prev_pitches = pitches.shift(1)

        pairs = pd.DataFrame({"prev": prev_pitches, "curr": pitches}).dropna()

        if pairs.empty:
            return pd.DataFrame()

        matrix = pd.crosstab(pairs["prev"], pairs["curr"], normalize="index")
        return matrix.round(4)

    def next_pitch_top3(self, prev_pitch: str) -> list[tuple[str, float]]:
        """
        ある球種の後に投げる球種のTOP3を返す。

        Args:
            prev_pitch: 前球の球種コード（例: 'FF'）

        Returns:
            [(球種コード, 確率), ...] 確率降順・最大3件
            該当データなしの場合は空リスト
        """
        matrix = self.transition_matrix()
        if matrix.empty or prev_pitch not in matrix.index:
            return []

        row = matrix.loc[prev_pitch].sort_values(ascending=False)
        return [(pitch, float(prob)) for pitch, prob in row.head(3).items()]
