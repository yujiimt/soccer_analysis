---
name: notion-publish
description: 分析・台本・グラフを Notion ページとして公開する手順。/notion から呼ぶ。タイトルは「試合名 ｜ シーズン名 ｜ 年月日」。
---

# Notion への出力

分析の成果物（フル分析／ポッドキャスト台本／推移グラフ）を Notion に1ページとして残す。
Notion 連携は **Notion MCP**（`mcp__Notion__*`）で行う。本スキルは「何を・どんなタイトルで・どこに」を定義する。

## タイトル規則（厳守・変更しない）

```
試合名 ｜ シーズン名 ｜ 年月日
例) 第3節 ガンバ大阪 vs ファジアーノ岡山 ｜ 2026 明治安田J1百年構想リーグ WEST ｜ 2026年02月22日
```

タイトルとメタ表は推測で作らず、必ず次で生成する：

```bash
python -m lib.publish <match_id>          # title / properties / facts / meta_markdown を JSON で取得
python -m lib.publish <match_id> --title  # タイトル文字列だけ
```

## 手順

1. 対象試合の `data/matches/<id>.json` を確認（無ければ `/fetch` を促す）。
2. `python -m lib.publish <id>` を実行し、`title` と `meta_markdown`（冒頭メタ表）を得る。
3. 出力先（親）を `config/team.yaml` の `notion` から決める：
   - `data_source_id` があれば DB 配下に作成（`parent.type = data_source_id`）。
   - なければ `parent_page_id` 配下のページとして作成（`parent.type = page_id`）。
   - どちらも `null` なら、まずユーザーに公開先を確認する。決まらなければワークスペース直下の単独ページとして作成し、その旨を伝える。
   - DB URL しか分からない場合は先に `mcp__Notion__notion-fetch` でスキーマと data source URL（`collection://...`）を取得する。
4. `mcp__Notion__notion-create-pages` でページを作る：
   - `properties.title` ＝ lib/publish の `title`。**本文先頭にタイトルを再掲しない**（プロパティが見出しになる）。
   - `icon` ＝ config の `notion.icon`（既定 ⚽）。
   - `content`（Notion-flavored Markdown）の組み立て：
     1. 冒頭に `meta_markdown`（メタ表）。
     2. `config.notion.include` が true のものを見出し付きで連結：
        - `analysis`: /match のフル分析（10セクション＋データ層）。
        - `podcast`: ポッドキャスト台本（`/podcast` の成果物。無ければ生成を促す）。
        - `charts`: `output/*.png` は API で自動添付できないため、本文に
          「グラフは output/goals_vs_xg.png 等を手動添付」と注記する（捏造で埋めない）。
   - Markdown 記法に不安があれば、先に MCP リソース `notion://docs/enhanced-markdown-spec` を読む。
5. 既に同じ試合のページがある場合（`mcp__Notion__notion-search` で重複確認）は、新規作成せず
   `mcp__Notion__notion-update-page` で追記更新するか、ユーザーに方針を確認する。
6. 作成後、ページ URL をユーザーに返す。

## GUARDRAILS（Notion 上でも同じ）

- 未取得の数値は空欄／「未取得」のまま。Notion 用に体裁を整えるために推測で埋めない（GUARDRAIL 1）。
- 推定には `【推定】`、事実には `【事実】`（GUARDRAIL 2/3）。「次に追う論点」セクションは必ず含める。
- 出典（`sources`）はページ末尾に必ず残す。二次ソース由来は「暫定」と明記（GUARDRAIL 5）。
