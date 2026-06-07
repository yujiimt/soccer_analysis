"""出力の公開ヘルパー（Notion 連携の足回り）。

役割:
- per-match JSON から「Notion ページのタイトル」と「メタ情報ブロック」を
  決定論的に組み立てる。タイトルは毎回同じ規則で作る（連載の一覧性を担保）。

タイトル規則（ユーザー要望）:
    試合名 ｜ シーズン名 ｜ 年月日
    例) 第3節 ガンバ大阪 vs ファジアーノ岡山 ｜ 2026 明治安田J1百年構想リーグ ｜ 2026年02月22日

設計方針（GUARDRAILS 準拠）:
- 数値・名称は JSON にある分だけ使う。欠落は推測で埋めず "未取得" と書く。
- 本ファイルは Notion API を直接叩かない。実際のページ作成は
  Notion MCP（mcp__Notion__notion-create-pages）が担い、本ファイルは
  「タイトル・プロパティ・メタ Markdown」を組み立てて渡すだけ。

使い方:
    python -m lib.publish <match_id>           # タイトル＋メタ JSON を表示
    python -m lib.publish <match_id> --title    # タイトルのみ
"""
from __future__ import annotations
import json
import pathlib
import sys
import yaml

ROOT = pathlib.Path(__file__).parents[1]
MATCH_DIR = ROOT / "data" / "matches"
CFG = yaml.safe_load((ROOT / "config" / "team.yaml").read_text())

_RESULT_JA = {
    "win": "勝利", "loss": "敗戦", "draw": "引分",
    "pk_win": "PK勝", "pk_loss": "PK負",
}


def _load(match_id: str) -> dict:
    f = MATCH_DIR / f"{match_id}.json"
    if not f.exists():
        raise SystemExit(f"見つかりません: {f}（先に /fetch してください）")
    return json.loads(f.read_text())


def _date_ja(date: str | None) -> str:
    """ISO 'YYYY-MM-DD' を 'YYYY年MM月DD日' に。未取得は明示。"""
    if not date:
        return "日付未取得"
    try:
        y, m, d = date.split("-")
        return f"{y}年{m}月{d}日"
    except ValueError:
        return date


def home_away_names(match: dict) -> tuple[str, str]:
    """(ホーム名, アウェイ名) を返す。home_away は focus 視点。"""
    focus = match["teams"]["focus"].get("name") or "自チーム"
    opp = match["teams"]["opponent"].get("name") or "相手"
    if match.get("home_away") == "A":  # focus がアウェイ
        return opp, focus
    return focus, opp  # 既定（H もしくは不明）は focus をホーム扱い


def match_title(match: dict) -> str:
    """試合名。例: '第3節 ガンバ大阪 vs ファジアーノ岡山'。"""
    home, away = home_away_names(match)
    rnd = match.get("round")
    prefix = f"第{rnd}節 " if rnd is not None else ""
    return f"{prefix}{home} vs {away}"


def season_name(match: dict) -> str:
    """シーズン名。config の season ＋（試合の competition を優先）。"""
    season = str(CFG.get("season", "")).strip()
    comp = (match.get("competition") or CFG.get("competition") or "").strip()
    return " ".join(p for p in (season, comp) if p)


def notion_title(match: dict) -> str:
    """ページタイトル: 試合名 ｜ シーズン名 ｜ 年月日。"""
    return " ｜ ".join([
        match_title(match),
        season_name(match),
        _date_ja(match.get("date")),
    ])


def _score(match: dict) -> str:
    me = match["teams"]["focus"]
    opp = match["teams"]["opponent"]
    base = f"{me.get('gf', '?')}-{opp.get('gf', '?')}"
    if me.get("pk_scored") is not None:
        base += f"（PK {me['pk_scored']}-{opp.get('pk_scored', '?')}）"
    return base


def meta_block(match: dict) -> dict:
    """Notion プロパティ＆メタ Markdown の材料を組み立てる。"""
    home, away = home_away_names(match)
    result = match.get("result", "")
    return {
        "title": notion_title(match),
        "properties": {
            "title": notion_title(match),
        },
        "facts": {
            "試合名": match_title(match),
            "シーズン": season_name(match),
            "日付": _date_ja(match.get("date")),
            "会場": match.get("venue_name") or "未取得",
            "対戦": f"{home} vs {away}",
            "スコア": _score(match),
            "結果": _RESULT_JA.get(result, result or "未取得"),
            "一行": match.get("one_liner") or "未取得",
        },
    }


def meta_markdown(match: dict) -> str:
    """ページ冒頭に置くメタ表（Notion-flavored Markdown）。"""
    facts = meta_block(match)["facts"]
    lines = ["| 項目 | 内容 |", "| --- | --- |"]
    for k, v in facts.items():
        lines.append(f"| {k} | {v} |")
    return "\n".join(lines)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    flags = {a for a in sys.argv[1:] if a.startswith("-")}
    if not args:
        raise SystemExit("使い方: python -m lib.publish <match_id> [--title]")
    m = _load(args[0])
    if "--title" in flags:
        print(notion_title(m))
    else:
        out = meta_block(m)
        out["meta_markdown"] = meta_markdown(m)
        print(json.dumps(out, ensure_ascii=False, indent=2))
