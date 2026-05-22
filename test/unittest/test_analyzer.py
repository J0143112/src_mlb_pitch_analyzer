"""
test_analyzer.py
analyzer/pitch_mix.py と analyzer/sequence.py のユニットテスト

対応要件: REQ-002-01〜04, REQ-003-01〜02
"""

import pandas as pd
import pytest

from src.analyzer.pitch_mix import PitchMixAnalyzer
from src.analyzer.sequence import SequenceAnalyzer

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_df() -> pd.DataFrame:
    """
    テスト用最小限Statcastデータ（20投球）
    - pitch_type: FF×10, SL×5, CH×3, CU×2
    - stand: L×9, R×11
    - strikeout: 6件（FF×3, SL×1, CH×2）
    """
    return pd.DataFrame({
        "pitch_type": [
            "FF", "FF", "SL", "FF", "CH",
            "SL", "FF", "CU", "FF", "SL",
            "FF", "CH", "SL", "FF", "CU",
            "FF", "SL", "FF", "CH", "FF",
        ],
        "balls": [0, 1, 0, 2, 0, 1, 3, 0, 1, 2, 0, 1, 3, 0, 1, 2, 0, 1, 2, 3],
        "strikes": [0, 0, 1, 1, 2, 1, 2, 0, 1, 0, 2, 2, 1, 0, 0, 2, 1, 2, 1, 2],
        "stand": [
            "R", "R", "R", "L", "L",
            "R", "R", "L", "L", "R",
            "L", "R", "L", "R", "L",
            "R", "L", "R", "L", "L",
        ],
        "events": [
            None, None, "strikeout", None, "strikeout",
            None, "strikeout", None, None, None,
            None, "strikeout", None, None, None,
            "strikeout", None, None, None, "strikeout",
        ],
    })


@pytest.fixture
def empty_df() -> pd.DataFrame:
    return pd.DataFrame()


# ===========================================================================
# PitchMixAnalyzer
# ===========================================================================

class TestPitchMixOverall:
    def test_returns_dict(self, sample_df):
        result = PitchMixAnalyzer(sample_df).overall_mix()
        assert isinstance(result, dict)

    def test_ratios_sum_to_one(self, sample_df):
        """全球種の使用率合計が1.0になる"""
        result = PitchMixAnalyzer(sample_df).overall_mix()
        assert sum(result.values()) == pytest.approx(1.0, abs=0.001)

    def test_dominant_pitch_is_first(self, sample_df):
        """最多使用球種が先頭（FF: 10/20 = 0.50）"""
        result = PitchMixAnalyzer(sample_df).overall_mix()
        top_pitch = list(result.keys())[0]
        assert top_pitch == "FF"
        assert result["FF"] == pytest.approx(0.5, abs=0.001)

    def test_all_pitch_types_present(self, sample_df):
        """FF/SL/CH/CU 全球種が含まれる"""
        result = PitchMixAnalyzer(sample_df).overall_mix()
        assert set(result.keys()) == {"FF", "SL", "CH", "CU"}

    def test_empty_dataframe_returns_empty_dict(self, empty_df):
        """空DataFrameは空dict"""
        assert PitchMixAnalyzer(empty_df).overall_mix() == {}

    def test_missing_pitch_type_column_returns_empty_dict(self):
        """pitch_type列なしは空dict"""
        df = pd.DataFrame({"balls": [0, 1], "strikes": [0, 1]})
        assert PitchMixAnalyzer(df).overall_mix() == {}

    def test_all_nan_pitch_types_returns_empty_dict(self):
        """全行がNaNは空dict"""
        df = pd.DataFrame({"pitch_type": [None, None, None]})
        assert PitchMixAnalyzer(df).overall_mix() == {}

    def test_single_pitch_type(self):
        """1球種のみ → {球種: 1.0}"""
        df = pd.DataFrame({"pitch_type": ["FF", "FF", "FF"]})
        result = PitchMixAnalyzer(df).overall_mix()
        assert result == {"FF": 1.0}

    def test_values_rounded_to_4_decimal_places(self, sample_df):
        """使用率は小数点4桁以内"""
        result = PitchMixAnalyzer(sample_df).overall_mix()
        for val in result.values():
            assert len(str(val).split(".")[-1]) <= 4


class TestPitchMixByCount:
    def test_00_count_has_data(self, sample_df):
        """0-0カウントは非空dict"""
        result = PitchMixAnalyzer(sample_df).by_count(balls=0, strikes=0)
        assert len(result) > 0

    def test_32_count_all_ff(self, sample_df):
        """フルカウント(3-2)はFF×3件のみ → {FF: 1.0}"""
        result = PitchMixAnalyzer(sample_df).by_count(balls=3, strikes=2)
        assert result == {"FF": 1.0}

    def test_no_data_returns_empty_dict(self, sample_df):
        """データなしカウントは空dict"""
        result = PitchMixAnalyzer(sample_df).by_count(balls=3, strikes=0)
        assert result == {}

    def test_ratios_sum_to_one_for_valid_count(self, sample_df):
        """有効カウントの使用率合計が1.0"""
        result = PitchMixAnalyzer(sample_df).by_count(balls=0, strikes=1)
        if result:
            assert sum(result.values()) == pytest.approx(1.0, abs=0.001)


