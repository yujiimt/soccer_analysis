---
description: 分析をポッドキャスト（2人掛け合い）の台本に変換する
---
`podcast-script` スキルに従い $ARGUMENTS の試合の分析をラジオ台本にする。

1. data/matches/<id>.json と既存のフル分析を読む（無ければ /match を先に促す）。
2. config の `podcast`（show_name/hosts/segments/target_minutes）と templates/podcast_template.md に沿って構成。
3. MC（リスナー代弁）×アナ（解説）の掛け合いに変換。表・数式・図は耳で追える口語に直す。
4. GUARDRAILS を口頭でも厳守：未取得は「取れていない」と明言／推定は「あくまで推定ですが」／
   「次に追う論点（縦糸）」コーナー必須／出典は末尾クレジット（二次は暫定）。
5. output/podcast_<id>.md に保存。続けて Notion 化するなら /notion を促す。
