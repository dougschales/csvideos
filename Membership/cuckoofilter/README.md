# Cuckoo filters (video 3 of the membership series)

Manim Community Edition video (~14 min) with EN / ES / ZH-Hans subtitles.
Follows video 2 (`../bloomfilter/`), which introduces Bloom filters.

## Chapters

0. Intro: Bloom filter recap and why it can't delete
1. A little history: the cuckoo bird, Pagh & Rodler's cuckoo hashing (2001),
   MemC3 (2013), Fan, Andersen, Kaminsky & Mitzenmacher (CoNEXT 2014), later filters
2. Cuckoo hashing: two slots per key, eviction chains, MaxKicks, load factor vs bucket size
3. From hash table to filter: fingerprints, buckets, partial-key cuckoo hashing (XOR trick)
4. Insert, lookup, delete: worked example with kick chains, a full filter,
   false positives, and why deleting a non-member causes false negatives
5. How accurate, how small: ε ≈ 2b/2^f, bits per item vs Bloom, semi-sorting
6. Pros and cons
7. Where cuckoo filters shine
8. When not to use one
9. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the ten scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. The worked example (8 buckets × 2 slots)
  is defined at the top, with asserts that check the numbers spoken in the narration.
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `BucketTable` helper.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S05Operations   # re-render one scene, then re-assemble

Outputs in `build/`:

- `cuckoo_filters.mp4`: the video (upload with the .srt files)
- `cuckoo_filters.mkv`: the video with three embedded subtitle tracks
- `subtitles/cuckoo_filters.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.
