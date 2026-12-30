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
C_NO = GREEN_C  # "definitely not" (always correct)
C_MAYBE = YELLOW_C  # "probably yes"
C_FP = RED_C  # false positive / danger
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
C_RANGE = "#ffb86b"  # queried ranges, and this video's theme colour
C_KEY = BLUE_C  # keys in the set
C_ROSETTA = "#ff7eb6"
C_SURF = TEAL_C
C_GRAFITE = PURPLE_A
C_BLOOM = PURPLE_B


def fp_label(fp: str, color=C_ITEM, font_size=24, width=0.95, height=0.38) -> VGroup:
    """A short bit string (fingerprint or table value) as a filled chip."""
    t = Text(fp, font=MONO, font_size=font_size, weight=BOLD)
    box = RoundedRectangle(corner_radius=0.08, width=width, height=height,
                           stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.35)
    t.move_to(box)
    return VGroup(box, t)


def bar_chart(title, data, unit="", scale=0.5, x0=-2.6, top=1.5, dy=1.05):
    """Horizontal bars from (name, value, colour, label). Returns (title text, list of (bar, name, label) groups)."""
    ttl = Text(title, font_size=32).to_edge(UP, buff=0.55)
    rows = []
    for k, (n, v, col, s) in enumerate(data):
        y = top - k * dy
        b = Rectangle(width=v * scale, height=0.62, stroke_width=0, fill_color=col, fill_opacity=0.85)
        b.move_to([x0, y, 0], aligned_edge=LEFT)
        rows.append(VGroup(b, Text(n, font_size=26).next_to([x0, y, 0], LEFT, buff=0.3),
                           Text(f"{s}{unit}", font_size=28, weight=BOLD, color=col).next_to(b, RIGHT, buff=0.2)))
    return ttl, rows


def grow_bar(row, run_time=0.9):
    return AnimationGroup(GrowFromEdge(row[0], LEFT), FadeIn(row[1:]), run_time=run_time)


class KeyLine(VGroup):
    """A number line from 0 to `top`, with helpers for keys (dots) and ranges (bands)."""

    def __init__(self, top=100, length=11.5, ticks=(), **kw):
        super().__init__(**kw)
        self.top, self.length = top, length
        self.line = Line(LEFT * length / 2, RIGHT * length / 2, color=C_DIM, stroke_width=4)
        self.marks = VGroup(*[Line(UP * 0.1, DOWN * 0.1, color=C_DIM, stroke_width=3).move_to(self.at(v)) for v in ticks])
        self.nums = VGroup(*[Text(str(v), font_size=20, color=C_DIM).next_to(self.at(v), DOWN, buff=0.42) for v in ticks])
        self.add(self.line, self.marks, self.nums)

    def at(self, v):
        a, b = self.line.get_start(), self.line.get_end()
        return a + (b - a) * v / self.top

    def key(self, v, color=C_KEY, radius=0.12):
        return Dot(self.at(v), color=color, radius=radius)

    def band(self, a, b, color=C_RANGE, height=0.6):
        """The range a to b."""
        w = self.at(b)[0] - self.at(a)[0]
        r = Rectangle(width=w, height=height, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.25)
        return r.move_to((self.at(a) + self.at(b)) / 2)


class BlockTree(VGroup):
    """The numbers 0 to 15 as a tree of blocks. Level k has one block per k-bit prefix."""

    def __init__(self, keys, levels=(1, 2, 3, 4), width=12.0, top=1.9, dy=0.78, **kw):
        super().__init__(**kw)
        self.keys, self.blocks = keys, {}
        for r, k in enumerate(levels):
            w = width / 2 ** k
            for p in range(2 ** k):
                name = format(p, f"0{k}b")
                full = self.holds(name)
                b = RoundedRectangle(corner_radius=0.06, width=w - 0.07, height=0.58, stroke_width=2,
                                     stroke_color=C_KEY if full else GREY_D, fill_color=C_KEY, fill_opacity=0.35 if full else 0.0)
                b.move_to([-width / 2 + (p + 0.5) * w, top - r * dy, 0])
                t = Text(name, font=MONO, font_size=20 if k < 4 else 17, color=WHITE if full else GREY_C).move_to(b)
                self.blocks[name] = VGroup(b, t)
        self.nums = VGroup(*[Text(str(v), font_size=20, color=C_KEY if v in keys else C_DIM,
                                  weight=BOLD if v in keys else NORMAL)
                             .move_to([-width / 2 + (v + 0.5) * width / 16, top - len(levels) * dy + 0.2, 0]) for v in range(16)])
        self.add(*self.blocks.values(), self.nums)

    def holds(self, prefix):
        return any(format(k, "04b").startswith(prefix) for k in self.keys)

    def level(self, k):
        return VGroup(*[b for n, b in self.blocks.items() if len(n) == k])

    def band(self, a, b, color=C_RANGE):
        g = VGroup(*[self.nums[v] for v in range(a, b + 1)])
        return RoundedRectangle(corner_radius=0.1, width=(b - a + 1) * 0.75 - 0.08, height=0.46, stroke_color=color,
                                stroke_width=4, fill_color=color, fill_opacity=0.2).move_to([g.get_x(), self.nums[0].get_y(), 0])
