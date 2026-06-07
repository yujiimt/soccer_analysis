"""6軸ルーブリックのスコアリング。

各軸 0-10。重みは config/team.yaml の rubric_weights。
- スコアが None（評価不能）の軸は加重平均から除外し、composite に注記を残す。
- スコアは人間アナリスト or 定量指標補助で付ける（付け方は skills/quant-eval 参照）。
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional

AXES = [
    ("creation", "チャンス創出"),
    ("suppression", "被チャンス抑制"),
    ("finishing", "決定力"),
    ("possession", "保持・前進の質"),
    ("pressing", "プレス強度"),
    ("discipline", "規律"),
]


@dataclass
class Rubric:
    creation: Optional[float] = None
    suppression: Optional[float] = None
    finishing: Optional[float] = None
    possession: Optional[float] = None
    pressing: Optional[float] = None
    discipline: Optional[float] = None

    def composite(self, weights: dict) -> dict:
        num = 0.0
        wsum = 0.0
        missing = []
        for key, label in AXES:
            val = getattr(self, key)
            w = float(weights.get(key, 1.0))
            if val is None:
                missing.append(label)
                continue
            if not 0 <= val <= 10:
                raise ValueError(f"{key} は 0-10 の範囲: {val}")
            num += val * w
            wsum += w
        score = round(num / wsum, 2) if wsum > 0 else None
        return {"composite": score, "missing_axes": missing}

    def as_row(self) -> dict:
        return {f"rubric_{k}": getattr(self, k) for k, _ in AXES}


def to_table(r: Rubric) -> str:
    lines = ["| 軸 | スコア |", "|---|---|"]
    for key, label in AXES:
        v = getattr(r, key)
        lines.append(f"| {label} | {'—' if v is None else v} |")
    return "\n".join(lines)


if __name__ == "__main__":
    import yaml, pathlib
    cfg = yaml.safe_load(
        (pathlib.Path(__file__).parents[1] / "config/team.yaml").read_text())
    # 第1節 ガンバの暫定レーティング
    r1 = Rubric(creation=7, suppression=7, finishing=2,
                possession=5, pressing=7, discipline=3)
    print(to_table(r1))
    print(r1.composite(cfg["rubric_weights"]))
