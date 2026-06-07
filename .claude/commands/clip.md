---
description: 短いクリップをフレーム分解してシーン解析する
---
`frame-analysis` スキルに従う。対象クリップ: $ARGUMENTS
1. python -m lib.frames でフレーム抽出（既定 fps=2、必要なら --keyframes）。
2. 生成 PNG を view し、決定的瞬間のコマを選ぶ。
3. 配置・レーン・体の向き・空きスペース・数的関係を読む。
4. 「コマ間は欠落」の限界を必ず添える。結果は match の該当セクションへ統合。
