"""
test_fetcher.py
fetcher/statcast_client.py のユニットテスト

pybaseball への外部API呼び出しは unittest.mock でモック化。
実際のネットワーク通信は一切行わない。

対応要件: REQ-001-01〜03
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from src.fetcher.statcast_client import PitcherNotFoundError, StatcastClient

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_statcast_df() -> pd.DataFrame:
    """モック用最小限Statcastデータ（3投球）"""
    return pd.DataFrame({
        "pitch_type": ["FF", "SL", "CH"],
        "balls":      [0, 1, 2],
        "strikes":    [0, 1, 2],
        "stand":      ["R", "L", "R"],
        "events":     [None, None, "strikeout"],
        "release_speed": [94.1, 84.3, 86.5],
    })


@pytest.fixture
def client(tmp_path: Path) -> StatcastClient:
    """一時ディレクトリをキャッシュとして使うクライアント"""
    return StatcastClient(cache_dir=str(tmp_path / "statcast"))


# ---------------------------------------------------------------------------
# StatcastClient.get_pitcher_data
# ---------------------------------------------------------------------------

class TestGetPitcherDataCacheHit:
    def test_reads_from_cache_when_exists(
        self, client: StatcastClient, tmp_path: Path, sample_statcast_df: pd.DataFrame
    ) -> None:
        """キャッシュファイルが存在する場合、APIを呼ばずキャッシュを返す"""
        cache_dir = tmp_path / "statcast"
        cache_dir.mkdir(parents=True)
        cache_file = cache_dir / "Yoshinobu_Yamamoto_2024.csv"
        sample_statcast_df.to_csv(cache_file, index=False)

        with patch.object(client, "_fetch_from_api") as mock_api:
            result = client.get_pitcher_data("Yoshinobu Yamamoto", 2024, use_cache=True)
            mock_api.assert_not_called()

        assert len(result) == 3
        assert list(result["pitch_type"]) == ["FF", "SL", "CH"]

    def test_cache_content_matches_saved_data(
        self, client: StatcastClient, tmp_path: Path, sample_statcast_df: pd.DataFrame
    ) -> None:
        """キャッシュの読み込み内容がオリジナルと一致する"""
        cache_dir = tmp_path / "statcast"
        cache_dir.mkdir(parents=True)
        (cache_dir / "Shota_Imanaga_2024.csv").write_text(
            sample_statcast_df.to_csv(index=False)
        )

        with patch.object(client, "_fetch_from_api"):
            result = client.get_pitcher_data("Shota Imanaga", 2024)

        assert set(result.columns).issuperset({"pitch_type", "balls", "strikes"})


class TestGetPitcherDataCacheMiss:
    def test_calls_api_when_no_cache(
        self, client: StatcastClient, sample_statcast_df: pd.DataFrame
    ) -> None:
        """キャッシュなしはAPIを1回呼ぶ"""
        with patch.object(
            client, "_fetch_from_api", return_value=sample_statcast_df
        ) as mock_api:
            result = client.get_pitcher_data("Yoshinobu Yamamoto", 2024, use_cache=True)
            mock_api.assert_called_once_with(673548, 2024)

        assert not result.empty

    def test_cache_file_created_after_api_call(
        self, client: StatcastClient, sample_statcast_df: pd.DataFrame
    ) -> None:
        """APIコール後にキャッシュCSVが保存される"""
        with patch.object(client, "_fetch_from_api", return_value=sample_statcast_df):
            client.get_pitcher_data("Yoshinobu Yamamoto", 2024, use_cache=True)

        cache_files = list(Path(client._cache_dir).glob("*.csv"))
        assert len(cache_files) == 1
        assert "Yoshinobu_Yamamoto_2024" in cache_files[0].name

    def test_use_cache_false_ignores_existing_cache(
        self, client: StatcastClient, tmp_path: Path, sample_statcast_df: pd.DataFrame
    ) -> None:
        """use_cache=Falseはキャッシュがあっても必ずAPIを呼ぶ"""
        cache_dir = tmp_path / "statcast"
        cache_dir.mkdir(parents=True)
        cache_file = cache_dir / "Yoshinobu_Yamamoto_2024.csv"
        sample_statcast_df.to_csv(cache_file, index=False)

        with patch.object(
            client, "_fetch_from_api", return_value=sample_statcast_df
        ) as mock_api:
            client.get_pitcher_data("Yoshinobu Yamamoto", 2024, use_cache=False)
            mock_api.assert_called_once()


class TestGetPitcherDataErrors:
    def test_unknown_pitcher_raises_error(self, client: StatcastClient) -> None:
        """未知の投手名はPitcherNotFoundError（IDマップ外）"""
        with pytest.raises(PitcherNotFoundError, match="not found"):
            client.get_pitcher_data("Taro Yamada", 2024)

    def test_empty_api_response_raises_error(self, client: StatcastClient) -> None:
        """APIが空DataFrameを返すとPitcherNotFoundError"""
        with patch.object(client, "_fetch_from_api", return_value=pd.DataFrame()):
            with pytest.raises(PitcherNotFoundError, match="No data found"):
                client.get_pitcher_data("Yoshinobu Yamamoto", 2024, use_cache=False)

    def test_error_message_contains_pitcher_name(self, client: StatcastClient) -> None:
        """エラーメッセージに投手名が含まれる"""
        with patch.object(client, "_fetch_from_api", return_value=pd.DataFrame()):
            with pytest.raises(PitcherNotFoundError, match="Yoshinobu Yamamoto"):
                client.get_pitcher_data("Yoshinobu Yamamoto", 2024, use_cache=False)


# ---------------------------------------------------------------------------
# StatcastClient._resolve_id
# ---------------------------------------------------------------------------

class TestResolveId:
    @pytest.mark.parametrize("pitcher_name, expected_id", [
        ("Yoshinobu Yamamoto", 673548),
        ("Shota Imanaga",      681867),
        ("Kodai Senga",        669923),
        ("Shohei Ohtani",      660271),
    ])
    def test_known_pitchers(self, pitcher_name: str, expected_id: int) -> None:
        """既知の4投手IDが正しく解決される"""
        assert StatcastClient()._resolve_id(pitcher_name) == expected_id

    def test_unknown_pitcher_raises(self) -> None:
        """未登録の投手名はPitcherNotFoundError"""
        with pytest.raises(PitcherNotFoundError):
            StatcastClient()._resolve_id("Unknown Player")

    def test_error_message_lists_available_pitchers(self) -> None:
        """エラーメッセージに利用可能な投手一覧が含まれる"""
        with pytest.raises(PitcherNotFoundError, match="Available"):
            StatcastClient()._resolve_id("Unknown Player")


# ---------------------------------------------------------------------------
# StatcastClient._cache_path
# ---------------------------------------------------------------------------

class TestCachePath:
    def test_spaces_replaced_with_underscores(self) -> None:
        """投手名のスペースはアンダースコアに変換される"""
        client = StatcastClient(cache_dir="/tmp/cache")
        path = client._cache_path("Yoshinobu Yamamoto", 2024)
        assert "Yoshinobu_Yamamoto" in path.name

    def test_season_included_in_filename(self) -> None:
        """ファイル名にシーズン年が含まれる"""
        client = StatcastClient(cache_dir="/tmp/cache")
        path = client._cache_path("Shohei Ohtani", 2023)
        assert "2023" in path.name

    def test_extension_is_csv(self) -> None:
        """拡張子は .csv"""
        client = StatcastClient(cache_dir="/tmp/cache")
        path = client._cache_path("Shohei Ohtani", 2024)
        assert path.suffix == ".csv"
