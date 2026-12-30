"""Shared helpers for all scenes: styling, cue timing, and reusable visuals."""

import json
from contextlib import contextmanager
from pathlib import Path

from manim import *

from narration import CUES

FONT = "Noto Sans"
Text.set_default(font=FONT)
MarkupText.set_default(font=FONT)

BG = "#0f1420"
C_ITEM = BLUE_C
C_NO = GREEN_C  # good / correct
C_MAYBE = YELLOW_C  # highlight
C_FP = RED_C  # error / danger
C_DIM = GREY_B
C_FILTER = TEAL_C

TIMINGS_DIR = Path(__file__).parent / "build" / "timings"

# Keep content above this y so subtitles at the bottom don't cover it.
SAFE_BOTTOM = -2.6


class NarratedScene(Scene):
    """A scene whose timeline is organised around narration cues.

    Usage:
        with self.say("intro_1"):
            self.play(...)

    The block is padded with a wait so it lasts at least the cue's minimum
    duration. The actual start/end of every cue is written to
    build/timings/<SceneName>.json, which build.py turns into subtitles.
    """

    def setup(self):
        self.camera.background_color = BG
        self._cue_log = []

    @contextmanager
    def say(self, key: str):
        cue = CUES[key]
        start = self.time
        yield
        elapsed = self.time - start
        if elapsed < cue.duration:
            self.wait(cue.duration - elapsed)
        self._cue_log.append({"key": key, "start": start, "end": self.time})

    def section_title(self, number: int, title: str, hold: float = 1.5):
        """Brief full-screen chapter card (no subtitle)."""
        num = Text(f"{number:02d}", font_size=40, color=C_FILTER, weight=BOLD)
        name = Text(title, font_size=56, weight=BOLD)
        bar = Line(LEFT * 2, RIGHT * 2, color=C_FILTER, stroke_width=4)
        card = VGroup(num, name, bar).arrange(DOWN, buff=0.35)
        self.play(FadeIn(num, shift=UP * 0.3), Write(name), GrowFromCenter(bar), run_time=1.2)
        self.wait(hold)
        self.play(FadeOut(card), run_time=0.6)

    def header(self, text: str) -> Text:
        """Small title pinned to the top edge."""
        h = Text(text, font_size=34, color=C_DIM).to_edge(UP, buff=0.35)
        return h

    def clear_all(self, run_time=0.6):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)

    def tear_down(self):
        TIMINGS_DIR.mkdir(parents=True, exist_ok=True)
        out = TIMINGS_DIR / f"{type(self).__name__}.json"
        out.write_text(json.dumps({"duration": self.time, "cues": self._cue_log}, indent=1))


# --------------------------------------------------------------- visuals

def pill(text: str, color=C_ITEM, font_size=26, fill_opacity=0.18) -> VGroup:
    """A rounded label box."""
    t = Text(text, font_size=font_size)
    box = RoundedRectangle(
        corner_radius=0.15,
        width=t.width + 0.4,
        height=t.height + 0.3,
        stroke_color=color,
        fill_color=color,
        fill_opacity=fill_opacity,
    )
    t.move_to(box)
    return VGroup(box, t)


def labeled_box(title: str, subtitle: str | None = None, color=C_FILTER,
                width=3.0, height=1.6, font_size=30) -> VGroup:
    box = RoundedRectangle(corner_radius=0.2, width=width, height=height,
                           stroke_color=color, fill_color=color, fill_opacity=0.15)
    t = Text(title, font_size=font_size, weight=BOLD)
    parts = [t]
    if subtitle:
        parts.append(Text(subtitle, font_size=font_size * 0.65, color=C_DIM))
    label = VGroup(*parts).arrange(DOWN, buff=0.12).move_to(box)
    return VGroup(box, label)


def check_mark(color=C_NO, scale=1.0) -> VMobject:
    m = VMobject(stroke_color=color, stroke_width=8 * scale)
    m.set_points_as_corners([LEFT * 0.25, DOWN * 0.22 + LEFT * 0.05, UP * 0.3 + RIGHT * 0.3])
    return m.scale(scale)


def cross_mark(color=C_FP, scale=1.0) -> VGroup:
    a = Line(UL * 0.22, DR * 0.22, stroke_color=color, stroke_width=8 * scale)
    b = Line(UR * 0.22, DL * 0.22, stroke_color=color, stroke_width=8 * scale)
    return VGroup(a, b).scale(scale)


def database_icon(color=BLUE_D, label: str | None = None, scale=1.0) -> VGroup:
    """A simple cylinder."""
    w, h = 1.2, 1.4
    body = Rectangle(width=w, height=h, stroke_width=0, fill_color=color, fill_opacity=0.35)
    top = Ellipse(width=w, height=0.35, stroke_color=color, fill_color=color, fill_opacity=0.7)
    top.move_to(body.get_top())
    bottom = Ellipse(width=w, height=0.35, stroke_color=color, fill_color=color, fill_opacity=0.35)
    bottom.move_to(body.get_bottom())
    left = Line(body.get_corner(UL), body.get_corner(DL), stroke_color=color)
    right = Line(body.get_corner(UR), body.get_corner(DR), stroke_color=color)
    icon = VGroup(bottom, body, left, right, top)
    if label:
        icon.add(Text(label, font_size=22).next_to(icon, DOWN, buff=0.15))
    return icon.scale(scale)


