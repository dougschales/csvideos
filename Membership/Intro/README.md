# Membership estimation: an introduction (video)

Manim Community Edition video (~12 min) with EN / ES / ZH-Hans subtitles.

## Files

- `narration.py`: every subtitle cue in English, Spanish and Simplified Chinese.
  Each cue's minimum on-screen time is computed from its text length.
- `scenes.py`: the ten scenes (one per chapter). Visuals are timed with
  `with self.say("cue_id"): ...` blocks.
- `common.py`: shared styling, the `NarratedScene` base class, and icons.
- `build.py`: renders, concatenates, and writes the subtitles.

## Build

    uv sync
    uv run python build.py            # 1080p60
    uv run python build.py -q l       # quick 480p preview
    uv run python build.py S04How     # re-render one scene, then re-assemble

Outputs in `build/`:

- `membership_intro.mp4`: the video (upload with the .srt files)
- `membership_intro.mkv`: the video with three embedded subtitle tracks
- `subtitles/membership_intro.{en,es,zh}.{srt,vtt}`

Subtitle timestamps come from the actual render: each scene writes its cue
times to `build/timings/`, so editing an animation never desyncs subtitles.
