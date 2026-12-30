"""Render all scenes, concatenate them, and generate EN/ES/ZH subtitles.

    uv run python build.py              # 1080p60 final render
    uv run python build.py -q l         # fast low-quality preview
    uv run python build.py --no-render  # just re-assemble from existing renders
    uv run python build.py -j 1         # render one scene at a time (default: 2 in parallel)

Outputs (in build/):
    count_min_sketch.mp4      video (upload together with the .srt files)
    count_min_sketch.mkv      same video with three soft subtitle tracks
    subtitles/*.srt, *.vtt    standalone subtitle files
"""

import argparse
import json
import re
import subprocess
import sys
import textwrap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from narration import CUES, LANGS

ROOT = Path(__file__).parent
BUILD = ROOT / "build"
TIMINGS = BUILD / "timings"
SCENE_NAMES = ["S01Intro", "S02History", "S03Idea", "S04Sketch", "S05Error", "S06Merge", "S07Variants",
               "S08Elastic", "S09Salsa", "S10ProsCons", "S11Uses", "S12NotUse", "S13Summary"]
OUT = "count_min_sketch"
QUALITY_DIR = {"l": "480p15", "m": "720p30", "h": "1080p60", "p": "1440p60", "k": "2160p60"}
LANG_META = {"en": ("eng", "English"), "es": ("spa", "Español"), "zh": ("chi", "中文（简体）")}
MIN_MIN, MAX_MIN = 10.0, 15.0


def run(cmd):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)


def render(name: str, quality: str) -> bool:
    cmd = ["manim", f"-q{quality}", "scenes.py", name]
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT).returncode == 0


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True).stdout
    return float(out.strip())


def wrap_zh(text: str) -> str:
    """One line, or two balanced lines. Never splits Latin words or numbers."""
    def width(t):  # CJK characters are twice as wide as Latin ones
        return sum(2 if ord(c) > 0x2E80 or c in "“”" else 1 for c in t)

    if width(text) <= 44:
        return text
    # Pieces that must stay together: Latin runs or a single character, plus trailing punctuation.
    pieces = re.findall(r"(?:[A-Za-zÀ-ÿ0-9.,+%−-]+|.)[，。、；：！？”）》]*\s*", text)
    assert "".join(pieces) == text
    cuts = ["".join(pieces[:n]) for n in range(1, len(pieces)) if not pieces[n - 1].endswith(("“", "（", "《"))]
    # Balance the lines, preferring a break after punctuation.
    first = min(cuts, key=lambda a: max(width(a), width(text[len(a):])) - 18 * (a.rstrip()[-1] in "，。、；：！？"))
    return first.rstrip() + "\n" + text[len(first):]


def wrap(text: str, lang: str) -> str:
    if lang == "zh":
        return wrap_zh(text)
    lines = textwrap.wrap(text, width=45)
    if len(lines) > 2:  # rebalance into two lines
        lines = textwrap.wrap(text, width=(len(text) + 1) // 2 + 6)
    return "\n".join(lines)


def ts(t: float, sep=",") -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-q", "--quality", default="h", choices=QUALITY_DIR)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("-j", "--jobs", type=int, default=2, help="scenes to render in parallel; each one needs its own memory")
    ap.add_argument("scenes", nargs="*", help="render only these scenes (default: all)")
    args = ap.parse_args()

    to_render = args.scenes or SCENE_NAMES
    if not args.no_render:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            failed = [n for n, ok in zip(to_render, pool.map(lambda n: render(n, args.quality), to_render)) if not ok]
        # Parallel renders can race on manim's shared LaTeX cache; retry failures one at a time.
        for n in failed:
            run(["manim", f"-q{args.quality}", "scenes.py", n])

    video_dir = ROOT / "media" / "videos" / "scenes" / QUALITY_DIR[args.quality]
    clips = [video_dir / f"{n}.mp4" for n in SCENE_NAMES]
    missing = [c.name for c in clips if not c.exists()]
    if missing:
        sys.exit(f"missing renders: {missing}")

    # Build the cue timeline, offsetting each scene by the real clip durations.
    events, offset, used = [], 0.0, set()
    for name, clip in zip(SCENE_NAMES, clips):
        data = json.loads((TIMINGS / f"{name}.json").read_text())
        for c in data["cues"]:
            events.append((offset + c["start"], offset + c["end"], c["key"]))
            used.add(c["key"])
        offset += probe_duration(clip)
    total = offset
    unused = set(CUES) - used
    if unused:
        print(f"WARNING: cues never used: {sorted(unused)}")

    subs = BUILD / "subtitles"
    subs.mkdir(parents=True, exist_ok=True)
    srt_files = {}
    for lang in LANGS:
        srt, vtt = [], ["WEBVTT", ""]
        for i, (a, b, key) in enumerate(events, 1):
            text = wrap(getattr(CUES[key], lang), lang)
            b = b - 0.05  # tiny gap between consecutive cues
            srt += [str(i), f"{ts(a)} --> {ts(b)}", text, ""]
            vtt += [f"{ts(a, '.')} --> {ts(b, '.')}", text, ""]
        srt_path = subs / f"{OUT}.{lang}.srt"
        srt_path.write_text("\n".join(srt), encoding="utf-8")
        (subs / f"{OUT}.{lang}.vtt").write_text("\n".join(vtt), encoding="utf-8")
        srt_files[lang] = srt_path

    # Concatenate scene clips.
    concat_list = BUILD / "concat.txt"
    concat_list.write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    joined = BUILD / f"{OUT}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", concat_list, "-c", "copy", joined])

    # Mux subtitles as soft tracks (MKV: this ffmpeg build lacks mov_text).
    final = BUILD / f"{OUT}.mkv"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", joined]
    for lang in LANGS:
        cmd += ["-i", srt_files[lang]]
    cmd += ["-map", "0:v"]
    for i in range(len(LANGS)):
        cmd += ["-map", f"{i + 1}:s"]
    cmd += ["-c:v", "copy", "-c:s", "srt"]
    for i, lang in enumerate(LANGS):
        code, title = LANG_META[lang]
        cmd += [f"-metadata:s:s:{i}", f"language={code}", f"-metadata:s:s:{i}", f"title={title}"]
    cmd += ["-disposition:s:0", "default", final]
    run(cmd)

    minutes = total / 60
    print(f"\nDone: {final}  ({int(total // 60)}:{total % 60:04.1f}, {len(events)} cues)")
    if not MIN_MIN <= minutes <= MAX_MIN:
        print(f"WARNING: length {minutes:.2f} min is outside {MIN_MIN}-{MAX_MIN} min")


if __name__ == "__main__":
    main()
