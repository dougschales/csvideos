# Range filters (membership series)

Manim Community Edition video (~12 min) with EN / ES / ZH-Hans subtitles.
Assumes video 2 (`../bloomfilter/`, Bloom filters). It mentions quotient filters once, but
does not assume that the viewer has seen that video.

## Chapters

0. Intro: "is there anything between here and there?"
1. A little history: ARF (2013), the theoretical limit (2014), SuRF (2018),
   Rosetta (2020), Grafite (2024)
2. Why ranges are hard: hashing destroys order, and errors pile up
3. First idea: prefix Bloom filters
4. Rosetta: one Bloom filter for every prefix length
5. SuRF: a pruned trie
6. Grafite: folding the number line; errors depend only on memory and range length
7. More range filters: SNARF, Proteus, Memento filter, and a rough guide
8. Pros and cons
9. Where range filters help
10. When not to use one
11. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the twelve scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. The worked examples (4-bit numbers,
  five words, and a line of 64 numbers) are defined at the top, with asserts
  that check the answers given in the narration.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `KeyLine` and `BlockTree` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60, 3 scenes at a time
    uv run python build.py -j 1       # one scene at a time (least memory)
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S07Grafite    # re-render one scene, then re-assemble

Outputs in `build/`:

- `range_filters.mp4`: the video (upload with the .srt files)
- `range_filters.mkv`: the video with three embedded subtitle tracks
- `subtitles/range_filters.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Alexiou, Kossmann & Larson, "Adaptive Range Filters for Cold Data: Avoiding Trips
  to Siberia" (VLDB 2013).
- Goswami, Grønlund, Larsen & Pagh, "Approximate Range Emptiness in Constant Time and
  Optimal Space" (2014).
- Zhang et al., "SuRF: Practical Range Query Filtering with Fast Succinct Tries"
  (SIGMOD 2018). About 10 bits per trie node; closed-range queries in RocksDB up to
  5 times faster (100 GB time-series dataset).
- Luo et al., "Rosetta: A Robust Space-Time Optimized Range Filter for Key-Value
  Stores" (SIGMOD 2020).
- Costa, Ferragina & Vinciguerra, "Grafite: Taming Adversarial Queries with Optimal
  Range Filters" (SIGMOD 2024), arXiv:2311.15380. False positive rate at most
  length / 2^(bits per key - 2), and the weak spot of other filters near the keys.
- Vaidya et al., "SNARF: A Learning-Enhanced Range Filter" (VLDB 2022). Up to 50 times
  better false positive rate than SuRF and Rosetta.
- Knorr et al., "Proteus: A Self-Designing Range Filter" (SIGMOD 2022), arXiv:2207.01503.
- Eslami & Dayan, "Memento Filter" (SIGMOD 2024), arXiv:2408.05625.
- RocksDB wiki, "Prefix Seek" (prefix Bloom filters).
