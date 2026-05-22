"""
test_metrics.py
analyzer/metrics.py のユニットテスト

対応要件: NFR-003（投球回=0でZeroDivisionError禁止）
"""

import pytest

from src.analyzer.metrics import calc_bb9, calc_era, calc_fip, calc_k9, calc_kbb, calc_whip


class TestCalcEra:
    def test_normal(self):
        """正常系: ERA = (60 × 9) / 180 = 3.00"""
        assert calc_era(earned_runs=60, innings_pitched=180.0) == 3.0

    def test_zero_innings(self):
        """NFR-003: 投球回=0はNoneを返す"""
        assert calc_era(earned_runs=5, innings_pitched=0) is None

    def test_negative_innings(self):
        """投球回<0はNoneを返す"""
        assert calc_era(earned_runs=5, innings_pitched=-1) is None

    def test_zero_earned_runs(self):
        """自責点0 → ERA=0.0"""
        assert calc_era(earned_runs=0, innings_pitched=100.0) == 0.0

    def test_rounding(self):
        """小数点2桁に丸める"""
        result = calc_era(earned_runs=50, innings_pitched=162.1)
        assert isinstance(result, float)
        assert len(str(result).split(".")[-1]) <= 2


class TestCalcWhip:
    def test_normal(self):
        """WHIP = (50 + 150) / 180 ≈ 1.111"""
        result = calc_whip(walks=50, hits=150, innings_pitched=180.0)
        assert result == pytest.approx(1.111, abs=0.001)

    def test_zero_innings(self):
        """NFR-003: 投球回=0はNoneを返す"""
        assert calc_whip(walks=10, hits=30, innings_pitched=0) is None

    def test_perfect_game(self):
        """パーフェクトゲーム: WHIP=0.0"""
        assert calc_whip(walks=0, hits=0, innings_pitched=9.0) == 0.0


class TestCalcFip:
    def test_normal(self):
        """FIP正常系"""
        result = calc_fip(hr=15, bb=40, hbp=5, k=200,
                          innings_pitched=180.0, fip_constant=3.10)
        expected = (13 * 15 + 3 * (40 + 5) - 2 * 200) / 180.0 + 3.10
        assert result == pytest.approx(expected, abs=0.01)

    def test_zero_innings(self):
        """NFR-003"""
        assert calc_fip(hr=5, bb=20, hbp=2, k=100,
                        innings_pitched=0) is None


class TestCalcK9:
    def test_normal(self):
        """K/9 = (200 × 9) / 180 = 10.0"""
        assert calc_k9(strikeouts=200, innings_pitched=180.0) == 10.0

    def test_zero_innings(self):
        assert calc_k9(strikeouts=50, innings_pitched=0) is None


class TestCalcBb9:
    def test_normal(self):
        """BB/9 = (50 × 9) / 180 = 2.50"""
        assert calc_bb9(walks=50, innings_pitched=180.0) == 2.5

    def test_zero_innings(self):
        """NFR-003: 投球回=0はNoneを返す"""
        assert calc_bb9(walks=10, innings_pitched=0) is None

    def test_zero_walks(self):
        """四球0 → BB/9=0.0"""
        assert calc_bb9(walks=0, innings_pitched=100.0) == 0.0


class TestCalcKbb:
    def test_normal(self):
        """K/BB = 200 / 50 = 4.0"""
        assert calc_kbb(strikeouts=200, walks=50) == 4.0

    def test_zero_walks(self):
        """四球=0はNone（ゼロ除算禁止）"""
        assert calc_kbb(strikeouts=100, walks=0) is None
