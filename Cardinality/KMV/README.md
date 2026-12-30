# KMV and theta sketches (cardinality estimation)

Manim Community Edition video (~12 min) with EN / ES / ZH-Hans subtitles.
Follows the HyperLogLog video (`../HLL/`), and uses the same story: 40 visitors,
25 on Monday, 25 on Tuesday, 10 on both days.

## Chapters

0. Intro: how many people came on both days?
1. A little history: Broder (1997), Bar-Yossef et al. (2002), KMV (2007),
   DataSketches (2015), theta sketches (2016)
2. The idea: hashes on a line from 0 to 1, and how far the smallest ones reach
3. KMV, step by step: six visitors, k = 4
4. From hashes to a count: (k - 1) / U_k, error about 1/√k, memory
5. Overlaps and differences: the kept hashes are a sample; comparison with HyperLogLog
6. Theta: a threshold instead of a fixed k; the rules for combining sketches
7. The rest of the family: bigger clean-ups, tuple sketches, KMV with counters
8. Pros and cons
9. Where it shines
10. When not to use it
11. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the twelve scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. Asserts at the top check the numbers
  spoken in the narration.
- `sketch.py`: small reference KMV / theta implementation that computes the
  values shown on screen. The hash salt was chosen to give a clear example, so
  its estimates are closer than k = 8 usually gives; the narration says so.
- `simulate.py`: the simulation behind the HyperLogLog comparison in chapter 5.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `HashLine` and `chip` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60, 3 scenes at a time
    uv run python build.py -j 1       # one scene at a time (least memory)
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S07Theta    # re-render one scene, then re-assemble

Outputs in `build/`:

- `kmv_sketches.mp4`: the video (upload with the .srt files)
- `kmv_sketches.mkv`: the video with three embedded subtitle tracks
- `subtitles/kmv_sketches.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Broder, "On the Resemblance and Containment of Documents" (1997).
- Bar-Yossef, Jayram, Kumar, Sivakumar & Trevisan, "Counting Distinct Elements in a
  Data Stream" (RANDOM 2002).
- Beyer, Haas, Reinwald, Sismanis & Gemulla, "On Synopses for Distinct-Value Estimation
  Under Multiset Operations" (SIGMOD 2007),
  https://www.uni-mannheim.de/media/Einrichtungen/dws/Files_People/Profs/rgemulla/publications/beyer07distinct.pdf
  The name KMV, the unbiased estimate (k - 1) / U_k, set operations, and counters for deletions.
- Dasgupta, Lang, Rhodes & Thaler, "A Framework for Estimating Stream Expression
  Cardinalities" (ICDT 2016), https://arxiv.org/abs/1510.01455
- Apache DataSketches: accuracy of set operations (the example with four matching hashes
  and a 50% error), https://datasketches.apache.org/docs/Theta/ThetaSketchSetOpsAccuracy.html ;
  tuple sketches, https://datasketches.apache.org/docs/Tuple/TupleOverview.html
- DataSketches history (open source since November 2015),
  https://cwiki.apache.org/confluence/spaces/INCUBATOR/pages/109454581/DataSketchesProposal
- LinkedIn, Pinot and theta sketches, https://engineering.linkedin.com/blog/2021/pinot-and-theta-sketches
- Apache Druid, theta sketch module, https://druid.apache.org/docs/latest/development/extensions-core/datasketches-theta

Memory for a 1.6% error: KMV 4096 × 8 bytes = 32 KB. HyperLogLog needs (1.04 × 64)² ≈ 4,430
registers of 6 bits, about 3.2 KB.
