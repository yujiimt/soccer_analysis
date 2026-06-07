"""累積トラッカー。

per-match JSON（data/matches/*.json）を読み、効率指標と勝点を計算して
data/tracker.csv に1行ずつ書き出す。正本は JSON 側。CSV はいつでも rebuild 可能。

使い方:
    python -m lib.tracker rebuild      # JSON 群から CSV を作り直す
    python -m lib.tracker show         # 現在の CSV を表示
"""
from __future__ import annotations
import csv
import json
import pathlib
import sys
import yaml

ROOT = pathlib.Path(__file__).parents[1]
MATCH_DIR = ROOT / "data" / "matches"
CSV_PATH = ROOT / "data" / "tracker.csv"
CFG = yaml.safe_load((ROOT / "config" / "team.yaml").read_text())

from lib.metrics import MatchInput, all_metrics, points  # noqa: E402

FIELDS = [
    "round", "date", "opponent", "venue", "score", "gf", "ga",
    "result", "points", "xg", "xga", "xgd", "finishing",
    "defensive_efficiency", "shots", "pk", "rubric_composite", "note",
]


def _focus(match: dict) -> dict:
    """JSON から focus_team 視点の行データを取り出す。"""
    t = match["teams"]
    me = t["focus"]
    opp = t["opponent"]
    mi = MatchInput(
        gf=me.get("gf"), ga=opp.get("gf"),
        xg=me.get("xg"), xga=opp.get("xg"),
        shots=me.get("shots"),
        pk_scored=me.get("pk_scored"), pk_taken=me.get("pk_taken"),
    )
    metrics = all_metrics(mi)
    pk = ""
    if me.get("pk_scored") is not None:
        pk = f"{me['pk_scored']}-{opp.get('pk_scored','?')}"
    return {
        "round": match.get("round"),
        "date": match.get("date"),
        "opponent": opp.get("name"),
        "venue": match.get("home_away"),
        "score": f"{me.get('gf','?')}-{opp.get('gf','?')}",
        "gf": me.get("gf"),
        "ga": opp.get("gf"),
        "result": match.get("result"),
        "points": points(match.get("result", ""), CFG["points_rule"]),
        "xg": me.get("xg"),
        "xga": opp.get("xg"),
        "xgd": metrics["xgd"],
        "finishing": metrics["finishing"],
        "defensive_efficiency": metrics["defensive_efficiency"],
        "shots": me.get("shots"),
        "pk": pk,
        "rubric_composite": (match.get("rubric") or {}).get("composite"),
        "note": match.get("one_liner", ""),
    }


def rebuild() -> list[dict]:
    rows = []
    for f in sorted(MATCH_DIR.glob("*.json")):
        if f.name.startswith("_"):
            continue
        rows.append(_focus(json.loads(f.read_text())))
    rows.sort(key=lambda r: (r["round"] is None, r["round"]))
    with CSV_PATH.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in FIELDS})
    return rows


def show() -> None:
    if not CSV_PATH.exists():
        print("tracker.csv がありません。先に rebuild してください。")
        return
    print(CSV_PATH.read_text())


def summary() -> dict:
    rows = rebuild()
    pts = sum(r["points"] for r in rows)
    gf = sum(r["gf"] for r in rows if r["gf"] is not None)
    ga = sum(r["ga"] for r in rows if r["ga"] is not None)
    return {"matches": len(rows), "points": pts, "gf": gf, "ga": ga}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    if cmd == "rebuild":
        rows = rebuild()
        print(f"rebuilt {len(rows)} rows -> {CSV_PATH}")
        print(summary())
    elif cmd == "show":
        show()
    elif cmd == "summary":
        print(summary())
