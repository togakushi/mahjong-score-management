# mahjong-score-management

麻雀のスコアを記録・集計するツール。

Slack または Discord との連携により、プレイヤーの成績を自動記録し、ランキングやグラフで可視化する。

## 概要

本プロジェクトは麻雀プレイヤーのスコア管理を自動化し、以下を実現する：

* スコアの自動記録と集計
* プレイヤー成績の可視化（グラフ、ランキング）
* 複数プラットフォーム（Slack、Discord）への対応

## 環境要件

* **Python**: 3.12 ～ 3.15

## 主な機能

### スコア記録（ [詳細](https://togakushi.github.io/mahjong-score-management/manual/users/record/score.html) ）

以下のフォーマットに一致した投稿をデータベースに取り込む：

```
<成績記録キーワード>
東家プレイヤー名 東家素点
南家プレイヤー名 南家素点
西家プレイヤー名 西家素点
北家プレイヤー名 北家素点
```

> [!TIP]
> 入力した素点情報から順位を自動算出し、定義された順位点を加算してデータベースに記録する。

### メンバー管理

成績管理対象のプレイヤーを登録し、スコアを蓄積する。

### 成績集計

* **成績サマリ出力**（ [詳細](https://togakushi.github.io/mahjong-score-management/manual/users/functions/summary/results_table_all.html) ）
  * 記録されたスコアを集計し、一覧で出力する。

* **グラフ生成**（ [詳細](https://togakushi.github.io/mahjong-score-management/manual/users/functions/summary/point_transition.html) ）
  * スコアの推移をグラフで可視化する。

* **成績詳細**（ [詳細](https://togakushi.github.io/mahjong-score-management/manual/users/functions/summary/results_details.html)）
  * トップ率など詳細な成績統計を生成する。

### 成績分析

* **ランキング出力**（ [詳細](https://togakushi.github.io/mahjong-score-management/manual/users/functions/analysis/ranking.html) ）
  * 記録されたスコアを集計し、プレイヤーランキングを出力する。

## セットアップ

プラットフォーム別のセットアップガイド：

* [Slack 連携](https://togakushi.github.io/mahjong-score-management/manual/admins/setting/for_slack/index.html)
* [Discord 連携](https://togakushi.github.io/mahjong-score-management/manual/admins/setting/for_discord/index.html)

## ドキュメント

* [プロジェクトサイト](https://togakushi.github.io/mahjong-score-management/)
