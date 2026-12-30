# HyperLogLog and newer variants (cardinality estimation)

Manim Community Edition video (~12.5 min) with EN / ES / ZH-Hans subtitles.
Same structure as the membership videos (`../../Membership/`).

## Chapters

0. Intro: counting distinct visitors, exact vs approximate
1. A little history: Flajolet & Martin (1985), LogLog (2003), HyperLogLog (2007), later variants
2. The idea: coin flips, position of the first 1 bit, why one record is too noisy
3. HyperLogLog, step by step: worked example with 8 registers and 40 visitors
4. From registers to a count: harmonic mean, bias correction, error 1.04/√m, small counts
5. Merging sketches: element-wise maximum
6. Newer variants: HyperLogLog++, HyperLogLogLog, UltraLogLog (register worked example), ExaLogLog
7. Pros and cons
8. Where it shines
9. When not to use it
10. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the twelve scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. Asserts at the top check the numbers
  spoken in the narration.
- `sketch.py`: small reference HyperLogLog / UltraLogLog implementation that
  computes the values shown on screen.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `Bits` and `RegisterRow` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S08Ultra   # re-render one scene, then re-assemble

Outputs in `build/`:

- `hyperloglog.mp4`: the video (upload with the .srt files)
- `hyperloglog.mkv`: the video with three embedded subtitle tracks
- `subtitles/hyperloglog.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Flajolet, Fusy, Gandouet, Meunier: HyperLogLog (AofA 2007), https://algo.inria.fr/flajolet/Publications/FlFuGaMe07.pdf
- Heule, Nunkesser, Hall: HyperLogLog in Practice (EDBT 2013)
- Karppa, Pagh: HyperLogLogLog (KDD 2022), https://arxiv.org/abs/2205.11327
- Ertl: UltraLogLog (VLDB 2024), https://arxiv.org/abs/2308.16862
- Ertl: ExaLogLog (EDBT 2025), https://arxiv.org/abs/2402.13726
- Redis HyperLogLog, https://redis.io/docs/latest/develop/data-types/probabilistic/hyperloglogs/

The memory comparison uses the memory-variance products from Ertl's papers:
HLL 6.48, ULL 4.63 (maximum likelihood) or 4.94 (fast estimator), ELL 3.67.
