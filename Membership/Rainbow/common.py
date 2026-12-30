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
C_RIBBON = "#ff7eb6"  # the ribbon / the incoming equation
C_CUCKOO = "#e0a040"  # cuckoo filter in comparisons
C_BLOOM = PURPLE_B  # Bloom filter in comparisons
C_XOR = GOLD_C  # xor filter in comparisons


def fp_label(fp: str, color=C_ITEM, font_size=24, width=0.95, height=0.38) -> VGroup:
    """A short bit string (fingerprint or table value) as a filled chip."""
    t = Text(fp, font=MONO, font_size=font_size, weight=BOLD)
    box = RoundedRectangle(corner_radius=0.08, width=width, height=height,
                           stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.35)
    t.move_to(box)
    return VGroup(box, t)


def ribbon_wave(width=9.0, height=0.55, color=C_RIBBON, waves=1.5) -> VGroup:
    """A waving ribbon band, used as decoration."""
    top = FunctionGraph(lambda x: 0.28 * np.sin(waves * TAU * x / width), x_range=[-width / 2, width / 2])
    pts = [top.point_from_proportion(p) for p in np.linspace(0, 1, 80)]
    band = Polygon(*pts, *[p + DOWN * height for p in reversed(pts)], stroke_color=color, stroke_width=3,
                   fill_color=color, fill_opacity=0.45)
    return band


class EquationMatrix(VGroup):
    """An m x m grid of coefficients plus a column of fingerprints.

    The grid draws only the empty frame. Equations are separate mobjects made
    with `equation(v, b)`, where `v` is an m-bit integer whose leftmost bit is
    slot 0 and `b` is the fingerprint. `at_row` / `incoming` place them.
    """

    def __init__(self, m=8, w=4, r=3, cell=0.44, **kw):
        super().__init__(**kw)
        self.m, self.w, self.r, self.cell = m, w, r, cell
        self.cells = VGroup(*[
            Square(cell, stroke_color=GREY_D, stroke_width=1).move_to(self._pos(i, j))
            for i in range(m) for j in range(m)])
        self.rhs = VGroup(*[
            Rectangle(width=1.05, height=cell, stroke_color=GREY_D, stroke_width=1).move_to(self._rhs(i))
            for i in range(m)])
        self.eq = Text("=", font_size=30, color=C_DIM).move_to(
            (self._pos(3.5, m - 0.5) + self._rhs(3.5) + LEFT * 0.525) / 2)
        self.col_idx = VGroup(*[Text(str(j), font_size=18, color=C_DIM).move_to(self._pos(-0.75, j)) for j in range(m)])
        self.row_idx = VGroup(*[Text(str(i), font_size=18, color=C_DIM).move_to(self._pos(i, -0.8)) for i in range(m)])
        self.add(self.cells, self.rhs, self.eq, self.col_idx, self.row_idx)

    def _pos(self, i, j):
        return np.array([j * self.cell, -i * self.cell, 0.0])

    def _rhs(self, i):
        return self._pos(i, self.m) + RIGHT * 0.95

    def origin(self):
        return self.cells[0].get_center()

    def equation(self, v, b, color=C_ITEM, row=-1.75):
        """Equation drawn at `row` (default: the incoming position above the grid)."""
        parts = VGroup()
        lead = self.m - v.bit_length() if v else self.m
        for j in range(lead, min(lead + self.w, self.m)):
            on = v >> (self.m - 1 - j) & 1
            sq = Square(self.cell * 0.88, stroke_width=0, fill_color=color, fill_opacity=0.85 if on else 0.15)
            tx = Text(str(on), font=MONO, font_size=20, weight=BOLD, color=WHITE if on else C_DIM)
            parts.add(VGroup(sq, tx).move_to(self._pos(row, j)))
        chip = fp_label(format(b, f"0{self.r}b"), color).move_to(self._rhs(row))
        g = VGroup(parts, chip)
        return g.shift(self.origin())

    def drop(self, eq, row, frm=-1.75):
        """Animation moving an equation from grid row `frm` to `row`."""
        return eq.animate.shift(DOWN * self.cell * (row - frm))

    def row_box(self, i, color=C_FP):
        return SurroundingRectangle(VGroup(self.cells[i * self.m], self.rhs[i]), color=color, buff=0.03, stroke_width=4)


class SolutionTable(VGroup):
    """The finished filter: a horizontal strip of m slots holding r-bit values."""

    def __init__(self, values, r=3, cell_w=1.05, cell_h=0.66, color=C_FILTER, **kw):
        super().__init__(**kw)
        self.cells = VGroup(*[Rectangle(width=cell_w, height=cell_h, stroke_color=color, stroke_width=2,
                                        fill_color=color, fill_opacity=0.12) for _ in values]).arrange(RIGHT, buff=0)
        self.vals = VGroup(*[Text(format(v, f"0{r}b"), font=MONO, font_size=26, weight=BOLD).move_to(c)
                             for v, c in zip(values, self.cells)])
        self.idx = VGroup(*[Text(str(i), font_size=20, color=C_DIM).next_to(c, DOWN, buff=0.1)
                            for i, c in enumerate(self.cells)])
        self.add(self.cells, self.vals, self.idx)
