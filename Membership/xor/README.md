# Xor filters (membership series)

Manim Community Edition video (~14 min) with EN / ES / ZH-Hans subtitles.
Follows video 3 (`../cuckoofilter/`), which introduces cuckoo filters, and comes before
the Ribbon filter video (`../Rainbow/`).

## Chapters

0. Intro: one fingerprint, spread across three slots
1. A little history: peeling (1996), Bloomier (2004), Dietzfelbinger & Pagh (2008),
   the xor filter (2020), the binary fuse filter (2022)
2. The big idea: three slots that XOR to a fingerprint
3. Peeling: finding a slot for every item, and what happens when it gets stuck
4. Filling the table in reverse, and lookups: a hit, a miss, a false positive
5. How accurate, how small, how fast: ε = 2^-k, 1.23k bits per item, benchmarks
6. Variants: xor16, xor+, binary fuse (3 and 4 slots); Ribbon as a teaser
7. Pros and cons
8. Where these filters shine
9. When not to use one
10. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the eleven scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. The worked example (6 animals, 9 slots,
  4-bit fingerprints) is defined at the top and solved by a small real
  implementation, with asserts that check the numbers spoken in the narration.
  The binary fuse animation plays back a real peeling of 3,200 items.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `ThirdsTable` and `SlotGraph` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60, 3 scenes at a time
    uv run python build.py -j 1       # one scene at a time (least memory)
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S04Peeling    # re-render one scene, then re-assemble

Outputs in `build/`:

- `xor_filters.mp4`: the video (upload with the .srt files)
- `xor_filters.mkv`: the video with three embedded subtitle tracks
- `subtitles/xor_filters.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Graf & Lemire, "Xor Filters: Faster and Smaller Than Bloom and Cuckoo Filters"
  (2020), arXiv:1912.08258. 1.23 slots per item, 19% empty slots, xor+ (9.2 bits),
  and the benchmarks: 10 million keys, 25% found. Lookups 23 / 31 / 40 ns for
  Xor 8 / Cuckoo 12 / Bloom 12 (error rates 0.39% / 0.18% / 0.31%); building
  110 / 60 ns per key for Xor 8 / Bloom 12.
- Graf & Lemire, "Binary Fuse Filters: Fast and Smaller Than Xor Filters" (2022),
  arXiv:2201.01174. 13% and 8% overhead, construction more than twice as fast,
  ~30% longer lookups with 4 slots, "practically obsolete", the 10,000-key limit.
- Dietzfelbinger & Pagh, "Succinct Data Structures for Retrieval and Approximate
  Membership" (2008); Chazelle, Kilian, Rubinfeld & Tal, "The Bloomier Filter" (2004);
  Majewski, Wormald, Havas & Czech, "A Family of Perfect Hashing Methods" (1996).
- Databend blog, "Replace Bloom Filter with Xor Filter to Speed up Queries" (2022-11-23).
- FastFilter/xor_singleheader README (production users, including Pebble) and
  FastFilter/FilterPassword README (leaked passwords, up to 64 bytes per item to build).
