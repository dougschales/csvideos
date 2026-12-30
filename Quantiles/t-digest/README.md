# The t-digest and its variants (quantile estimation)

Manim Community Edition video with EN / ES / ZH-Hans subtitles.
Same structure as the membership videos (`../../Membership/`).

## Chapters

0. Intro: why percentiles, and what they cost exactly
1. A little history: from Munro and Paterson (1980) to the t-digest (2013) and later sketches
2. The idea: group neighbors into clusters, small at the ends
3. How big can a cluster be? The scale function and δ
4. Building it, step by step: 20 response times, then 10 more
5. Asking for a percentile: interpolation (worked example)
6. Accuracy (simulation) and merging two servers
7. Variants: clustering, merging, k0 to k3, asymmetric curves
8. Rivals: DDSketch, KLL, ReqSketch, and a comparison
9. Pros and cons
10. Where it shines
11. When not to use it, then a recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the thirteen scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. Asserts at the top check the numbers
  spoken in the narration.
- `sketch.py`: small reference implementations that compute the values shown
  on screen, and the simulation behind the charts.
- `simulation.json`: saved simulation results (`uv run python sketch.py`
  regenerates them in about 20 seconds).
- `common.py`: shared styling, the `NarratedScene` base class, icons, and the
  `Cells` and `Strip` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py              # 1080p60, two scenes at a time, about 1 GB of memory each
    uv run python build.py -j 1         # least memory
    uv run python build.py -q l         # quick 480p preview
    uv run python build.py S05Build     # re-render one scene, then re-assemble

Outputs in `build/`:

- `t_digest.mp4`: the video (upload with the .srt files)
- `t_digest.mkv`: the video with three embedded subtitle tracks
- `subtitles/t_digest.{en,es,zh}.{srt,vtt}`

If a render is interrupted by force, a truncated clip can stay in manim's
cache. Delete `media/videos/scenes/<quality>/partial_movie_files/<Scene>` and
render that scene again.

## The simulation

Response times are drawn from a log-normal distribution (median 40 ms,
sigma 0.8), 1,000,000 per run, 10 runs. Errors are mean absolute errors.

- Accuracy chart: the merging t-digest with k1 and δ = 100 (about 54
  clusters) against equal clusters (k0, about 59). Error is counted in places
  in the sorted million. k2 is measured the same way.
- Two servers: 980,000 requests with median 40 ms and 20,000 with median
  1,000 ms.
- Rivals: error of the reported value at the 99.9th percentile. t-digest
  (k = 200), KLL (k = 200) and ReqSketch (k = 12, high-rank mode) are the
  Apache DataSketches versions at their default settings; DDSketch is a short
  implementation here with a 1% guarantee, its size counted as 8 bytes per
  bucket. KLL and ReqSketch use real coin flips, so they are averaged over 20
  tries per run, and change a little when the simulation is repeated.
- Stress test: values of either sign with exponents spread evenly from -300
  to 300, after the hard inputs of Cormode et al.

Other data, sizes or settings will give different numbers.

## Sources

- Dunning, Ertl: Computing Extremely Accurate Quantiles Using t-Digests (2019), https://arxiv.org/abs/1902.04023
- Dunning: The Size of a t-Digest (2019), https://arxiv.org/abs/1903.09921
- Reference implementation (first commit November 2013, MergingDigest March 2015): https://github.com/tdunning/t-digest
- Ross: Asymmetric scale functions for t-digests (2021), J. Statistical Computation and Simulation
- Cormode, Mishra, Ross, Veselý: Theory meets Practice at the Median (2021), https://arxiv.org/abs/2102.09299
- Masson, Rim, Lee: DDSketch (VLDB 2019), https://arxiv.org/abs/1908.10693
- Karnin, Lang, Liberty: Optimal Quantile Approximation in Streams (KLL, 2016), https://arxiv.org/abs/1603.05346
- Cormode, Karnin, Liberty, Thaler, Veselý: Relative Error Streaming Quantiles (ReqSketch, 2020), https://arxiv.org/abs/2004.01668
- Munro, Paterson (1980), Greenwald, Khanna (2001) and Shrivastava et al. (2004), as described in the t-digest paper
- Elasticsearch percentiles, https://www.elastic.co/docs/reference/aggregations/search-aggregations-metrics-percentile-aggregation
- PostgreSQL extension, https://github.com/tvondra/tdigest
- Redis, https://redis.io/docs/latest/commands/tdigest.quantile/
