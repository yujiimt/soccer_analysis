"""派生効率指標の計算。

設計方針:
- 入力が None（未取得）の指標は、結果も None を返す。決して 0 や推測値で代替しない。
- ゼロ除算は None を返す（xG=0 のとき決定力は定義しない）。
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


def _safe_div(num: Optional[float], den: Optional[float]) -> Optional[float]:
    if num is None or den is None:
        return None
    if den == 0:
        return None
    return round(num / den, 3)


@dataclass
class MatchInput:
    gf: Optional[int] = None            # 得点
    ga: Optional[int] = None            # 失点
    xg: Optional[float] = None          # 自xG
    xga: Optional[float] = None         # 被xG
    shots: Optional[int] = None
    shots_on_target: Optional[int] = None
    pk_scored: Optional[int] = None     # PK戦の成功数
    pk_taken: Optional[int] = None      # PK戦の試行数


def finishing(m: MatchInput) -> Optional[float]:
    """決定力 = 得点 / xG。>1 過剰達成 / <1 決め損ね。"""
    return _safe_div(m.gf, m.xg)


def defensive_efficiency(m: MatchInput) -> Optional[float]:
    """守備効率 = 失点 / 被xG。低いほど良い（<1 で被xG以下に抑えた）。"""
    return _safe_div(m.ga, m.xga)


def xgd(m: MatchInput) -> Optional[float]:
    """xG差 = 自xG - 被xG。その試合の「地力」。"""
    if m.xg is None or m.xga is None:
        return None
    return round(m.xg - m.xga, 3)


def shot_conversion(m: MatchInput) -> Optional[float]:
    return _safe_div(m.gf, m.shots)


def sot_ratio(m: MatchInput) -> Optional[float]:
    return _safe_div(m.shots_on_target, m.shots)


def pk_conversion(m: MatchInput) -> Optional[float]:
    return _safe_div(m.pk_scored, m.pk_taken)


def all_metrics(m: MatchInput) -> dict:
    return {
        "finishing": finishing(m),
        "defensive_efficiency": defensive_efficiency(m),
        "xgd": xgd(m),
        "shot_conversion": shot_conversion(m),
        "sot_ratio": sot_ratio(m),
        "pk_conversion": pk_conversion(m),
    }


def points(result: str, rule: dict) -> int:
    """result: 'win' | 'pk_win' | 'pk_loss' | 'loss'"""
    return int(rule.get(result, 0))


if __name__ == "__main__":
    # 第2節 ガンバ（実データ）でスモークテスト
    r2 = MatchInput(gf=0, ga=0, xg=1.02, xga=1.84, shots=17,
                    pk_scored=2, pk_taken=5)
    from pprint import pprint
    pprint(all_metrics(r2))
