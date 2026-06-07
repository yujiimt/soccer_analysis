"""短いクリップを静止画（フレーム）に分解する。

エージェントは動画をネイティブに観られないため、ffmpeg でコマを切り出し、その
PNG を画像として読む（view する）ことでシーン解析する。

使い方:
    python -m lib.frames <clip.mp4> --fps 2          # 毎秒2コマ
    python -m lib.frames <clip.mp4> --keyframes      # キーフレームのみ
出力: output/frames/<clip名>/frame_0001.png ...

注意（限界）:
- フル90分は非現実的。1プレー10〜30秒のクリップ向け。
- コマ間の動き・スピード・連続したランは欠落する。
- 得意なのは「決定的瞬間のフリーズフレーム」（立ち位置・体の向き・空きスペース）。
"""
from __future__ import annotations
import argparse
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).parents[1]


def extract(clip: str, fps: float | None = 2.0, keyframes: bool = False) -> pathlib.Path:
    if shutil.which("ffmpeg") is None:
        raise SystemExit("ffmpeg が見つかりません。`apt-get install -y ffmpeg` 等で導入を。")
    src = pathlib.Path(clip)
    if not src.exists():
        raise SystemExit(f"クリップが無い: {src}")
    outdir = ROOT / "output" / "frames" / src.stem
    outdir.mkdir(parents=True, exist_ok=True)
    pattern = str(outdir / "frame_%04d.png")
    if keyframes:
        vf = "select=eq(pict_type\\,I)"
        cmd = ["ffmpeg", "-y", "-i", str(src), "-vf", vf, "-vsync", "vfr", pattern]
    else:
        cmd = ["ffmpeg", "-y", "-i", str(src), "-vf", f"fps={fps}", pattern]
    subprocess.run(cmd, check=True, capture_output=True)
    frames = sorted(outdir.glob("frame_*.png"))
    print(f"{len(frames)} フレーム -> {outdir}")
    print("次のステップ: 各 PNG を view し、決定的瞬間のコマを選んで解析する。")
    return outdir


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--fps", type=float, default=2.0)
    ap.add_argument("--keyframes", action="store_true")
    a = ap.parse_args()
    extract(a.clip, fps=None if a.keyframes else a.fps, keyframes=a.keyframes)
