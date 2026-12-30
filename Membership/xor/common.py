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
C_XOR = GOLD_C  # this video's theme colour
C_FUSE = "#ff7eb6"  # binary fuse filter
C_CUCKOO = "#e0a040"  # cuckoo filter in comparisons
C_BLOOM = PURPLE_B  # Bloom filter in comparisons


def fp_label(fp: str, color=C_ITEM, font_size=24, width=0.95, height=0.38) -> VGroup:
    """A short bit string (fingerprint or table value) as a filled chip."""
    t = Text(fp, font=MONO, font_size=font_size, weight=BOLD)
    box = RoundedRectangle(corner_radius=0.08, width=width, height=height,
                           stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.35)
    t.move_to(box)
    return VGroup(box, t)


def xor_sign(radius=0.6, color=C_XOR, stroke_width=8) -> VGroup:
    """The XOR symbol, a circled plus, used as decoration."""
    return VGroup(Circle(radius=radius, stroke_color=color, stroke_width=stroke_width),
                  Line(LEFT * radius, RIGHT * radius, stroke_color=color, stroke_width=stroke_width),
                  Line(DOWN * radius, UP * radius, stroke_color=color, stroke_width=stroke_width))


class ThirdsTable(VGroup):
    """The filter's table: a strip of slots split into three equal parts.

    `values` may be None (empty slots) or a list of integers. `set_value`
    returns the new text for a slot; the caller animates it.
    """

    def __init__(self, values=None, slots=9, bits=4, cell_w=0.86, cell_h=0.62, gap=0.28, color=C_FILTER, **kw):
        super().__init__(**kw)
        self.bits = bits
        third = slots // 3
        self.cells = VGroup(*[
            Rectangle(width=cell_w, height=cell_h, stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.12)
            .move_to(RIGHT * (i * cell_w + (i // third) * gap)) for i in range(slots)])
        self.idx = VGroup(*[Text(str(i), font_size=18, color=C_DIM).next_to(c, DOWN, buff=0.1)
                            for i, c in enumerate(self.cells)])
        self.vals = VGroup(*[self.value_text(i, v) for i, v in enumerate(values or [])])
        self.add(self.cells, self.idx, self.vals)
        self.center()

    def value_text(self, i, v, color=None):
        color = color or (GREY_C if v == 0 else WHITE)
        return Text(format(v, f"0{self.bits}b"), font=MONO, font_size=18, weight=BOLD, color=color).move_to(self.cells[i])

    def part(self, k):
        n = len(self.cells) // 3
        return self.cells[k * n:(k + 1) * n]


class SlotGraph(VGroup):
    """Items in a row above a table, joined by lines to the three slots each one uses."""

    def __init__(self, slots_of, colors, spacing=1.42, height=2.5, **kw):
        super().__init__(**kw)
        self.slots_of = slots_of
        self.table = ThirdsTable()
        x0 = -(len(slots_of) - 1) / 2 * spacing
        self.items = {n: pill(n, colors[n], font_size=26).move_to([x0 + k * spacing, height, 0])
                      for k, n in enumerate(slots_of)}
        self.lines = {n: VGroup(*[Line(self.items[n].get_bottom(), self.table.cells[s].get_top(),
                                       stroke_color=colors[n], stroke_width=3.5) for s in ss])
                      for n, ss in slots_of.items()}
        self.add(self.table, *self.lines.values(), *self.items.values())

    def count(self, slot, present):
        """How many of the items in `present` use this slot."""
        return sum(slot in self.slots_of[n] for n in present)

    def count_text(self, slot, present):
        c = self.count(slot, present)
        col = C_MAYBE if c == 1 else (GREY_D if c == 0 else WHITE)
        t = Text(str(c), font_size=30, weight=BOLD, color=col)
        return t.move_to(self.table.cells[slot].get_center() + DOWN * 0.98)
