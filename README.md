# 蹴球アナリティクス・エージェント

サッカーのマッチ分析を「データ収集 → 定性分析 → 定量評価 → 可視化 → コンテンツ化」で
一貫して回す Claude Code エージェント。動作確認済みの実コードと、ガンバ大阪2026年
第1〜3節の実データ（seed）を同梱。

## セットアップ
```bash
pip install pyyaml matplotlib            # 計算・描画
apt-get install -y ffmpeg                # クリップのフレーム抽出（任意）
apt-get install -y fonts-noto-cjk        # チャートの日本語ラベル（任意）
```
Claude Code でこのフォルダを開けば、`CLAUDE.md` と `.claude/commands/` が読み込まれる。

## スラッシュコマンド
| コマンド | 役割 |
|---|---|
| `/fetch <試合>`   | データ収集 → `data/matches/<id>.json` |
| `/match <試合>`   | 定性10セクション＋定量3層でフル分析 |
| `/quant <試合>`   | 定量のみ（効率指標＋6軸ルーブリック） |
| `/clip <path>`    | クリップをフレーム分解してシーン解析 |
| `/track`          | 累積CSV更新＋推移グラフ生成 |
| `/content`        | X/note/レポートのドラフト生成 |
| `/podcast <試合>` | 分析を2人掛け合いのポッドキャスト台本に → `output/podcast_<id>.md` |
| `/short <試合>`   | 分析を YouTube ショート（ゆっくり音声・縦型60秒）台本に → `output/short_<id>.md` |
| `/notion <試合>`  | 分析・台本・グラフを Notion ページに出力（タイトル＝試合名 ｜ シーズン名 ｜ 年月日） |

## CLI（コマンド外でも使える）
```bash
python -m lib.tracker rebuild     # JSON群 → data/tracker.csv 再生成
python -m lib.tracker summary     # 試合数・勝点・得失点
python -m lib.charts              # output/ に goals_vs_xg / xgd / points を描画
python -m lib.frames clip.mp4 --fps 2
python -m lib.publish <id>        # Notion 用タイトル（試合名｜シーズン名｜年月日）＋メタ表を生成
```

## 同梱の実データ（ガンバ大阪 2026）
| 節 | 相手 | スコア | 結果 | xG(自) | 決定力 |
|---|---|---|---|---|---|
| 1 | C大阪(A) | 0-0 | PK勝 | 1.36 | 0.00 |
| 2 | 名古屋(H) | 0-0 | PK負 | 1.02 | 0.00 |
| 3 | 岡山(A) | 2-1 | 勝 | 未取得 | — |
→ 3試合 勝点6・得点2失点1。`goals_vs_xg.png` が「R1/R2は大幅な決め損ね」を可視化。

## 設計原則（CLAUDE.md の GUARDRAILS）
1. 数値を捏造しない（未取得は null＋本文明記）
2. 推定は `【推定】` 明示
3. 「次に追う論点」を毎回必ず出力
4. 動画はネイティブ不可。クリップはフレーム分解で代替（限界を添える）
5. 出典を残す（一次優先・二次は provisional）
6. 世論とデータの乖離はデータ側の補正を提示

## 拡張のヒント
- `config/team.yaml` の `focus_team` で対象チーム切替、`rubric_weights` で採点の重み調整。
- **Notion 出力**：`/notion <試合>` で分析・台本・グラフ注記を1ページに公開。タイトルは
  `lib/publish` が「試合名 ｜ シーズン名 ｜ 年月日」で固定生成。出力先は `config/team.yaml` の
  `notion.parent_page_id` か `notion.data_source_id` を埋める（未設定ならワークスペース直下）。
  Notion MCP（`mcp__Notion__*`）が必要。
- **ポッドキャスト台本**：`/podcast <試合>` で2人掛け合いのラジオ台本を生成。構成・話者・尺は
  `config/team.yaml` の `podcast`、ひな型は `templates/podcast_template.md`。
- **YouTube ショート台本**：`/short <試合>` でゆっくり音声前提の縦型60秒台本を生成（魔理沙×霊夢・
  テロップ指示つき）。構成・話者・尺は `config/team.yaml` の `short`、ひな型は `templates/short_template.md`。
- Slack 連携は MCP を足し、`/track` 後に通知やDB追記を足す。
- xG自動取得は対応ソースのAPI/スクレイパを `lib/` に足す（取得不可は null を維持）。
