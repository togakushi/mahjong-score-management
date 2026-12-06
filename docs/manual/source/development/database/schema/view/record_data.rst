.. index::
   pair: view; record_data
   :name: view-record_data

record_data
===========

レコード集計用テンポラリVIEW。

内容
----

.. list-table::
   :width: 100%
   :widths: 20 30 50
   :header-rows: 1

   * - カラム名
     - 参照元
     - 内容
   * - playtime
     - result.playtime
     - 集計対象ゲームが記録された時間
   * - seat
     -
     - 席情報

       :全席: 0
       :東家: 1
       :南家: 2
       :西家: 3
       :北家: 4
   * - rank
     - result.p?_rank
     - 順位
   * - guest
     - member.id
     - ゲストフラグ( ``1`` = ゲスト)
   * - mode
     - result.mode
     - 集計モード
   * - rule_version
     - result.rule_version
     - `ルール識別子` を示す文字列
   * - comment
     - result.comment
     - ゲームコメント
   * - source
     - result.source
     - スコア入力元識別子
   * - guest_count
     -
     - 集計対象ゲームのゲストの人数
   * - same_team
     -
     - 集計対象ゲームに同じチームのメンバーが存在すれば ``1``
   * - player_name
     - result.p?_name
     - プレイヤー名
   * - team_name
     - team.name
     - チーム名
   * - cond
     -
     - カウント対象順位レコード種別

       :top1: 1位
       :top2: 1位、2位
       :top3: 1位、2位、3位
       :lose2: 2位、3位、4位
       :lose3: 2位、3位
       :lose4: 4位
   * - ok
     -
     - 集計対象順位チェックフラグ
   * - grp
     -
     - 連続カウントグループ
