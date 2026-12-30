# SimHash (similarity-preserving fingerprints)

Manim Community Edition video (~12 min) with EN / ES / ZH-Hans subtitles.
Second video of the Similarity category, after `../MinHash/`. It uses the same
two example sentences, which differ in one word (an angle of about 41 degrees).

## Chapters

0. Intro: an ordinary hash hides similarity, SimHash keeps it
1. A little history: Goemans & Williamson (1995), Charikar (2002), Google (2007)
2. A hash that keeps things close: Hamming distance
3. The fingerprint is a vote: +1/-1 votes, totals, signs, and what an edit changes
4. Why it works: arrows, random lines, angle / 180, and the error
5. Searching billions of pages: blocks and sorted copies
6. Improvements and relatives: weights, cross-polytope hashing, embeddings
7. SimHash or MinHash?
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
- `sketch.py`: small reference SimHash that computes the values shown on screen.
  The salt was chosen so that the 8-bit example has no ties and shows typical
  distances (2 of 8 bits for the similar pair, 4 of 8 for the unrelated one, and
  6 of 32 for the longer fingerprint, a bit below the 7.4 expected).
- `common.py`: shared styling, the `NarratedScene` base class, icons, `bit`, `bits` and `card`.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60, 3 scenes at a time
    uv run python build.py -j 1       # one scene at a time (least memory)
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S04Votes   # re-render one scene, then re-assemble

Outputs in `build/`:

- `simhash.mp4`: the video (upload with the .srt files)
- `simhash.mkv`: the video with three embedded subtitle tracks
- `subtitles/simhash.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Goemans & Williamson, "Improved Approximation Algorithms for Maximum Cut and
  Satisfiability Problems Using Semidefinite Programming" (J. ACM, 1995): random hyperplanes.
- Charikar, "Similarity Estimation Techniques from Rounding Algorithms" (STOC 2002),
  https://www.cs.princeton.edu/courses/archive/spr04/cos598B/bib/CharikarEstim.pdf
- Manku, Jain & Das Sarma, "Detecting Near-Duplicates for Web Crawling" (WWW 2007),
  https://research.google.com/pubs/archive/33026.pdf
  (8 billion 64-bit fingerprints = 64 GB, at most 3 different bits, weighted features,
  designs with 4 to 20 sorted tables; the 20-table one checks at most 8 entries per
  probe on average).
- Henzinger, "Finding Near-Duplicate Web Pages: A Large-Scale Evaluation of Algorithms"
  (SIGIR 2006), https://infoscience.epfl.ch/record/99373 (1.6 billion pages; precision 0.50
  for SimHash, 0.38 for Broder et al.'s shingling, 0.79 combined with 79% of the recall).
- Andoni, Indyk, Laarhoven, Razenshteyn & Schmidt, "Practical and Optimal LSH for Angular
  Distance" (NIPS 2015), https://arxiv.org/abs/1509.02897 (up to 10 times faster than
  hyperplane LSH).
- Hugging Face, "Binary and Scalar Embedding Quantization" (2024),
  https://huggingface.co/blog/embedding-quantization (32 times smaller, about 92.5% of
  retrieval performance without rescoring).
- Internet Archive, wayback-discover-diff,
  https://github.com/internetarchive/wayback-discover-diff

Chance that a bit differs: angle / 180. Typical error of the angle with n bits:
180 * sqrt(p(1 - p) / n), where p = angle / 180.
