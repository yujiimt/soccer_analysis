---
description: 分析をYouTubeショート（ゆっくり音声・縦型60秒）の解説台本に変換する
---
`short-script` スキルに従い $ARGUMENTS の試合の分析をショート解説台本にする。

1. data/matches/<id>.json と既存のフル分析を読む（無ければ /match を先に促す）。
2. config の `short`（speakers/target_seconds/beats/cta）と templates/short_template.md に沿って構成。
3. ゆっくり音声前提：魔理沙（解説）×霊夢（聞き役）の掛け合い。冒頭2秒でフック、核の数字は1つだけ、全体300〜450字。
4. 合成音声向けに記号は読みに開く（÷→「わる」）。テロップは [テロップ: 〜] で併記。表・図は使わない。
5. GUARDRAILS 厳守：未取得は「取れていない」と断る／推定は「あくまで推定」／「次に追う論点」必須／出典は概要欄行へ。
6. output/short_<id>.md に保存。Notion 化するなら /notion を促す（別ページ可）。
