---
description: 定性テンプレ10セクション＋定量3層でフル分析する
---
`match-analysis` と `quant-eval` スキルに従い $ARGUMENTS の試合を分析する。

1. data/matches/<id>.json を読む（無ければ /fetch を促す）。
2. lib/metrics・lib/rubric で定量を計算。
3. templates/match_template.md の10セクションを埋める。データ層に効率指標表を入れる。
4. セクション10「次に追う論点」を必ず出力。【事実】/【推定】を明示（GUARDRAIL 3）。
5. 世論とデータの乖離があればデータ側の補正を添える。
6. 確定後、JSON の rubric/one_liner/threads を更新し /track を促す。
