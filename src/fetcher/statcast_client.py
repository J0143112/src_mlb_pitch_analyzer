"""
fetcher/statcast_client.py
Statcast データ取得クライアント

対応要件: REQ-001-01〜03
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


class PitcherNotFoundError(Exception):
    """指定した投手が見つからない場合に送出する例外。"""


# MLB投手名→IDのマッピング（主要日本人投手）
PITCHER_ID_MAP: dict[str, int] = {
    "Yoshinobu Yamamoto": 673548,
    "Shota Imanaga":      681867,
    "Kodai Senga":        669923,
    "Shohei Ohtani":      660271,
}


class StatcastClient:
    """Statcast APIからデータを取得し、CSVキャッシュで管理するクライアント。"""

    def __init__(self, cache_dir: str = ".cache/statcast") -> None:
        self._cache_dir = Path(cache_dir)

    def get_pitcher_data(
        self,
        pitcher_name: str,
        season: int,
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """
        投手名・シーズンを指定してStatcastデータを返す。

        Args:
            pitcher_name: 投手名（例: 'Yoshinobu Yamamoto'）
            season: シーズン年（例: 2024）
            use_cache: Trueの場合キャッシュを優先使用

        Returns:
            Statcastデータ DataFrame

        Raises:
            PitcherNotFoundError: 対象投手のIDが不明な場合
        """
        pitcher_id = self._resolve_id(pitcher_name)
        cache_path = self._cache_path(pitcher_name, season)

        if use_cache and cache_path.exists():
            return pd.read_csv(cache_path)

        data = self._fetch_from_api(pitcher_id, season)

        if data.empty:
            raise PitcherNotFoundError(
                f"No data found for '{pitcher_name}' in {season} season."
            )

        self._save_cache(data, cache_path)
        return data

    # ------------------------------------------------------------------
    # private methods
    # ------------------------------------------------------------------

    def _resolve_id(self, pitcher_name: str) -> int:
        if pitcher_name not in PITCHER_ID_MAP:
            raise PitcherNotFoundError(
                f"Pitcher '{pitcher_name}' not found. "
                f"Available: {list(PITCHER_ID_MAP.keys())}"
            )
        return PITCHER_ID_MAP[pitcher_name]

    def _cache_path(self, pitcher_name: str, season: int) -> Path:
        safe_name = pitcher_name.replace(" ", "_")
        return self._cache_dir / f"{safe_name}_{season}.csv"

    def _fetch_from_api(self, pitcher_id: int, season: int) -> pd.DataFrame:
        """pybaseballを使ってStatcastデータを取得する。"""
        try:
            from pybaseball import statcast_pitcher  # type: ignore
        except ImportError as e:
            raise ImportError(
                "pybaseball is required. Run: pip install pybaseball"
            ) from e

        start = f"{season}-03-01"
        end   = f"{season}-11-30"
        return statcast_pitcher(start, end, player_id=pitcher_id)

    def _save_cache(self, data: pd.DataFrame, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        data.to_csv(path, index=False)
