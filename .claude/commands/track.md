---
description: 累積トラッカーを更新し推移グラフを描く
---
1. python -m lib.tracker rebuild で data/tracker.csv を JSON 群から再生成。
2. python -m lib.charts で goals_vs_xg / xgd / points の PNG を output/ に生成。
3. summary（試合数・勝点・得失点）と、縦糸（config の standing_threads）の最新変化を一覧。
4. 未取得でプロットから外れた点があれば明記（捏造しない）。