class TestPitchMixBySide:
    def test_right_batter_ratios_sum_to_one(self, sample_df):
        """右打者使用率合計が1.0"""
        result = PitchMixAnalyzer(sample_df).by_batter_side("R")
        assert sum(result.values()) == pytest.approx(1.0, abs=0.001)

    def test_left_batter_ratios_sum_to_one(self, sample_df):
        """左打者使用率合計が1.0"""
        result = PitchMixAnalyzer(sample_df).by_batter_side("L")
        assert sum(result.values()) == pytest.approx(1.0, abs=0.001)

    def test_invalid_side_raises_value_error(self, sample_df):
        """'L'/'R'以外はValueError"""
        with pytest.raises(ValueError, match="side must be 'L' or 'R'"):
            PitchMixAnalyzer(sample_df).by_batter_side("S")

    def test_invalid_side_empty_string(self, sample_df):
        with pytest.raises(ValueError):
            PitchMixAnalyzer(sample_df).by_batter_side("")


class TestStrikeoutPitch:
    def test_returns_non_empty_dict(self, sample_df):
        """三振の決め球が返る"""
        result = PitchMixAnalyzer(sample_df).strikeout_pitch()
        assert len(result) > 0

    def test_ratios_sum_to_one(self, sample_df):
        """三振決め球の使用率合計が1.0"""
        result = PitchMixAnalyzer(sample_df).strikeout_pitch()
        assert sum(result.values()) == pytest.approx(1.0, abs=0.001)

    def test_no_strikeouts_returns_empty_dict(self):
        """三振なしは空dict"""
        df = pd.DataFrame({
            "pitch_type": ["FF", "SL", "CH"],
            "events": [None, "field_out", "single"],
        })
        assert PitchMixAnalyzer(df).strikeout_pitch() == {}

    def test_ff_appears_in_strikeout_pitches(self, sample_df):
        """FFが三振決め球に含まれる（フィクスチャでFF×3三振）"""
        result = PitchMixAnalyzer(sample_df).strikeout_pitch()
        assert "FF" in result


# ===========================================================================
# SequenceAnalyzer
# ===========================================================================

class TestTransitionMatrix:
    def test_returns_dataframe(self, sample_df):
        matrix = SequenceAnalyzer(sample_df).transition_matrix()
        assert isinstance(matrix, pd.DataFrame)

    def test_row_sums_equal_one(self, sample_df):
        """各行の遷移確率合計が1.0"""
        matrix = SequenceAnalyzer(sample_df).transition_matrix()
        assert not matrix.empty
        for row_sum in matrix.sum(axis=1):
            assert row_sum == pytest.approx(1.0, abs=0.001)

    def test_values_between_0_and_1(self, sample_df):
        """全セルが0.0〜1.0の範囲"""
        matrix = SequenceAnalyzer(sample_df).transition_matrix()
        assert (matrix.values >= 0).all()
        assert (matrix.values <= 1).all()

    def test_index_and_columns_are_pitch_types(self, sample_df):
        """行・列ラベルは球種コード"""
        matrix = SequenceAnalyzer(sample_df).transition_matrix()
        pitch_types = {"FF", "SL", "CH", "CU"}
        assert set(matrix.index).issubset(pitch_types)
        assert set(matrix.columns).issubset(pitch_types)

    def test_empty_dataframe_returns_empty(self, empty_df):
        """空DataFrameは空の行列"""
        assert SequenceAnalyzer(empty_df).transition_matrix().empty

    def test_missing_column_returns_empty(self):
        """pitch_type列なしは空の行列"""
        df = pd.DataFrame({"balls": [0, 1, 2]})
        assert SequenceAnalyzer(df).transition_matrix().empty

    def test_single_pitch_returns_empty(self):
        """1投球のみは遷移ペアなし → 空の行列"""
        df = pd.DataFrame({"pitch_type": ["FF"]})
        assert SequenceAnalyzer(df).transition_matrix().empty


class TestNextPitchTop3:
    def test_ff_returns_list(self, sample_df):
        """FFの次球TOP3がリストで返る"""
        result = SequenceAnalyzer(sample_df).next_pitch_top3("FF")
        assert isinstance(result, list)

    def test_at_most_3_items(self, sample_df):
        """最大3件"""
        result = SequenceAnalyzer(sample_df).next_pitch_top3("FF")
        assert len(result) <= 3

    def test_tuple_format(self, sample_df):
        """各要素が (球種: str, 確率: float) のタプル"""
        result = SequenceAnalyzer(sample_df).next_pitch_top3("FF")
        assert len(result) > 0
        pitch, prob = result[0]
        assert isinstance(pitch, str)
        assert isinstance(prob, float)
        assert 0.0 <= prob <= 1.0

    def test_sorted_descending(self, sample_df):
        """確率降順でソートされている"""
        result = SequenceAnalyzer(sample_df).next_pitch_top3("FF")
        probs = [p for _, p in result]
        assert probs == sorted(probs, reverse=True)

    def test_probabilities_are_valid(self, sample_df):
        """全確率が0以上1以下"""
        for pitch in ["FF", "SL"]:
            result = SequenceAnalyzer(sample_df).next_pitch_top3(pitch)
            for _, prob in result:
                assert 0.0 <= prob <= 1.0

    def test_unknown_pitch_returns_empty_list(self, sample_df):
        """存在しない球種は空リスト"""
        result = SequenceAnalyzer(sample_df).next_pitch_top3("XX")
        assert result == []

    def test_cu_next_pitch(self, sample_df):
        """CUの次球が返る（CUはフィクスチャに含まれる）"""
        result = SequenceAnalyzer(sample_df).next_pitch_top3("CU")
        assert isinstance(result, list)
