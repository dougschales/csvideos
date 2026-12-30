# Bloom filters (video 2 of the membership series)

Manim Community Edition video (~13 min) with EN / ES / ZH-Hans subtitles.
Follows video 1 (`../Intro/`), which introduces membership estimation in general.

## Chapters

1. A little history: Burton Bloom's 1970 paper, the hyphenation example,
   the Broder & Mitzenmacher "Bloom filter principle"
2. How it works: m bits, k hashes, insert / query, a false positive
3. Choosing hash functions: double hashing (Kirsch & Mitzenmacher)
4. The math of false positives: p ≈ (1 − e^(−kn/m))^k, optimal k
5. Sizing a Bloom filter: bits per item, worked examples, overfilling
6. Pros and cons, including why deletions break the filter
7. Variants: counting, scalable, blocked
8. Real-world uses: LSM databases, Chrome, Bitcoin BIP 37, web caches, …
9. When not to use one
10. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the eleven scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `BitArray` helper.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S05Math    # re-render one scene, then re-assemble

Outputs in `build/`:

- `bloom_filters.mp4`: the video (upload with the .srt files)
- `bloom_filters.mkv`: the video with three embedded subtitle tracks
- `subtitles/bloom_filters.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Note: `LaggedStartMap(GrowArrow, ...)` crashes in manim 0.21; use
`LaggedStart(*[GrowArrow(a) for a in arrows])` instead.
