# MinHash (similarity estimation)

Manim Community Edition video (~10.5 min) with EN / ES / ZH-Hans subtitles.
First video of the Similarity category. It uses one example throughout: two
sentences that differ in one word and are exactly 60% similar.

## Chapters

0. Intro: is one article a copy of the other?
1. A little history: Broder (1997), Indyk & Motwani (1998), later variants
2. What does "similar" mean? Shingles and Jaccard similarity
3. Shuffle, and look at the first card: why the chance of a match is the similarity
4. The signature: ten hashes, the estimate, and its error
5. Searching millions of items: LSH, bands and buckets, the S-curve
6. Faster and smaller versions: one permutation hashing, b-bit MinHash, KMV, SimHash
7. Pros and cons
8. Where it shines
9. When not to use it
10. Recap

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the eleven scenes. Visuals are timed with
  `with self.say("cue_id"): ...` blocks. Asserts at the top check the numbers
  spoken in the narration.
- `sketch.py`: small reference MinHash that computes the values shown on screen.
  The salt was chosen so that the first shuffle gives a match and the second doesn't.
- `common.py`: shared styling, the `NarratedScene` base class, icons, `num` and `card`.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60, 3 scenes at a time
    uv run python build.py -j 1       # one scene at a time (least memory)
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S06LSH     # re-render one scene, then re-assemble

Outputs in `build/`:

- `minhash.mp4`: the video (upload with the .srt files)
- `minhash.mkv`: the video with three embedded subtitle tracks
- `subtitles/minhash.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.

Parallel renders can race on manim's shared LaTeX cache; `build.py` retries
any failed scene sequentially.

## Sources

- Broder, "On the Resemblance and Containment of Documents" (1997). 30 million documents,
  3.6 million clusters holding 12.3 million documents (5.3 million of them in clusters of
  identical documents), at 50% resemblance.
- Broder, Glassman, Manasse & Zweig, "Syntactic Clustering of the Web" (WWW6, 1997),
  https://archives.iw3c2.org/www6/proceedings/Technical/Paper205/Paper205.html
- Broder, Charikar, Frieze & Mitzenmacher, "Min-Wise Independent Permutations":
  use in the AltaVista index software.
- Indyk & Motwani, "Approximate Nearest Neighbors: Towards Removing the Curse of
  Dimensionality" (STOC 1998): locality-sensitive hashing.
- Charikar, "Similarity Estimation Techniques from Rounding Algorithms" (STOC 2002): SimHash.
- Li & König, "b-Bit Minwise Hashing" (WWW 2010), https://arxiv.org/abs/0910.3349
  (64 bits / 3 = 21.3 times less space when the resemblance is at least 0.5).
- Li, Owen & Zhang, "One Permutation Hashing" (2012), https://arxiv.org/abs/1208.1259
- Shrivastava & Li, "Improved Densification of One Permutation Hashing" (2014),
  https://arxiv.org/abs/1406.4784
- Brown et al., "Language Models are Few-Shot Learners" (GPT-3, 2020), appendix A,
  https://arxiv.org/abs/2005.14165
- Ondov et al., "Mash: fast genome and metagenome distance estimation using MinHash"
  (2016), https://doi.org/10.1186/s13059-016-0997-x
- Das, Datar, Garg & Rajaram, "Google News Personalization" (WWW 2007).

Typical error: sqrt(J(1 - J) / n), at most 0.5 / sqrt(n). LSH curve: 1 - (1 - s^5)^20.
