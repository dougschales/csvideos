# Count-Min sketch and newer variants (frequency estimation)

Manim Community Edition video (~14 min) with EN / ES / ZH-Hans subtitles.
Same structure as the membership videos (`../../Membership/`).

## Chapters

0. Intro: how often was each word searched?
1. A little history: Count Sketch and conservative update (2002), Count-Min (2004/2005), later designs
2. The idea: shared counters, collisions, why errors only go up
3. The sketch, step by step: 3 rows of 8 counters, 27 searches
4. How accurate is it? Width, depth, the εN guarantee, popular versus rare items
5. Merging, and finding the top items
6. Two classic variations: Count Sketch, conservative update (worked example)
7. Newer designs: Elastic Sketch (one bucket, worked example)
8. Newer designs: SALSA (counter merge, worked example), learned sketches, same-memory comparison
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
  on screen, and the simulation behind the scatter plot and comparison chart.
- `simulation.json`: saved simulation results (`uv run python sketch.py`
  regenerates them in about 10 seconds).
- `common.py`: shared styling, the `NarratedScene` base class, icons, and
  the `CounterGrid` helper.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py              # 1080p60, two scenes at a time, about 1 GB of memory each
    uv run python build.py -j 1         # least memory
    uv run python build.py -q l         # quick 480p preview
    uv run python build.py S09Salsa     # re-render one scene, then re-assemble

Outputs in `build/`:

- `count_min_sketch.mp4`: the video (upload with the .srt files)
- `count_min_sketch.mkv`: the video with three embedded subtitle tracks
- `subtitles/count_min_sketch.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

## The comparison chart

One synthetic stream: 1,000,000 events drawn from 100,000 items with Zipf
weights (exponent 1), of which 80,729 appear. Each design gets 64 KB. The
error is the mean absolute error over the items that appeared.

- Count-Min and conservative update: 4 rows of 32-bit counters.
- SALSA: 4 rows of 8-bit counters plus one merge bit each, merging by maximum.
- Elastic Sketch: the basic version, 25% heavy part with one owner per bucket
  and λ = 8, and a light part with one row of 8-bit counters that stop at 255.
  Those limited counters are why 51 items come out too low.

Other data, sizes or settings will give different numbers.

## Sources

- Cormode, Muthukrishnan: An Improved Data Stream Summary: The Count-Min Sketch and its Applications (LATIN 2004; J. Algorithms 55(1), 2005)
- Charikar, Chen, Farach-Colton: Finding Frequent Items in Data Streams (ICALP 2002)
- Estan, Varghese: New Directions in Traffic Measurement and Accounting (SIGCOMM 2002)
- Yang et al.: Elastic Sketch (SIGCOMM 2018), https://earl-project.github.io/papers/p561-yang.pdf
- Hsu, Indyk, Katabi, Vakilian: Learning-Based Frequency Estimation Algorithms (ICLR 2019), https://people.csail.mit.edu/cyhsu/learnedsketch/
- Ben Basat, Einziger, Mitzenmacher, Vargaftik: SALSA (2021), https://arxiv.org/abs/2102.12531
- Caffeine's 4-bit sketch: https://github.com/ben-manes/caffeine (FrequencySketch.java)
- Redis Count-Min sketch, https://redis.io/docs/latest/develop/data-types/probabilistic/count-min-sketch/
