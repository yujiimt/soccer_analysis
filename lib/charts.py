"""シーズン可視化。matplotlib で PNG を output/ に書き出す。

未取得（空欄）のデータ点はスキップする（捏造しない）。日本語フォントが無い環境では
ローマ字ラベルにフォールバックする。

使い方:
    python -m lib.charts all
"""
from __future__ import annotations
import csv
import pathlib
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).parents[1]
CSV_PATH = ROOT / "data" / "tracker.csv"
OUT = ROOT / "output"


def _try_jp_font():
    for name in ["Noto Sans CJK JP", "IPAexGothic", "TakaoPGothic",
                 "Hiragino Sans", "Yu Gothic"]:
        try:
            matplotlib.rcParams["font.family"] = name
            return True
        except Exception:
            continue
    return False


_HAS_JP = _try_jp_font()


def _load() -> list[dict]:
    if not CSV_PATH.exists():
        raise SystemExit("tracker.csv が無い。python -m lib.tracker rebuild を先に。")
    with CSV_PATH.open() as fh:
        return list(csv.DictReader(fh))


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def goals_vs_xg(rows):
    pts = [(r["round"], _f(r["xg"]), _f(r["gf"])) for r in rows]
    pts = [(rd, x, g) for rd, x, g in pts if x is not None and g is not None]
    if not pts:
        return None
    fig, ax = plt.subplots(figsize=(6, 5))
    xs = [x for _, x, _ in pts]
    ys = [g for _, _, g in pts]
    ax.scatter(xs, ys, s=90)
    for rd, x, g in pts:
        ax.annotate(f"R{rd}", (x, g), textcoords="offset points", xytext=(6, 4))
    lim = max(xs + ys + [2]) + 0.5
    ax.plot([0, lim], [0, lim], "--", alpha=0.4)  # y=x（決定力=1）
    ax.set_xlim(0, lim); ax.set_ylim(0, lim)
    ax.set_xlabel("xG"); ax.set_ylabel("Goals")
    ax.set_title("Goals vs xG (above line = overperform)")
    p = OUT / "goals_vs_xg.png"; fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig); return p


def rolling_xgd(rows):
    seq = [(r["round"], _f(r["xgd"])) for r in rows]
    seq = [(rd, v) for rd, v in seq if v is not None]
    if not seq:
        return None
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.axhline(0, color="grey", lw=1)
    ax.plot([f"R{rd}" for rd, _ in seq], [v for _, v in seq], "o-")
    ax.set_ylabel("xGD (xG - xGA)")
    ax.set_title("Match xG difference")
    p = OUT / "xgd.png"; fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig); return p


def cumulative_points(rows):
    cum, total = [], 0
    for r in rows:
        try:
            total += int(r["points"])
        except (TypeError, ValueError):
            pass
        cum.append((r["round"], total))
    if not cum:
        return None
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot([f"R{rd}" for rd, _ in cum], [c for _, c in cum], "o-")
    ax.set_ylabel("Cumulative points")
    ax.set_title("Points progression")
    p = OUT / "points.png"; fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig); return p


def all_charts():
    rows = _load()
    made = [f for f in (goals_vs_xg(rows), rolling_xgd(rows),
                        cumulative_points(rows)) if f]
    for f in made:
        print("wrote", f)
    if not _HAS_JP:
        print("(JPフォント未検出: ラベルはローマ字)")
    return made


if __name__ == "__main__":
    all_charts()
