---
description: 定量評価のみ（効率指標＋6軸ルーブリック）を出す
---
`quant-eval` スキルに従い $ARGUMENTS を定量評価する。
1. MatchInput を組み、lib.metrics.all_metrics を計算（未取得は None）。
2. 6軸を採点（アンカー表）。config の重みで composite を算出。
3. 効率指標表＋ルーブリック表＋一文の所見を出す。試合状況による上下は注記。