def file_icon(color=BLUE_D, label: str | None = None, scale=1.0) -> VGroup:
    page = Polygon(
        [-0.4, -0.5, 0], [0.4, -0.5, 0], [0.4, 0.3, 0], [0.2, 0.5, 0], [-0.4, 0.5, 0],
        stroke_color=color, fill_color=color, fill_opacity=0.25,
    )
    lines = VGroup(*[
        Line([-0.25, y, 0], [0.25, y, 0], stroke_color=color, stroke_width=2)
        for y in (0.15, 0.0, -0.15, -0.3)
    ])
    icon = VGroup(page, lines)
    if label:
        icon.add(Text(label, font_size=18).next_to(page, DOWN, buff=0.1))
    return icon.scale(scale)


def person_icon(color=WHITE, scale=1.0) -> VGroup:
    head = Circle(radius=0.18, stroke_color=color, fill_color=color, fill_opacity=0.8)
    body = Arc(radius=0.32, start_angle=0, angle=PI, stroke_color=color,
               fill_color=color, fill_opacity=0.8)
    body.next_to(head, DOWN, buff=0.05)
    return VGroup(head, body).scale(scale)


def filter_icon(color=C_FILTER, scale=1.0, label="filter") -> VGroup:
    """A funnel with a label below it."""
    funnel = Polygon(
        [-0.6, 0.45, 0], [0.6, 0.45, 0], [0.15, -0.1, 0], [0.15, -0.45, 0],
        [-0.15, -0.45, 0], [-0.15, -0.1, 0],
        stroke_color=color, fill_color=color, fill_opacity=0.35,
    )
    g = VGroup(funnel)
    if label:
        g.add(Text(label, font_size=22, color=color).next_to(funnel, DOWN, buff=0.12))
    return g.scale(scale)


def travel(dot: Mobject, points, color, change_at: int = 1, run_time=1.6) -> Animation:
    """Move `dot` along a polyline; it takes `color` after reaching points[change_at]."""
    pts = [np.array(p) for p in points]
    seg = [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    switch = sum(seg[:change_at]) / total
    path = VMobject().set_points_as_corners(pts)

    def update(m, alpha):
        m.move_to(path.point_from_proportion(alpha))
        if alpha >= switch:
            m.set_color(color)

    return UpdateFromAlphaFunc(dot, update, run_time=run_time, rate_func=linear)


def bullet_row(text: str, good: bool, font_size=28) -> VGroup:
    mark = check_mark(scale=0.8) if good else cross_mark(scale=0.8)
    t = Text(text, font_size=font_size)
    return VGroup(mark, t).arrange(RIGHT, buff=0.3)


MONO = "Noto Sans Mono"
C_CM = "#e0a040"  # Count-Min, counters
C_CU = PURPLE_B  # conservative update
C_SALSA = "#58c4dd"  # SALSA
C_ELASTIC = GREEN_C  # Elastic Sketch
C_ROWS = [BLUE_C, PINK, TEAL_C]  # one color per hash function


class CounterGrid(VGroup):
    """A table of counters, one list per row. Values are changed with `set_value`."""

    def __init__(self, values, cell=0.8, font_size=30, color=C_CM, labels=True, gap=0.08, row_gap=0.25, **kw):
        super().__init__(**kw)
        self.font_size, self.color_on = font_size, color
        self.values = [list(r) for r in values]
        self.cells = VGroup(*[VGroup(*[Square(cell, stroke_color=C_DIM, stroke_width=2) for _ in r]).arrange(RIGHT, buff=gap)
                              for r in values]).arrange(DOWN, buff=row_gap)
        self.nums = VGroup(*[VGroup(*[self._num(r, c, v) for c, v in enumerate(row)]) for r, row in enumerate(values)])
        self.add(self.cells, self.nums)
        self.labels = VGroup()
        if labels:
            self.labels.add(*[Text(f"hash {r + 1}", font_size=24, color=C_ROWS[r % 3]).next_to(row, LEFT, buff=0.35)
                              for r, row in enumerate(self.cells)])
            self.add(self.labels)

    def _num(self, r, c, v):
        return Text(str(v), font=MONO, font_size=self.font_size, weight=BOLD,
                    color=self.color_on if v else GREY_D).move_to(self.cells[r][c])

    def set_value(self, r, c, v):
        """Animation replacing one counter."""
        self.values[r][c] = v
        return Transform(self.nums[r][c], self._num(r, c, v))

    def set_all(self, table):
        """Animations changing every counter that differs from `table`."""
        return [self.set_value(r, c, v) for r, row in enumerate(table) for c, v in enumerate(row)
                if self.values[r][c] != v]

    def mark(self, r, c, color=C_MAYBE, width=6):
        return self.cells[r][c].animate.set_stroke(color, width)

    def unmark(self, r, c):
        return self.cells[r][c].animate.set_stroke(C_DIM, 2)
