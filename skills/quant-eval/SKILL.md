---
name: quant-eval
description: 定量評価（派生効率指標＋6軸ルーブリック）の計算と採点基準。/quant から呼ぶ。
---

# 定量評価

## A. 派生効率指標（lib/metrics.py で計算）
- 決定力 = 得点 / xG（>1 過剰達成 / <1 決め損ね）
- 守備効率 = 失点 / 被xG（低いほど良い）
- xGD = xG − 被xG
- シュート変換 = 得点 / シュート、枠内率
- PK変換率 = PK成功 / PK試行

```python
from lib.metrics import MatchInput, all_metrics
m = MatchInput(gf=0, ga=0, xg=1.02, xga=1.84, shots=17, pk_scored=2, pk_taken=5)
all_metrics(m)   # 未取得指標は None（捏造しない）
```

## B. 6軸ルーブリック（各0-10、lib/rubric.py）
採点の目安（アンカー）:

| 軸 | 0-3 | 4-6 | 7-10 |
|---|---|---|---|
| チャンス創出 | xG<0.7/好機僅少 | xG~1.0/普通 | xG高/ビッグチャンス複数 |
| 被チャンス抑制 | 被xG高/再三のピンチ | 被xG中 | 被xG低/完封基調 |
| 決定力 | 得点/xG<0.5 | ~1.0 | >1.3 |
| 保持・前進の質 | 持てず/前進不可 | 持てるが崩せない | 保持から崩しきる |
| プレス強度 | はめられ撤退 | 局所的 | 高位回収/即時奪回 |
| 規律 | 退場/不要なPK献上 | 警告散発 | クリーン |

```python
from lib.rubric import Rubric, to_table
import yaml; w = yaml.safe_load(open("config/team.yaml"))["rubric_weights"]
r = Rubric(creation=7, suppression=7, finishing=2, possession=5, pressing=7, discipline=3)
r.composite(w)   # {'composite': 5.08, 'missing_axes': []}
```

## 注意
- 試合状況（数的優位/不利）でcreation/suppressionが上下する場合は本文に注記。
- 採点は人間の判断が主、指標は補助。重みは config で調整可（決定力・被チャンス抑制を重め）。
