---
description: 1試合のデータを収集して data/matches/<id>.json を作る
---
`data-sourcing` スキルに従って $ARGUMENTS の試合データを集める。

1. 対戦カード・節・日付を特定（不明なら確認）。
2. スコア・得点者・カード・交代をタイムライン化（一次/ play-by-play）。
3. xG・支配率・シュート・ビッグチャンスを二次ソース（FotMob/Sofascore/Football LAB）で取得。
   取れない指標は null のまま。二次のみ由来は provisional:true。
4. 監督コメントをクラブ公式から。
5. data/matches/_schema.json の形式で JSON 化し保存。sources に出典を必ず記録。
6. 何が取れて何が取れなかったかを最後に列挙する（捏造しない）。
