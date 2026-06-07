---
description: 分析・台本・グラフを Notion ページに出力する（タイトル＝試合名｜シーズン名｜年月日）
---
`notion-publish` スキルに従い $ARGUMENTS の試合の成果物を Notion に1ページで公開する。

1. `python -m lib.publish <id>` でタイトルとメタ表を生成（タイトル規則は厳守・推測で作らない）。
2. 出力先は config の `notion`（data_source_id → DB配下 / parent_page_id → ページ配下 / どちらも null ならユーザーに確認）。
3. `mcp__Notion__notion-create-pages` で作成。冒頭にメタ表、続けて `notion.include` が true の
   分析／ポッドキャスト台本を見出し付きで束ねる。グラフは手動添付の注記を入れる（捏造しない）。
4. 既存ページがあれば `notion-search` で重複確認し、追記更新か新規かを判断。
5. 作成した Notion ページの URL を返す。GUARDRAILS（捏造禁止・推定明記・出典・縦糸）は Notion 上でも厳守。
