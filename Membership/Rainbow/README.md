# Ribbon filters (membership series)

Manim Community Edition video (~14 min) with EN / ES / ZH-Hans subtitles.
Follows video 3 (`../cuckoofilter/`), which introduces cuckoo filters.

The directory is named `Rainbow`, but the subject is the **Ribbon** filter
promised in videos 1 and 2.

## Chapters

0. Intro: a set as a system of equations
1. A little history: Bloomier (2004), Porat (2009), Dietzfelbinger & Walzer (2019),
   xor filters (2020), Dillinger & Walzer's Ribbon filter (2021)
2. The big idea: slots that XOR to a fingerprint, and why the matrix is a "ribbon"
3. Building the filter: on-the-fly Gaussian elimination, collisions, and a failed insert
4. Solving it, and asking questions: back substitution, lookups, a false positive
5. How accurate, how small: ε = 2^-r, overhead vs Bloom and xor, CPU cost
6. Variants: homogeneous Ribbon, balanced Ribbon, BuRR (bumped ribbon retrieval)
7. Pros and cons
8. Where Ribbon filters shine
9. When not to use one
10. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the eleven scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. The worked example (8 slots, a ribbon
  4 wide, 3-bit fingerprints) is defined at the top and solved by a small real
  implementation, with asserts that check the numbers spoken in the narration.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `EquationMatrix` and `SolutionTable` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S04Building   # re-render one scene, then re-assemble

Outputs in `build/`:

- `ribbon_filters.mp4`: the video (upload with the .srt files)
- `ribbon_filters.mkv`: the video with three embedded subtitle tracks
- `subtitles/ribbon_filters.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Dillinger & Walzer, "Ribbon filter: practically smaller than Bloom and Xor" (2021), arXiv:2103.02515.
  Overheads, homogeneous and balanced variants, and the 14 ns vs 42 ns lookup times
  (blocked Bloom vs standard Ribbon w=64, 10^6 keys, ~1% error rate).
- Dillinger, Hübschle-Schneider, Sanders & Walzer, "Fast Succinct Retrieval and
  Approximate Membership Using Ribbon" (SEA 2022), arXiv:2109.01892. BuRR.
- RocksDB wiki ("RocksDB Bloom Filter") and blog ("Ribbon Filter", 2021-12-29).
  ~30% space saving, 3-4x build CPU, ~230 vs ~75 bits per key of temporary memory,
  Bloom for early levels and Ribbon for later ones.
