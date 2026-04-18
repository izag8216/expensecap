[![header](https://capsule-render.vercel.app/api?section=header&type=soft&color=0:1B5E20,100:4CAF50&fontColor=FFFFFF&height=220&fontSize=55&fontAlignY=42&desc=%E3%82%AA%E3%83%95%E3%83%A9%E3%82%A4%E3%83%B3%E7%A8%AE%E8%BB%BD%E7%B5%8C%E8%B2%BB%E3%83%88%E3%83%A9%E3%83%83%E3%82%AB%E3%83%BC&descSize=20&descAlignY=62&descAlign=center&text=expensecap)](https://github.com/izag8216/expensecap)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-64%20passing-brightgreen?style=flat-square)](tests/)
[![Coverage](https://img.shields.io/badge/Coverage-94%25-brightgreen?style=flat-square)](tests/)

**[English](README.md)**

フリーランス・個人事業主向けの超シンプル経費トラッカー。2秒で経費を記録、確定申告そのまま使えるサマリー。クラウド不要、アカウント不要、会計用語なし。

## 特徴

- **1コマンドで記録** -- `expensecap log -a 2980 -c software -n "Cursor Pro"`
- **カテゴリ集計** -- カテゴリ別の合計・割合を即座に表示
- **期間レポート** -- 年・月・任意の期間で集計
- **エクスポート** -- CSV/JSON出力（確定申告・スプレッドシート対応）
- **編集・削除** -- 確認プロンプト付きのフルCRUD
- **ゼロ設定** -- SQLiteデータベースは `~/.expensecap/expenses.db` に自動生成
- **完全オフライン** -- インターネット不要、API不要、トラッキングなし

## インストール

```bash
pip install expensecap
```

[pipx](https://pypa.github.io/pipx/) 推奨:

```bash
pipx install expensecap
```

ソースから:

```bash
git clone https://github.com/izag8216/expensecap.git
cd expensecap
pip install -e .
```

## 使い方

```bash
# 初期化（~/.expensecap/expenses.db を作成）
expensecap init

# 経費を記録
expensecap log --amount 2980 --category software --note "Cursor Pro"
expensecap log --amount 15000 --category hosting --note "VPS April"
expensecap log -a 2500 -c equipment -n "USB hub" -d 2026-04-15

# カテゴリ一覧
expensecap categories

# 年間レポート
expensecap report --year 2026

# 月次レポート
expensecap report --month 2026-04

# 確定申告用にエクスポート
expensecap export --year 2026 --format csv
expensecap export --year 2026 --format json --output my-expenses.json

# エントリを編集
expensecap edit 1 --amount 3500

# エントリを削除
expensecap delete 2          # 確認あり
expensecap delete 2 --force  # 確認なし
```

## コマンド一覧

| コマンド | 説明 |
|---------|------|
| `init` | データベースの初期化 |
| `log` | 経費エントリの記録 |
| `report` | 期間別の経費レポート |
| `categories` | カテゴリ別の合計一覧 |
| `export` | CSV/JSONファイルへのエクスポート |
| `edit` | エントリの編集 |
| `delete` | エントリの削除 |

## データベース

データは `~/.expensecap/expenses.db` (SQLite) に保存されます。カスタムパスを指定する場合:

```bash
expensecap --db /path/to/custom.db init
```

## 開発

```bash
# セットアップ
pip install -e ".[dev]"

# テスト実行
pytest

# リント
ruff check src/ tests/

# ビルド
python -m build
```

## ライセンス

[MIT](LICENSE) - 個人・商用ともに無料。
