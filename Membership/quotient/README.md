# Quotient filters (membership series)

Manim Community Edition video (~14 min) with EN / ES / ZH-Hans subtitles.
Assumes video 3 (`../cuckoofilter/`, cuckoo filters). It names xor and range filters, but
does not assume that the viewer has seen those videos.

## Chapters

0. Intro: what cuckoo filters can't do (grow, merge)
1. A little history: Knuth's exercise (1973), Cleary (1984), Pagh, Pagh & Rao (2005),
   "Don't Thrash" (2012)
2. Cut the fingerprint in two: quotient = slot, remainder = what is stored
3. Making room: inserting six animals, runs, and shifting
4. Three extra bits: occupied, continuation, shifted; clusters
5. Lookups and deletes: a hit, a miss, a false positive, and a safe and an unsafe delete
6. Growing and merging, and why this suits flash storage
7. How accurate, how big: ε ≲ 2^-r, clusters at 50 / 75 / 90% full, bits per item
8. Variants: counting quotient filter, vector quotient filter, InfiniFilter, maplets
9. Pros and cons
10. Where quotient filters shine
11. When not to use one
12. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the thirteen scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. The worked example (8 slots, 3-bit
  quotients, 4-bit remainders) is defined at the top, with asserts that check
  the claims made in the narration. The cluster picture is a real simulation.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `SlotTable` and `split_fp` helpers.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60, 3 scenes at a time
    uv run python build.py -j 1       # one scene at a time (least memory)
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S04Insert    # re-render one scene, then re-assemble

Outputs in `build/`:

- `quotient_filters.mp4`: the video (upload with the .srt files)
- `quotient_filters.mkv`: the video with three embedded subtitle tracks
- `subtitles/quotient_filters.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Bender et al., "Don't Thrash: How to Cache Your Hash on Flash" (VLDB 2012),
  arXiv:1208.0290. Structure, three metadata bits, 75% maximum load, resizing,
  merging, inserts 8.6-11 times faster than the fastest flash Bloom filter variant.
  It credits quotienting to Knuth (vol. 3, section 6.4, exercise 13) and the
  compact table to Cleary (1984).
- Pagh, Pagh & Rao, "An Optimal Bloom Filter Replacement" (SODA 2005).
- Pandey, Bender, Johnson & Patro, "A General-Purpose Counting Filter: Making Every
  Bit Count" (SIGMOD 2017). 2.125 metadata bits per slot, 95% load, counters.
- Pandey et al., "Vector Quotient Filters" (SIGMOD 2021). Inserts 10 times faster
  than a cuckoo filter at 90% load.
- Dayan, Bercea, Reviriego & Pagh, "InfiniFilter" (SIGMOD 2023).
- Pandey et al., "Squeakr" (Bioinformatics 2017): 1.5-4.3 times less memory.
- Conway et al., "SplinterDB" (USENIX ATC 2020) and "SplinterDB and Maplets"
  (SIGMOD 2023).

Bits per item at a 0.4% error rate are calculated: original (8 + 3) / 0.75 = 14.7,
counting (8 + 2.125) / 0.95 = 10.7, Bloom 8 × 1.44 = 11.5.
