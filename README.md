# src_mlb_pitch_analyzer

MLB 投手の配球データを取得・分析する Python ツール。

> SUP8 SW構成管理ガイドライン (DPG環境版) 準拠

## 概要

Statcast データを使って投手の配球傾向（球種割合・カウント別傾向・配球シーケンス）を分析する。

## フォルダ構成

```
src_mlb_pitch_analyzer/
├── src/
│   ├── fetcher/      Statcastデータ取得モジュール
│   ├── analyzer/     配球分析ロジック
│   └── visualizer/   グラフ・ゾーンチャート生成
├── conf/             設定ファイル（対象投手など）
├── script/           実行スクリプト
├── test/
│   ├── unittest/     ユニットテスト（pytest）
│   └── fixtures/     テスト用サンプルデータ（GitLFS）
├── binary/           バイナリ成果物（GitLFS）
└── .github/workflows/ CI設定（lint + test + coverage）
```

## セットアップ

```bash
pip install -r requirements.txt
```

## 使い方

```bash
python script/analyze.py --pitcher "Yoshinobu Yamamoto" --season 2024
```

## 関連リポジトリ

- `doc_mlb_pitch_analyzer`: 要件・設計・テスト仕様書

## ブランチ運用（SUP8§9準拠）

| ブランチ | 命名規則 | 用途 |
|---|---|---|
| main | `mlb1-main` | 主幹（直接push禁止） |
| feature | `mlb1-<機能名>-fea` | 機能開発 |
| PR | `mlb1-<名前>-<ID>-pr` | レビュー用 |
