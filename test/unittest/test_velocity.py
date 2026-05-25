"""
test_velocity.py
analyzer/velocity.py のユニットテスト

トレーサビリティ:
  TestVelocityByPitchType → REQ-006-01（球種別平均・最速・最遅）
  TestFastestPitch        → REQ-006-02（全体の最速球）
  TestVelocityEdgeCases   → REQ-006-03（データなし時の安全な返却）
"""

import pandas as pd
import pytest

from src.analyzer.velocity import VelocityAnalyzer

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_df() -> pd.DataFrame:
    """
    テスト用データ（10投球）
    FF: 94.0, 95.0, 93.0  → mean=94.0, max=95.0, min=93.0
    SL: 84.0, 85.0        → mean=84.5, max=85.0, min=84.0
    CH: 86.0              → mean=86.0, max=86.0, min=86.0
    最速: FF 95.0
    """
    return pd.DataFrame({
        "pitch_type":    ["FF", "FF", "FF", "SL", "SL", "CH"],
        "release_speed": [94.0, 95.0, 93.0, 84.0, 85.0, 86.0],
        "balls":         [0, 1, 2, 0, 1, 2],
        "strikes":       [0, 1, 2, 0, 1, 0],
    })


@pytest.fixture
def empty_df() -> pd.DataFrame:
    return pd.DataFrame()


# ===========================================================================
# REQ-006-01: 球種別球速統計
# ===========================================================================

class TestVelocityByPitchType:
    def test_returns_dict(self, sample_df):
        """結果はdict型"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        assert isinstance(result, dict)

    def test_all_pitch_types_present(self, sample_df):
        """全球種がキーとして含まれる"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        assert set(result.keys()) == {"FF", "SL", "CH"}

    def test_ff_mean_speed(self, sample_df):
        """FF平均球速: (94+95+93)/3 = 94.0"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        assert result["FF"]["mean"] == pytest.approx(94.0, abs=0.1)

    def test_ff_max_speed(self, sample_df):
        """FF最速: 95.0"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        assert result["FF"]["max"] == pytest.approx(95.0, abs=0.1)

    def test_ff_min_speed(self, sample_df):
        """FF最遅: 93.0"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        assert result["FF"]["min"] == pytest.approx(93.0, abs=0.1)

    def test_sl_stats(self, sample_df):
        """SL統計: mean=84.5, max=85.0, min=84.0"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        assert result["SL"]["mean"] == pytest.approx(84.5, abs=0.1)
        assert result["SL"]["max"]  == pytest.approx(85.0, abs=0.1)
        assert result["SL"]["min"]  == pytest.approx(84.0, abs=0.1)

    def test_each_entry_has_three_keys(self, sample_df):
        """各球種に mean / max / min の3キーが存在する"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        for stats in result.values():
            assert set(stats.keys()) == {"mean", "max", "min"}

    def test_max_ge_mean_ge_min(self, sample_df):
        """max ≥ mean ≥ min の不等式が全球種で成立する"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        for pitch_type, stats in result.items():
            assert stats["max"] >= stats["mean"] >= stats["min"], pitch_type

    def test_values_are_rounded_to_1_decimal(self, sample_df):
        """球速は小数点1桁以内"""
        result = VelocityAnalyzer(sample_df).by_pitch_type()
        for stats in result.values():
            for val in stats.values():
                assert len(str(val).split(".")[-1]) <= 1


# ===========================================================================
# REQ-006-02: 最速球
# ===========================================================================

class TestFastestPitch:
    def test_returns_tuple(self, sample_df):
        """結果は (str, float) のタプル"""
        result = VelocityAnalyzer(sample_df).fastest_pitch()
        assert result is not None
        pitch, speed = result
        assert isinstance(pitch, str)
        assert isinstance(speed, float)

    def test_fastest_pitch_is_ff(self, sample_df):
        """最速球はFF（95.0 mph）"""
        pitch, speed = VelocityAnalyzer(sample_df).fastest_pitch()
        assert pitch == "FF"

    def test_fastest_speed_is_95(self, sample_df):
        """最速球の速度は95.0"""
        _, speed = VelocityAnalyzer(sample_df).fastest_pitch()
        assert speed == pytest.approx(95.0, abs=0.1)

    def test_fastest_among_all_pitches(self):
        """最速球が実際にデータ中の最大値と一致する"""
        df = pd.DataFrame({
            "pitch_type":    ["SL", "FF", "CH", "SL"],
            "release_speed": [85.0, 97.5, 88.0, 86.0],
        })
        pitch, speed = VelocityAnalyzer(df).fastest_pitch()
        assert pitch == "FF"
        assert speed == pytest.approx(97.5, abs=0.1)


# ===========================================================================
# REQ-006-03: データなし時の安全な返却（NFR-003準拠）
# ===========================================================================

class TestVelocityEdgeCases:
    def test_empty_dataframe_by_pitch_type(self, empty_df):
        """空DataFrameは空dict"""
        assert VelocityAnalyzer(empty_df).by_pitch_type() == {}

    def test_empty_dataframe_fastest_pitch(self, empty_df):
        """空DataFrameはNone"""
        assert VelocityAnalyzer(empty_df).fastest_pitch() is None

    def test_no_release_speed_column_by_pitch_type(self):
        """release_speed列なしは空dict"""
        df = pd.DataFrame({"pitch_type": ["FF", "SL"], "balls": [0, 1]})
        assert VelocityAnalyzer(df).by_pitch_type() == {}

    def test_no_release_speed_column_fastest_pitch(self):
        """release_speed列なしはNone"""
        df = pd.DataFrame({"pitch_type": ["FF", "SL"], "balls": [0, 1]})
        assert VelocityAnalyzer(df).fastest_pitch() is None

    def test_all_nan_speeds_by_pitch_type(self):
        """全行がNaNは空dict"""
        df = pd.DataFrame({
            "pitch_type":    ["FF", "SL"],
            "release_speed": [None, None],
        })
        assert VelocityAnalyzer(df).by_pitch_type() == {}

    def test_all_nan_speeds_fastest_pitch(self):
        """全行がNaNはNone"""
        df = pd.DataFrame({
            "pitch_type":    ["FF", "SL"],
            "release_speed": [None, None],
        })
        assert VelocityAnalyzer(df).fastest_pitch() is None

    def test_partial_nan_is_handled(self):
        """一部NaNは有効データのみで集計"""
        df = pd.DataFrame({
            "pitch_type":    ["FF", "FF", "SL"],
            "release_speed": [94.0, None, 84.0],
        })
        result = VelocityAnalyzer(df).by_pitch_type()
        assert "FF" in result
        assert result["FF"]["mean"] == pytest.approx(94.0, abs=0.1)

    def test_no_pitch_type_column(self):
        """pitch_type列なしは空dict / None"""
        df = pd.DataFrame({"release_speed": [94.0, 84.0]})
        assert VelocityAnalyzer(df).by_pitch_type() == {}
        assert VelocityAnalyzer(df).fastest_pitch() is None
