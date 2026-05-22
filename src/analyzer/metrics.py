"""
analyzer/metrics.py
投手成績指標の計算モジュール

対応要件: NFR-003（投球回=0でZeroDivisionErrorを出さない）
"""

from __future__ import annotations


def calc_era(earned_runs: int, innings_pitched: float) -> float | None:
    """
    ERA（防御率）を計算する。

    Args:
        earned_runs: 自責点
        innings_pitched: 投球回

    Returns:
        ERA値。innings_pitched=0の場合はNone。
    """
    if innings_pitched <= 0:
        return None
    return round((earned_runs * 9) / innings_pitched, 2)


def calc_whip(walks: int, hits: int, innings_pitched: float) -> float | None:
    """
    WHIP（1イニングあたり出塁許容数）を計算する。

    Args:
        walks: 四球数
        hits: 被安打数
        innings_pitched: 投球回

    Returns:
        WHIP値。innings_pitched=0の場合はNone。
    """
    if innings_pitched <= 0:
        return None
    return round((walks + hits) / innings_pitched, 3)


def calc_fip(
    hr: int,
    bb: int,
    hbp: int,
    k: int,
    innings_pitched: float,
    fip_constant: float = 3.10,
) -> float | None:
    """
    FIP（守備無関係防御率）を計算する。

    Formula: (13*HR + 3*(BB+HBP) - 2*K) / IP + FIP_constant

    Args:
        hr: 被本塁打
        bb: 四球
        hbp: 死球
        k: 奪三振
        innings_pitched: 投球回
        fip_constant: FIP定数（デフォルト3.10）

    Returns:
        FIP値。innings_pitched=0の場合はNone。
    """
    if innings_pitched <= 0:
        return None
    fip = (13 * hr + 3 * (bb + hbp) - 2 * k) / innings_pitched + fip_constant
    return round(fip, 2)


def calc_k9(strikeouts: int, innings_pitched: float) -> float | None:
    """K/9（9回あたり奪三振）を計算する。"""
    if innings_pitched <= 0:
        return None
    return round((strikeouts * 9) / innings_pitched, 2)


def calc_bb9(walks: int, innings_pitched: float) -> float | None:
    """BB/9（9回あたり四球）を計算する。"""
    if innings_pitched <= 0:
        return None
    return round((walks * 9) / innings_pitched, 2)


def calc_kbb(strikeouts: int, walks: int) -> float | None:
    """K/BB（奪三振/四球比）を計算する。四球=0の場合はNone。"""
    if walks <= 0:
        return None
    return round(strikeouts / walks, 2)
