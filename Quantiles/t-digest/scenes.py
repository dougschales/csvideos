"""The t-digest and its variants: history, how they work, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import math

import numpy as np
from manim import *

from common import *
from sketch import ARRIVAL, BATCH1, BATCH2, DELTA, k1, k1_inv, load_simulation, merge_pass, quantile, scale

# ---------------------------------------------------------------- example data
N = len(BATCH1)
M1, W1 = merge_pass(BATCH1, [1] * N, DELTA)
M2, W2 = merge_pass(np.concatenate([M1, BATCH2]), np.concatenate([W1, np.ones(len(BATCH2))]), DELTA)
EQUAL = [sum(BATCH1[i:i + 4]) / 4 for i in range(0, N, 4)]
EDGES = [k1_inv(-DELTA / 4 + i, DELTA) for i in range(6)]  # q at whole steps of k
SIM = load_simulation()
RANK = {k: dict(zip(SIM["qs"], [round(v * 1e6) for v in vs])) for k, vs in SIM["rank_error"].items()}  # places per million
VALUE = {k: v[2] * 100 for k, v in SIM["value_error"].items()}  # percent, 99.9th percentile
SRV = SIM["servers"]

# Sanity checks for the numbers spoken in the narration.
assert N == 20 and sorted(ARRIVAL) == BATCH1 and BATCH1[9:11] == [35, 36]
assert sum(BATCH1) / N == 89 and sum(v < 89 for v in BATCH1) == 17
assert EQUAL[-1] == 315
assert list(M1) == [12, 18, 31, 50, 120, 900] and list(W1) == [1, 4, 6, 5, 3, 1]
assert len(M2) == 6 and sum(W2) == 30 and M2[-1] == 1400
assert [round(100 * (b - a), 1) for a, b in zip(EDGES, EDGES[1:])] == [9.5, 25.0, 30.9, 25.0, 9.5]
assert round(quantile(M1, W1, 0.5, 12, 900)) == 38 and quantile(M1, W1, 1.0, 12, 900) == 900
assert SIM["delta"] == 100 and SIM["n"] == 1_000_000 and SIM["runs"] == 10
assert round(RANK["equal"][0.99], -2) == 3700 and RANK["k1"][0.99] == 425 and round(RANK["k1"][0.5], -2) == 300
assert RANK["equal"][0.5] < RANK["k1"][0.5] and abs(SIM["clusters"]["equal"] - SIM["clusters"]["k1"]) < 6
assert (round(RANK["k1"][0.999], -1), RANK["k2"][0.999], round(RANK["k2"][0.5], -2)) == (370, 35, 5100)
assert round((SRV["p99_a"] + SRV["p99_b"]) / 2, -2) == 1700 and round(SRV["p99_true"], -1) == 1000 and round(SRV["p99_merged"], -1) == 1010
assert 20 < VALUE["kll"] < 30 and [round(VALUE[k], 1) for k in ("tdigest", "ddsketch", "req")] == [0.8, 0.6, 0.2]
assert max(v[0] for v in SIM["value_error"].values()) < 0.02 and SIM["bytes"]["req"] == max(SIM["bytes"].values())
assert round(SIM["hard_rank_error"][4], 2) == 0.40


def bar_group(vals, colors, x, base, unit, labels, w=0.7):
    g = VGroup()
    for i, (v, c, l) in enumerate(zip(vals, colors, labels)):
        r = Rectangle(width=w, height=max(0.03, v * unit), stroke_width=0, fill_color=c, fill_opacity=0.85)
        r.move_to([x + (i - (len(vals) - 1) / 2) * (w + 0.1), base, 0], aligned_edge=DOWN)
        g.add(VGroup(r, Text(l, font_size=18).next_to(r, UP, buff=0.08)))
    return g


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("t-digest", font_size=84, weight=BOLD)
        sub = Text("Percentiles of endless data in a few kilobytes", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        VGroup(title, sub).move_to(UP * 1.5)
        st = Strip([1, 3, 6, 10, 13, 10, 6, 3, 1], width=9, counts=False).next_to(sub, DOWN, buff=0.7)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(LaggedStart(*[GrowFromCenter(b) for b in st.boxes], lag_ratio=0.12), run_time=1.4)
        self.wait(1.2)
        self.play(FadeOut(VGroup(title, sub, st)))

        # A smooth skewed curve standing for the distribution of waiting times.
        ax = Axes(x_range=[0, 10, 1], y_range=[0, 0.42, 0.1], x_length=11, y_length=3.6, tips=False,
                  axis_config={"color": C_DIM, "include_ticks": False}).move_to(UP * 0.6)

        def pdf(x):
            return 0.0 if x < 0.02 else math.exp(-(math.log(x / 2.2)) ** 2 / (2 * 0.55 ** 2)) / (x * 0.55 * math.sqrt(2 * math.pi))
        curve = ax.plot(pdf, x_range=[0.02, 10, 0.02], color=C_ITEM, stroke_width=5)
        xl = Text("waiting time →", font_size=24, color=C_DIM).next_to(ax, DOWN, buff=0.15).align_to(ax, RIGHT)
        yl = Text("requests", font_size=24, color=C_DIM).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        with self.say("intro_1"):
            self.play(Create(ax), FadeIn(xl), FadeIn(yl), run_time=0.8)
            self.play(Create(curve), run_time=1.6)
            mean = 2.2 * math.exp(0.55 ** 2 / 2)
            ml = DashedLine(ax.c2p(mean, 0), ax.c2p(mean, 0.36), color=C_MAYBE)
            mt = Text("average", font_size=26, color=C_MAYBE).next_to(ml, RIGHT, buff=0.15).align_to(ml, UP)
            self.play(Create(ml), FadeIn(mt))
        with self.say("intro_2"):
            p99 = 2.2 * math.exp(0.55 * 2.326)
            tail = ax.get_area(curve, x_range=[p99, 10], color=C_FP, opacity=0.8)
            pl = DashedLine(ax.c2p(p99, 0), ax.c2p(p99, 0.2), color=C_FP)
            pt = Text("99th percentile: 900 ms", font_size=26, color=C_FP).next_to(pl, UP, buff=0.12)
            pr = Text("1 in 100 is slower", font_size=24, color=C_FP).next_to(pl, RIGHT, buff=0.15).align_to(pl, UP)
            self.play(Create(pl), FadeIn(pt))
            self.play(FadeIn(tail), FadeIn(pr))

        with self.say("intro_3"):
            self.clear_all(0.4)
            ex = Text("exact: keep every value", font_size=30, color=C_FP).move_to(UP * 2.4 + LEFT * 3.3)
            big = Rectangle(width=4.4, height=3.2, stroke_color=C_FP, fill_color=C_FP, fill_opacity=0.25).next_to(ex, DOWN, buff=0.35)
            bl = Text("8 GB", font_size=52, weight=BOLD).move_to(big)
            bn = Text("1,000,000,000 × 8 bytes", font_size=22, color=C_DIM).next_to(bl, DOWN, buff=0.2)
            self.play(FadeIn(ex))
            self.play(GrowFromEdge(big, DOWN), run_time=1.2)
            self.play(FadeIn(bl), FadeIn(bn))
        with self.say("intro_4"):
            hl = Text("t-digest", font_size=30, color=C_TD).move_to(UP * 2.4 + RIGHT * 3.4)
            dot = Square(0.06, stroke_width=0, fill_color=C_TD, fill_opacity=1).move_to([3.4, big.get_y() + 0.5, 0])
            ring = Circle(0.3, color=C_TD, stroke_width=3).move_to(dot)
            ns = Text("(not to scale: really far smaller)", font_size=18, color=C_DIM).next_to(ring, UP, buff=0.2)
            kb = Text("1.6 KB", font_size=52, weight=BOLD).next_to(ring, DOWN, buff=0.3)
            er = Text("sharpest at the extremes", font_size=22, color=C_DIM).next_to(kb, DOWN, buff=0.25)
            self.play(FadeIn(hl), FadeIn(dot), Create(ring), FadeIn(ns))
            self.play(FadeIn(kb), FadeIn(er))

        with self.say("intro_5"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "How accurate it is, and how to merge", "Variants and rivals",
                      "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(f"{i + 1}", font_size=28, color=C_TD, weight=BOLD),
                                   Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                            for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def paper(self, year, name, authors, venue, color=C_TD):
        y = Text(year, font_size=72, weight=BOLD, color=color)
        n = VGroup(*[Text(s, font_size=36, weight=BOLD) for s in name.split("\n")]).arrange(DOWN, buff=0.15)
        a = Text(authors, font_size=26, color=C_DIM)
        v = Text(venue, font_size=20, color=C_DIM)
        return VGroup(y, n, a, v).arrange(DOWN, buff=0.35).move_to(UP * 0.5)

    def construct(self):
        self.section_title(1, "A little history")
        cards = [self.paper("1980", "Selection and Sorting\nwith Limited Storage", "Ian Munro, Mike Paterson",
                            "Theoretical Computer Science", C_FP),
                 self.paper("2001", "Space-Efficient Online Computation\nof Quantile Summaries", "Michael Greenwald, Sanjeev Khanna",
                            "ACM SIGMOD 2001", C_FILTER),
                 self.paper("2004", "Medians and Beyond:\nNew Aggregation Techniques for Sensor Networks",
                            "Nisheeth Shrivastava and others", "SenSys 2004 · the q-digest", C_K),
                 self.paper("2013", "t-digest", "Ted Dunning, later with Otmar Ertl",
                            "open source · paper: Computing Extremely Accurate Quantiles Using t-Digests (2019)")]
        prev = None
        for i, c in enumerate(cards):
            with self.say(f"hist_{i + 1}"):
                if prev is None:
                    self.play(FadeIn(c[0], scale=1.3))
                    self.play(FadeIn(c[1:], shift=UP * 0.2))
                else:
                    self.play(FadeOut(prev, shift=LEFT), FadeIn(c, shift=LEFT))
                    if i == 3:
                        self.play(Indicate(c[0], color=C_MAYBE))
                prev = c
        with self.say("hist_5"):
            self.clear_all(0.4)
            a = Strip([1] * 10, width=9, counts=False, color=C_K).move_to(UP * 1.6)
            b = Strip([1, 3, 6, 10, 13, 10, 6, 3, 1], width=9, counts=False).move_to(DOWN * 0.7)
            la = Text("earlier: the same everywhere", font_size=26, color=C_K).next_to(a, UP, buff=0.2)
            lb = Text("t-digest: finer at the ends", font_size=26, color=C_TD).next_to(b, UP, buff=0.2)
            self.play(FadeIn(a), FadeIn(la))
            self.play(TransformFromCopy(a.boxes, b.boxes), FadeIn(lb), run_time=1.4)
        with self.say("hist_6"):
            self.clear_all(0.4)
            line = Line(LEFT * 6.2, RIGHT * 6.2, color=C_DIM, stroke_width=3).move_to(UP * 0.1)
            ev = [("2001", "Greenwald–Khanna", C_FILTER), ("2004", "q-digest", C_K), ("2013", "t-digest", C_TD),
                  ("2016", "KLL", C_KLL), ("2019", "DDSketch", C_DD), ("2020", "ReqSketch", C_REQ)]
            marks = VGroup()
            for k, (y, n, col) in enumerate(ev):
                d = Dot(line.point_from_proportion((k + 0.5) / len(ev)), color=col, radius=0.09)
                up = k % 2 == 0
                lab = VGroup(Text(y, font_size=24, color=col), Text(n, font_size=24, color=col))
                lab.arrange(DOWN if up else UP, buff=0.08).next_to(d, UP if up else DOWN, buff=0.3)
                marks.add(VGroup(d, lab))
            self.play(Create(line))
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in marks], lag_ratio=0.3, run_time=2.5))
            self.play(*[Indicate(marks[k], color=ev[k][2]) for k in (3, 4, 5)])
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The idea: group the neighbors")
        cells = Cells(ARRIVAL).move_to(UP * 1.2)
        slots = [c.get_center() for c in cells]
        by_value = {v: cells[i] for i, v in enumerate(ARRIVAL)}
        srt = [by_value[v] for v in BATCH1]
        left = slots[0][0] - 0.3

        with self.say("id_1"):
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in cells], lag_ratio=0.06), run_time=1.8)
            self.wait(1.2)
            self.play(*[c.animate.move_to(slots[i]) for i, c in enumerate(srt)], run_time=2)
        with self.say("id_2"):
            mid = Line([left + 6.0, 1.8, 0], [left + 6.0, 0.6, 0], color=C_MAYBE, stroke_width=6)
            ml = Text("median: 35.5", font_size=30, color=C_MAYBE).next_to(mid, DOWN, buff=0.15)
            self.play(LaggedStart(*[Indicate(c, color=C_MAYBE, scale_factor=1.15) for c in srt[:10]], lag_ratio=0.15), run_time=2)
            self.play(Create(mid), FadeIn(ml))
        with self.say("id_3"):
            x = left + 17 * 0.6
            av = Line([x, 1.8, 0], [x, 0.6, 0], color=C_FP, stroke_width=6)
            al = Text("average: 89", font_size=30, color=C_FP).next_to(av, DOWN, buff=0.15)
            self.play(Create(av), FadeIn(al))
            self.play(Indicate(srt[-1], color=C_FP, scale_factor=1.4))
            br = BraceBetweenPoints([left, 1.6, 0], [x - 0.05, 1.6, 0], direction=UP, color=C_DIM)
            bt = Text("17 of 20 were faster", font_size=26, color=C_DIM).next_to(br, UP, buff=0.1)
            self.play(GrowFromCenter(br), FadeIn(bt))
        with self.say("id_4"):
            self.play(*[FadeOut(m) for m in (mid, ml, av, al, br, bt)], run_time=0.4)
            grp = VGroup(*srt[1:5])
            rect = SurroundingRectangle(grp, color=C_TD, buff=0.06, corner_radius=0.1)
            self.play(Create(rect))
            box = labeled_box("mean 18", "count 4", C_TD, 2.6, 1.3, 32).move_to(DOWN * 0.9 + LEFT * 3.9)
            self.play(TransformFromCopy(grp, box), run_time=1.2)
            c = MathTex(r"\frac{14+17+20+21}{4} = 18", font_size=40, color=C_DIM).next_to(box, RIGHT, buff=0.7)
            self.play(Write(c))
        eq = Strip([4] * 5, EQUAL).move_to([left + 6.0, -0.9, 0])
        with self.say("id_5"):
            self.play(FadeOut(rect), FadeOut(box), FadeOut(c), run_time=0.4)
            self.play(LaggedStart(*[TransformFromCopy(VGroup(*srt[4 * i:4 * i + 4]), eq.cluster(i)) for i in range(5)], lag_ratio=0.3), run_time=2.4)
        with self.say("id_6"):
            self.play(*[c[0].animate.set_stroke(C_FP, 4) for c in srt[-4:]], eq.boxes[4].animate.set_stroke(C_FP).set_fill(C_FP, 0.3),
                      eq.means[4].animate.set_color(C_FP))
            t = VGroup(Text("900 is gone", font_size=30, color=C_FP), cross_mark()).arrange(RIGHT, buff=0.3).next_to(eq, DOWN, buff=0.4).align_to(eq, RIGHT)
            self.play(FadeIn(t))
        with self.say("id_7"):
            self.clear_all(0.4)
            ln = Line(LEFT * 6, RIGHT * 6, color=C_DIM, stroke_width=3).move_to(UP * 0.4)

            def px(v):
                return -6 + 12 * math.log(v / 10) / math.log(100)
            ticks = VGroup(*[VGroup(Line(UP * 0.1, DOWN * 0.1, color=C_DIM), Text(f"{v:,} ms", font_size=22, color=C_DIM).shift(DOWN * 0.75))
                             .shift([px(v), 0.4, 0]) for v in (10, 30, 100, 300, 1000)])
            dots = VGroup(*[Dot([px(v), 0.4, 0], radius=0.11, color=C_ITEM) for v in BATCH1])
            self.play(Create(ln), FadeIn(ticks), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.6) for d in dots], lag_ratio=0.06), run_time=1.4)
            e1 = Ellipse(width=4.6, height=0.9, color=C_NO).move_to([(px(20) + px(60)) / 2, 0.4, 0])
            t1 = Text("crowded: safe to group", font_size=26, color=C_NO).next_to(e1, UP, buff=0.2)
            e2 = Circle(0.35, color=C_FP).move_to(dots[-1])
            t2 = Text("alone: keep it", font_size=26, color=C_FP).next_to(e2, UP, buff=0.2)
            self.play(Create(e1), FadeIn(t1))
            self.play(Create(e2), FadeIn(t2))
        with self.say("id_8"):
            self.clear_all(0.4)
            st = Strip(W1, M1).move_to(UP * 0.5)
            self.play(LaggedStart(*[GrowFromCenter(st.cluster(i)) for i in (2, 3, 1, 4, 0, 5)], lag_ratio=0.2), run_time=2)
            a = Text("tiny", font_size=28, color=C_NO).next_to(st.boxes[0], DOWN, buff=0.4)
            b = Text("tiny", font_size=28, color=C_NO).next_to(st.boxes[5], DOWN, buff=0.4)
            c = Text("big", font_size=28, color=C_TD).next_to(VGroup(st.boxes[2], st.boxes[3]), DOWN, buff=0.4)
            self.play(FadeIn(a), FadeIn(b), FadeIn(c))
        self.clear_all()


# ======================================================================
class S04Scale(NarratedScene):
    def construct(self):
        self.section_title(3, "How big can a cluster be?")
        ax = Axes(x_range=[0, 1, 0.5], y_range=[-2.5, 2.5, 1], x_length=7.6, y_length=4.4, tips=False,
                  axis_config={"color": C_DIM, "include_ticks": False}, x_axis_config={"include_ticks": False})
        ax.move_to(LEFT * 2.2 + UP * 0.9)
        # Move the horizontal axis to the bottom, where the slices will land.
        base = ax.c2p(0, -2.5)
        ax.x_axis.shift(UP * (base[1] - ax.x_axis.get_y()))
        curve = ax.plot(lambda q: k1(q, DELTA), x_range=[0, 1, 0.002], color=C_K, stroke_width=6, use_smoothing=False)
        kl = Text("k", font_size=30, color=C_K).next_to(ax.c2p(0, 2.5), LEFT, buff=0.2)
        ql = Text("q", font_size=30, color=C_ITEM).next_to(ax.c2p(1, -2.5), RIGHT, buff=0.2)
        ends = VGroup(Text("0", font_size=22, color=C_DIM).next_to(ax.c2p(0, -2.5), DOWN, buff=0.12),
                      Text("1", font_size=22, color=C_DIM).next_to(ax.c2p(1, -2.5), DOWN, buff=0.12))

        with self.say("sc_1"):
            self.play(Create(ax), run_time=0.7)
            self.play(Create(curve), run_time=1.5)
            cap = Text("scale function", font_size=30, color=C_K).move_to(RIGHT * 4.6 + UP * 2.6)
            self.play(FadeIn(cap))
        with self.say("sc_2"):
            self.play(FadeIn(ql), FadeIn(ends), FadeIn(kl))
            tr = ValueTracker(0.02)

            def probe():
                q = tr.get_value()
                p = ax.c2p(q, k1(q, DELTA))
                return VGroup(DashedLine(ax.c2p(q, -2.5), p, color=C_ITEM), DashedLine(p, ax.c2p(0, k1(q, DELTA)), color=C_K), Dot(p, color=C_MAYBE))
            pr = always_redraw(probe)
            self.add(pr)
            self.play(tr.animate.set_value(0.98), run_time=4)
            self.play(tr.animate.set_value(0.5), run_time=1)
        self.remove(pr)
        with self.say("sc_3"):
            f = MathTex(r"k(q_{\text{right}}) - k(q_{\text{left}}) \le 1", font_size=40).move_to(RIGHT * 4.6 + UP * 1.7)
            t = VGroup(Text("one cluster,", font_size=26, color=C_DIM), Text("at most one step of k", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.1).next_to(f, DOWN, buff=0.3)
            self.play(Write(f))
            self.play(FadeIn(t))
        cols = [C_NO, C_TD, C_ITEM, C_TD, C_NO]
        slices = VGroup()
        with self.say("sc_4"):
            for i in range(5):
                qa, qb = EDGES[i], EDGES[i + 1]
                k_a, k_b = -2.5 + i, -1.5 + i
                step = Line(ax.c2p(0, k_a), ax.c2p(0, k_b), color=cols[i], stroke_width=12)
                pa, pb = ax.c2p(qa, k_a), ax.c2p(qb, k_b)
                h = VGroup(DashedLine(ax.c2p(0, k_b), pb, color=C_DIM, stroke_width=2), DashedLine(pb, ax.c2p(qb, -2.5), color=C_DIM, stroke_width=2))
                s = Rectangle(width=pb[0] - pa[0] - 0.05, height=0.34, stroke_width=0, fill_color=cols[i], fill_opacity=0.8)
                s.move_to([(pa[0] + pb[0]) / 2, base[1] + 0.2, 0])
                self.play(FadeIn(step), Create(h), FadeIn(s), run_time=1.0)
                slices.add(s)
        with self.say("sc_5"):
            pc = VGroup(*[Text(f"{100 * (EDGES[i + 1] - EDGES[i]):.1f}%".replace("30.9", "31").replace(".0", ""), font_size=22, color=cols[i])
                          .next_to(slices[i], DOWN, buff=0.45) for i in range(5)])
            self.play(FadeOut(ends), LaggedStart(*[FadeIn(p, shift=DOWN * 0.1) for p in pc], lag_ratio=0.2))
            self.play(Indicate(slices[2], color=C_ITEM), Indicate(pc[2], color=C_ITEM))
            self.play(*[Indicate(m, color=C_NO, scale_factor=1.4) for m in (slices[0], slices[4], pc[0], pc[4])])
        with self.say("sc_6"):
            self.clear_all(0.4)
            rows = VGroup()
            for d, y in ((10, 2.0), (20, 0.4), (50, -1.2)):
                e = [k1_inv(-d / 4 + i, d) for i in range(d // 2 + 1)]
                st = Strip(np.diff(e), width=9.4, counts=False).move_to([1.2, y, 0])
                rows.add(VGroup(Text(f"δ = {d}", font_size=32, color=C_K).move_to([-5.3, y, 0]), st))
            for r in rows:
                self.play(FadeIn(r[0]), LaggedStart(*[GrowFromCenter(b) for b in r[1].boxes], lag_ratio=0.03), run_time=1.6)
        with self.say("sc_7"):
            self.play(FadeOut(rows), run_time=0.4)
            r = VGroup(Text("δ = 100", font_size=40, color=C_K), Text("at most 100 clusters × 16 bytes", font_size=34),
                       Text("= 1.6 KB", font_size=60, weight=BOLD, color=C_MAYBE)).arrange(DOWN, buff=0.45).move_to(UP * 0.9)
            s = Text("(an 8-byte mean and an 8-byte count each)", font_size=24, color=C_DIM).next_to(r, DOWN, buff=0.4)
            self.play(FadeIn(r[0]))
            self.play(FadeIn(r[1], shift=UP * 0.2))
            self.play(FadeIn(r[2], scale=1.2), FadeIn(s))
        self.clear_all()


# ======================================================================
class S05Build(NarratedScene):
    def construct(self):
        self.section_title(4, "Building it, step by step")
        cells = Cells(ARRIVAL).move_to(UP * 2.0)
        slots = [c.get_center() for c in cells]
        srt = [cells[ARRIVAL.index(v)] for v in BATCH1]
        frame = Rectangle(width=12.2, height=0.85, stroke_color=C_DIM).move_to(cells)
        lab = Text("buffer", font_size=26, color=C_DIM).next_to(frame, UP, buff=0.15).align_to(frame, LEFT)
        with self.say("bd_1"):
            self.play(Create(frame), FadeIn(lab), run_time=0.6)
            for i, c in enumerate(cells):
                self.play(FadeIn(c, shift=DOWN * 0.5), run_time=0.45 if i < 3 else 0.15)
        with self.say("bd_2"):
            self.play(*[c.animate.move_to(slots[i]) for i, c in enumerate(srt)], run_time=1.8)
            self.play(Transform(lab, Text("buffer, sorted", font_size=26, color=C_DIM).move_to(lab, aligned_edge=LEFT)), run_time=0.5)

        st = Strip(W1, M1).move_to([0, -1.15, 0])
        st.shift(RIGHT * (cells.get_center()[0] - st.boxes.get_center()[0]) + DOWN * (st.boxes.get_y() + 1.15))
        x0 = slots[0][0] - 0.3
        info = Text("", font_size=26)
        start = 0

        def take(i, rt):
            """Show the limit for cluster i, then drop its values into place."""
            nonlocal start, info
            w = int(W1[i])
            lim = k1_inv(k1(start / N, DELTA) + 1, DELTA) * N
            room = lim - start
            a, b = x0 + 0.6 * start, x0 + 0.6 * lim
            bar = Rectangle(width=b - a, height=0.16, stroke_width=0, fill_color=C_K, fill_opacity=0.9).move_to([(a + b) / 2, 1.38, 0])
            txt = Text(f"room for {room:.1f} → takes {w}", font_size=26, color=C_K).move_to([0, -2.1, 0])
            self.play(GrowFromEdge(bar, LEFT), FadeIn(txt), run_time=0.7 * rt)
            grp = VGroup(*srt[start:start + w])
            self.play(*[c[0].animate.set_stroke(C_TD, 4) for c in grp], run_time=0.4 * rt)
            self.play(TransformFromCopy(grp, st.cluster(i)), run_time=1.0 * rt)
            self.wait(0.8 * rt)
            self.play(FadeOut(bar), FadeOut(txt), run_time=0.3)
            start += w
        with self.say("bd_3"):
            self.wait(1.5)
            take(0, 1.6)
        with self.say("bd_4"):
            take(1, 1.4)
        with self.say("bd_5"):
            for i in (2, 3, 4, 5):
                take(i, 0.8)
        with self.say("bd_6"):
            br = Text("6 clusters", font_size=32, color=C_TD).next_to(st, DOWN, buff=0.35)
            self.play(FadeIn(br))
            self.play(Indicate(st.cluster(5), color=C_NO, scale_factor=1.3), Indicate(srt[-1], color=C_NO, scale_factor=1.3))

        # ---- second batch: old clusters and new values as equal chips
        def chip(v, w, col):
            r = Rectangle(width=0.68, height=0.6, stroke_color=col, stroke_width=2, fill_color=col, fill_opacity=0.2)
            g = VGroup(r, Text(fmt(v), font_size=20).move_to(r))
            if w > 1:
                g.add(Text(f"×{fmt(w)}", font_size=18, color=col).next_to(r, DOWN, buff=0.08))
            return g
        with self.say("bd_7"):
            self.clear_all(0.4)
            items = [(m, w, C_TD) for m, w in zip(M1, W1)] + [(v, 1, C_ITEM) for v in BATCH2]
            chips = [chip(*t) for t in items]
            xs = [-5.8 + 0.77 * i for i in range(16)]

            def place(c, x, y):
                return c.shift([x - c[0].get_x(), y - c[0].get_y(), 0])
            for c, x in zip(chips, xs):
                place(c, x, 2.1)
            l1 = Text("old clusters", font_size=24, color=C_TD).move_to([xs[2] + 0.38, 2.75, 0])
            l2 = Text("new values", font_size=24, color=C_ITEM).move_to([xs[10] + 0.38, 2.75, 0])
            self.play(*[FadeIn(c) for c in chips[:6]], FadeIn(l1), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.3) for c in chips[6:]], lag_ratio=0.1), FadeIn(l2), run_time=1.2)
            order = sorted(range(16), key=lambda i: items[i][0])
            self.play(*[chips[i].animate.shift([xs[p] - chips[i][0].get_x(), 0, 0]) for p, i in enumerate(order)], FadeOut(l1), FadeOut(l2), run_time=1.8)
            st2 = Strip(W2, M2).move_to(DOWN * 0.9)
            p = 0
            for k, w in enumerate(W2):
                q, acc = p, 0
                while acc < w:
                    acc += items[order[q]][1]
                    q += 1
                self.play(TransformFromCopy(VGroup(*[chips[i] for i in order[p:q]]), st2.cluster(k)), run_time=0.55)
                p = q
        with self.say("bd_8"):
            t = Text("30 values, 6 clusters", font_size=32, color=C_TD).next_to(st2, DOWN, buff=0.4)
            self.play(FadeIn(t))
            self.play(LaggedStart(*[Indicate(c, color=C_MAYBE, scale_factor=1.2) for c in st2.counts], lag_ratio=0.15))
        self.clear_all()


# ======================================================================
class S06Query(NarratedScene):
    def construct(self):
        self.section_title(5, "Asking for a percentile")
        st = Strip(W1, M1, width=11, height=0.6).move_to(UP * 2.35 + RIGHT * 0.4)
        x0, u = st.boxes.get_left()[0] - 0.03, st.unit

        with self.say("q_1"):
            self.play(LaggedStart(*[FadeIn(st.cluster(i), shift=UP * 0.2) for i in range(6)], lag_ratio=0.15))
            q = Text("median?", font_size=44, color=C_MAYBE, weight=BOLD).move_to(DOWN * 0.2)
            self.play(Write(q))
        y0, uy = -2.1, 2.9 / 60  # chart: position across, milliseconds up

        def pt(pos, ms):
            return np.array([x0 + pos * u, y0 + ms * uy, 0])
        with self.say("q_2"):
            self.play(FadeOut(q), run_time=0.3)
            cum = VGroup()
            for i, c in enumerate(np.cumsum(W1)[:3]):
                e = Line([x0 + c * u, 2.0, 0], [x0 + c * u, 1.75, 0], color=C_FILTER, stroke_width=4)
                t = Text(f"{c:.0f}", font_size=24, color=C_FILTER).next_to(e, DOWN, buff=0.08)
                cum.add(VGroup(e, t))
                self.play(Indicate(st.cluster(i), color=C_FILTER, scale_factor=1.05), FadeIn(cum[-1]), run_time=0.9)
            pos10 = Line([x0 + 10 * u, 2.72, 0], [x0 + 10 * u, 1.75, 0], color=C_MAYBE, stroke_width=6)
            p10 = Text("10", font_size=26, color=C_MAYBE, weight=BOLD).next_to(pos10, DOWN, buff=0.08)
            self.play(Create(pos10), FadeIn(p10))
        with self.say("q_3"):
            ax = VGroup(Line(pt(0, 0), pt(20, 0), color=C_DIM), Line(pt(0, 0), pt(0, 62), color=C_DIM))
            tk = VGroup(*[Text(f"{v} ms", font_size=20, color=C_DIM).next_to(pt(0, v), LEFT, buff=0.12) for v in (20, 40, 60)])
            tx = Text("position", font_size=20, color=C_DIM).next_to(pt(20, 0), DOWN, buff=0.1).align_to(pt(20, 0), RIGHT)
            self.play(Create(ax), FadeIn(tk), FadeIn(tx), run_time=0.8)
            cs = [(0.5, 12), (3, 18), (8, 31), (13.5, 50)]
            dots = VGroup(*[Dot(pt(*c), color=C_TD, radius=0.1) for c in cs])
            for i, d in enumerate(dots):
                self.play(TransformFromCopy(st.boxes[i], d), run_time=0.6)
            labs = VGroup(*[VGroup(Text(a, font_size=22, color=C_TD), Text(b, font_size=20, color=C_DIM)).arrange(DOWN, buff=0.06)
                            for a, b in (("31 ms", "position 8"), ("50 ms", "position 13.5"))])
            labs[0].next_to(dots[2], DOWN, buff=0.15).shift(RIGHT * 0.5)
            labs[1].next_to(dots[3], DOWN, buff=0.15).shift(RIGHT * 0.9)
            self.play(FadeIn(labs))
        with self.say("q_4"):
            segs = VGroup(*[Line(pt(*a), pt(*b), color=C_TD, stroke_width=4) for a, b in zip(cs, cs[1:])],
                          Line(pt(13.5, 50), pt(13.5 + 4 * 10 / 70, 60), color=C_TD, stroke_width=4))
            self.play(Create(segs), run_time=1)
            v = quantile(M1, W1, 0.5, 12, 900)
            up = DashedLine(pos10.get_end() + DOWN * 0.5, pt(10, v), color=C_MAYBE)
            hz = DashedLine(pt(10, v), pt(0, v), color=C_MAYBE)
            res = Text("≈ 38 ms", font_size=34, color=C_MAYBE, weight=BOLD).next_to(pt(1.2, v), UP, buff=0.12).shift(RIGHT * 0.5)
            self.play(Create(up))
            self.play(Create(hz), FadeIn(Dot(pt(10, v), color=C_MAYBE, radius=0.12)), FadeIn(res))
            tv = Text("true: 35.5", font_size=26, color=C_DIM).next_to(res, RIGHT, buff=0.4)
            self.play(FadeIn(tv))
        with self.say("q_5"):
            ar = Arrow([st.boxes[5].get_x(), 0.7, 0], [st.boxes[5].get_x(), 1.95, 0], color=C_NO, buff=0.05)
            mx = VGroup(Text("maximum", font_size=26, color=C_NO), Text("900, exact", font_size=28, color=C_NO, weight=BOLD)).arrange(DOWN, buff=0.1)
            mx.next_to(ar, DOWN, buff=0.1).shift(LEFT * 0.35)
            self.play(Indicate(st.cluster(5), color=C_NO, scale_factor=1.3), GrowArrow(ar), FadeIn(mx))
        with self.say("q_6"):
            self.clear_all(0.4)
            a = VGroup(pill("50%", C_MAYBE, 40), Text("→", font_size=44), pill("38 ms", C_TD, 40)).arrange(RIGHT, buff=0.5).move_to(UP * 1.4)
            b = VGroup(pill("50 ms", C_TD, 40), Text("→", font_size=44), pill("about 68% faster", C_MAYBE, 40)).arrange(RIGHT, buff=0.5).move_to(DOWN * 0.7)
            la = Text("percentile to time", font_size=24, color=C_DIM).next_to(a, UP, buff=0.2)
            lb = Text("time to percentile (13.5 of 20)", font_size=24, color=C_DIM).next_to(b, UP, buff=0.2)
            self.play(FadeIn(a), FadeIn(la))
            self.play(FadeIn(b, shift=UP * 0.2), FadeIn(lb))
        self.clear_all()


# ======================================================================
class S07Accuracy(NarratedScene):
    def construct(self):
        self.section_title(6, "Accuracy and merging")
        qs = [0.01, 0.1, 0.5, 0.9, 0.99]
        base, unit = -1.9, 3.5 / 3800
        xs = [-4.8 + 2.4 * i for i in range(5)]
        ttl = Text("How far off? Places in a sorted million", font_size=30, weight=BOLD).move_to(UP * 3.1)
        axis = Line([-6.2, base, 0], [6.2, base, 0], color=C_DIM)
        names = VGroup(*[Text(n, font_size=22, color=C_DIM).move_to([x, base - 0.3, 0])
                         for n, x in zip(("1%", "10%", "median", "90%", "99%"), xs)])
        leg = VGroup(*[VGroup(Square(0.25, stroke_width=0, fill_color=c, fill_opacity=0.85), Text(t, font_size=24)).arrange(RIGHT, buff=0.15)
                       for t, c in (("equal clusters", C_K), ("t-digest", C_TD))]).arrange(RIGHT, buff=0.7).move_to(UP * 2.45)
        eq, td = VGroup(), VGroup()
        for q, x in zip(qs, xs):
            g = bar_group([RANK["equal"][q], RANK["k1"][q]], [C_K, C_TD], x, base, unit, [f"{RANK['equal'][q]:,}", f"{RANK['k1'][q]:,}"])
            eq.add(g[0])
            td.add(g[1])
        with self.say("ac_1"):
            self.play(FadeIn(ttl), Create(axis), FadeIn(names))
            self.play(FadeIn(leg))
        with self.say("ac_2"):
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in eq], lag_ratio=0.2), run_time=1.8)
            self.play(Indicate(eq[4], color=C_FP, scale_factor=1.1))
        with self.say("ac_3"):
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in td], lag_ratio=0.2), run_time=1.8)
            self.play(Indicate(td[4], color=C_NO, scale_factor=1.2), Indicate(td[0], color=C_NO, scale_factor=1.2))
        with self.say("ac_4"):
            self.play(Create(SurroundingRectangle(VGroup(eq[2], td[2], names[2]), color=C_MAYBE, buff=0.12, corner_radius=0.1)))

        # ---- merging
        sa = Strip([10, 25, 30, 25, 10], width=4.6, height=0.6, counts=False, color=C_ITEM).move_to(UP * 1.2 + LEFT * 3.4)
        sb = Strip([10, 25, 30, 25, 10], width=4.6, height=0.6, counts=False, color=C_KLL).move_to(UP * 1.2 + RIGHT * 3.4)
        with self.say("mg_1"):
            self.clear_all(0.4)
            la = VGroup(Text("fast server", font_size=30, color=C_ITEM, weight=BOLD), Text("980,000 requests", font_size=24, color=C_DIM)).arrange(DOWN, buff=0.1).next_to(sa, UP, buff=0.3)
            lb = VGroup(Text("slow server", font_size=30, color=C_KLL, weight=BOLD), Text("20,000 requests", font_size=24, color=C_DIM)).arrange(DOWN, buff=0.1).next_to(sb, UP, buff=0.3)
            self.play(FadeIn(la), FadeIn(sa))
            nt = Text("box widths are an illustration", font_size=20, color=C_DIM).move_to(UP * 3.5)
            self.play(FadeIn(lb), FadeIn(sb), FadeIn(nt))
        with self.say("mg_2"):
            pa = Text(f"99th percentile: {round(SRV['p99_a']):,} ms", font_size=24).next_to(sa, DOWN, buff=0.25)
            pb = Text(f"99th percentile: {round(SRV['p99_b']):,} ms", font_size=24).next_to(sb, DOWN, buff=0.25)
            self.play(FadeIn(pa), FadeIn(pb))
            av = VGroup(Text(f"average of the two: {round((SRV['p99_a'] + SRV['p99_b']) / 2):,} ms", font_size=30, color=C_FP), cross_mark()).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.8)
            tr = Text(f"true: {round(SRV['p99_true']):,} ms", font_size=30, color=C_NO).next_to(av, DOWN, buff=0.35)
            self.play(FadeIn(av))
            self.play(FadeIn(tr))
        with self.say("mg_3"):
            self.play(FadeOut(VGroup(pa, pb, av, tr)), run_time=0.4)
            seq = [(sa.boxes[i], i) for i in range(5)] + [(sb.boxes[i], i + 2.5) for i in range(5)]
            seq = [b.copy() for b, _ in sorted(seq, key=lambda t: t[1])]
            tot = sum(b.width + 0.06 for b in seq)
            x, anims = -tot / 2, []
            for b in seq:
                anims.append(b.animate.move_to([x + b.width / 2 + 0.03, -0.3, 0]))
                x += b.width + 0.06
            self.add(*seq)
            self.play(*anims, run_time=2)
            mg = Strip([10, 25, 30, 25, 10], width=tot, height=0.6, counts=False).move_to(DOWN * 1.5)
            ar = Arrow([0, -0.65, 0], [0, -1.15, 0], buff=0, color=C_DIM, max_tip_length_to_length_ratio=0.4)
            self.play(GrowArrow(ar), TransformFromCopy(VGroup(*seq), mg.boxes), run_time=1.5)
        with self.say("mg_4"):
            r = VGroup(Text(f"merged digest: {round(SRV['p99_merged']):,} ms", font_size=30, color=C_TD, weight=BOLD),
                       Text(f"true: {round(SRV['p99_true']):,} ms", font_size=30, color=C_NO)).arrange(RIGHT, buff=0.9).next_to(mg, DOWN, buff=0.25)
            self.play(FadeIn(r, shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S08Variants(NarratedScene):
    def construct(self):
        self.section_title(7, "Variants of the t-digest")
        with self.say("va_1"):
            q = VGroup(pill("how to build clusters", C_TD, 36), pill("which scale function", C_K, 36)).arrange(RIGHT, buff=0.8).move_to(UP * 0.5)
            self.play(FadeIn(q[0], shift=UP * 0.2))
            self.play(FadeIn(q[1], shift=UP * 0.2))

        with self.say("va_2"):
            self.clear_all(0.4)
            t = Text("Clustering version", font_size=36, weight=BOLD, color=C_TD).move_to(UP * 2.8)
            ln = Line(LEFT * 6, RIGHT * 6, color=C_DIM).move_to(DOWN * 0.6)
            cl = VGroup(*[Circle(r, color=C_TD, fill_color=C_TD, fill_opacity=0.3).move_to([x, -0.6, 0])
                          for x, r in ((-5.2, 0.16), (-3.6, 0.4), (-1.0, 0.7), (1.9, 0.6), (4.0, 0.35), (5.6, 0.16))])
            self.play(FadeIn(t), Create(ln), FadeIn(cl), run_time=0.8)
            for x, k in ((-0.4, 2), (3.4, 4), (-4.0, 1)):
                d = Dot([x, 1.9, 0], radius=0.12, color=C_ITEM)
                self.play(FadeIn(d), run_time=0.3)
                self.play(d.animate.move_to(cl[k]), run_time=0.8, rate_func=rush_into)
                self.play(cl[k].animate.scale(1.12), FadeOut(d), run_time=0.4)
        with self.say("va_3"):
            self.clear_all(0.4)
            t = Text("Merging version (2015)", font_size=36, weight=BOLD, color=C_TD).move_to(UP * 2.8)
            bx = VGroup(*[labeled_box(a, b, c, 3.2, 1.7, 36) for a, b, c in
                          (("buffer", "collect new values", C_ITEM), ("sort", "with old clusters", C_FILTER), ("sweep", "merge neighbors", C_TD))]).arrange(RIGHT, buff=1.0).move_to(UP * 0.5)
            ar = VGroup(*[Arrow(bx[i].get_right(), bx[i + 1].get_left(), buff=0.1, color=C_DIM) for i in range(2)])
            self.play(FadeIn(t), FadeIn(bx[0]))
            for i in range(2):
                self.play(GrowArrow(ar[i]), FadeIn(bx[i + 1]))
            ok = VGroup(bullet_row("usually faster", True, 28), bullet_row("fixed memory", True, 28)).arrange(RIGHT, buff=1.0).move_to(DOWN * 1.5)
            self.play(FadeIn(ok))
        with self.say("va_4"):
            self.clear_all(0.4)
            ax = Axes(x_range=[0, 1, 1], y_range=[-1, 1, 1], x_length=6.6, y_length=4.4, tips=False,
                      axis_config={"color": C_DIM, "include_ticks": False}).move_to(LEFT * 2 + UP * 0.6)
            ax.x_axis.shift(UP * (ax.c2p(0, -1)[1] - ax.x_axis.get_y()))
            self.play(Create(ax), run_time=0.6)
            cap = Text("shapes only, drawn at the same height", font_size=20, color=C_DIM).next_to(ax, DOWN, buff=0.15)
            self.add(cap)
            specs = [("k0", "equal clusters", C_DIM), ("k1", "the one we used", C_TD), ("k2", "steeper at the ends", C_K), ("k3", "steeper still", C_FP)]
            leg = VGroup()
            for i, (n, d, c) in enumerate(specs):
                k, _ = scale(n, 100, 1_000_000)
                lo, hi = k(0.0005), k(0.9995)
                cv = ax.plot(lambda q: 2 * (k(q) - lo) / (hi - lo) - 1, x_range=[0.0005, 0.9995, 0.001], color=c, stroke_width=5, use_smoothing=False)
                l = VGroup(Text(n, font_size=34, weight=BOLD, color=c), Text(d, font_size=24)).arrange(RIGHT, buff=0.3).move_to([4.2, 2.1 - 0.9 * i, 0]).align_to([2.5, 0, 0], LEFT)
                leg.add(l)
                self.play(Create(cv), FadeIn(l), run_time=1.1)

        def change(name, a, b, good):
            c = C_NO if good else C_FP
            return VGroup(Text(name, font_size=30, color=C_DIM),
                          VGroup(Text(f"{a:,}", font_size=48), Text("→", font_size=40, color=C_DIM), Text(f"{b:,}", font_size=56, weight=BOLD, color=c),
                                 check_mark() if good else cross_mark()).arrange(RIGHT, buff=0.4)).arrange(DOWN, buff=0.2)
        a = change("99.9th percentile", RANK["k1"][0.999], RANK["k2"][0.999], True).move_to(UP * 1.1)
        b = change("median", RANK["k1"][0.5], RANK["k2"][0.5], False).move_to(DOWN * 1.1)
        with self.say("va_5"):
            self.clear_all(0.4)
            t = Text("From k1 to k2: places off, in a million", font_size=32, weight=BOLD).move_to(UP * 2.8)
            self.play(FadeIn(t))
            self.play(FadeIn(a, shift=UP * 0.2))
        with self.say("va_6"):
            self.play(FadeIn(b, shift=UP * 0.2))
        with self.say("va_7"):
            self.clear_all(0.4)
            s1 = Strip([1, 3, 6, 10, 13, 10, 6, 3, 1], width=10, counts=False).move_to(UP * 1.6)
            s2 = Strip([15, 13, 10, 7, 4, 2.5, 1.5, 1], width=10, counts=False, color=C_K).move_to(DOWN * 0.7)
            l1 = Text("symmetric: both ends fine", font_size=26, color=C_TD).next_to(s1, UP, buff=0.2)
            l2 = Text("asymmetric: only the slow end fine", font_size=26, color=C_K).next_to(s2, UP, buff=0.2)
            lo = Text("← fast", font_size=22, color=C_DIM).next_to(s2, DOWN, buff=0.2).align_to(s2, LEFT)
            hi = Text("slow →", font_size=22, color=C_DIM).next_to(s2, DOWN, buff=0.2).align_to(s2, RIGHT)
            self.play(FadeIn(s1), FadeIn(l1))
            self.play(TransformFromCopy(s1.boxes, s2.boxes), FadeIn(l2), FadeIn(lo), FadeIn(hi), run_time=1.4)
        self.clear_all()


# ======================================================================
class S09Rivals(NarratedScene):
    def construct(self):
        self.section_title(8, "Rivals: DDSketch, KLL, ReqSketch")
        with self.say("rv_1"):
            ps = VGroup(*[pill(n, c, 38) for n, c in (("DDSketch", C_DD), ("KLL", C_KLL), ("ReqSketch", C_REQ))]).arrange(RIGHT, buff=0.7).move_to(UP * 0.5)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in ps], lag_ratio=0.3))
        with self.say("rv_2"):
            self.clear_all(0.4)
            t = Text("DDSketch", font_size=36, weight=BOLD, color=C_DD).move_to(UP * 2.9)
            ws = [0.55 * 1.2 ** i for i in range(9)]
            x, bk = -sum(ws) / 2, VGroup()
            for w in ws:
                bk.add(Rectangle(width=w - 0.05, height=0.9, stroke_color=C_DD, fill_color=C_DD, fill_opacity=0.15).move_to([x + w / 2, -0.5, 0]))
                x += w
            cnt = [0] * 9
            nums = VGroup(*[Text("0", font=MONO, font_size=26, color=GREY_D).move_to(b) for b in bk])
            self.play(FadeIn(t), FadeIn(bk), FadeIn(nums))
            for i in (3, 5, 3, 7, 4, 5):
                d = Dot([bk[i].get_x(), 1.9, 0], radius=0.12, color=C_ITEM)
                cnt[i] += 1
                self.play(FadeIn(d), run_time=0.2)
                self.play(d.animate.move_to(bk[i].get_top()), run_time=0.45, rate_func=rush_into)
                self.play(FadeOut(d), Transform(nums[i], Text(str(cnt[i]), font=MONO, font_size=30, weight=BOLD, color=C_DD).move_to(bk[i])), run_time=0.25)
        with self.say("rv_3"):
            self.play(FadeOut(VGroup(bk, nums)), run_time=0.4)
            ln = Line(LEFT * 4.5, RIGHT * 4.5, color=C_DIM).move_to(DOWN * 0.2)
            band = Rectangle(width=6, height=0.7, stroke_width=0, fill_color=C_DD, fill_opacity=0.35).move_to(ln)
            tk = VGroup(*[VGroup(Line(UP * 0.35, DOWN * 0.35, color=c, stroke_width=5), Text(s, font_size=34, color=c).shift(DOWN * 0.8)).move_to([px, -0.55, 0])
                          for s, px, c in (("495", -3, C_DD), ("500", 0, C_MAYBE), ("505", 3, C_DD))])
            lb = Text("the answer is guaranteed to be in here", font_size=28, color=C_DD).next_to(band, UP, buff=0.35)
            self.play(Create(ln), FadeIn(tk[1]))
            self.play(GrowFromCenter(band), FadeIn(tk[0]), FadeIn(tk[2]), FadeIn(lb))
        with self.say("rv_4"):
            self.clear_all(0.4)
            t = Text("KLL", font_size=36, weight=BOLD, color=C_KLL).move_to(UP * 2.9)
            top = Cells([14, 20, 27, 35, 41, 54, 80, 170], width=1.2, height=0.8, font_size=30).move_to(UP * 1.3)
            self.play(FadeIn(t), FadeIn(top))
            coin = VGroup(Circle(0.4, color=C_MAYBE, fill_color=C_MAYBE, fill_opacity=0.3), Text("?", font_size=34, color=C_MAYBE)).move_to(LEFT * 6 + UP * 1.3)
            self.play(FadeIn(coin), run_time=0.4)
            self.play(Rotate(coin[0], PI, axis=UP), run_time=0.6)
            self.play(*[top[i].animate.set_opacity(0.15) for i in range(0, 8, 2)])
            keep = Cells([20, 35, 54, 170], width=1.4, height=0.8, font_size=30, color=C_KLL).move_to(DOWN * 0.8)
            x2 = VGroup(*[Text("×2", font_size=26, color=C_KLL).next_to(c, DOWN, buff=0.15) for c in keep])
            self.play(*[TransformFromCopy(top[2 * i + 1], keep[i]) for i in range(4)], run_time=1.2)
            self.play(FadeIn(x2))
        with self.say("rv_5"):
            self.clear_all(0.4)

            def band_of(f, y, col, name, sub):
                xs = np.linspace(-3.2, 5.8, 60)
                up_, dn = [[x, y + f((x + 3.2) / 9), 0] for x in xs], [[x, y - f((x + 3.2) / 9), 0] for x in xs[::-1]]
                p = Polygon(*up_, *dn, stroke_width=0, fill_color=col, fill_opacity=0.4)
                n = VGroup(Text(name, font_size=32, weight=BOLD, color=col), Text(sub, font_size=22, color=C_DIM)).arrange(DOWN, buff=0.1).move_to([-5.1, y, 0])
                return VGroup(p, Line([-3.2, y, 0], [5.8, y, 0], color=WHITE, stroke_width=2), n)
            a = band_of(lambda s: 0.5, 1.5, C_KLL, "KLL", "same everywhere")
            b = band_of(lambda s: 0.03 + 0.62 * (1 - s), -0.6, C_REQ, "ReqSketch", "sharp at one end")
            ax = VGroup(Text("fast", font_size=22, color=C_DIM).move_to([-2.9, -1.7, 0]), Text("allowed error (illustration)", font_size=22, color=C_DIM).move_to([1.3, -1.7, 0]),
                        Text("slow", font_size=22, color=C_DIM).move_to([5.5, -1.7, 0]))
            self.play(FadeIn(a), FadeIn(ax))
            self.play(FadeIn(b))
        rows = VGroup()
        ttl = VGroup(Text("Typical error at the 99.9th percentile", font_size=34, weight=BOLD),
                     Text("1,000,000 values · 10 runs · default settings", font_size=22, color=C_DIM)).arrange(DOWN, buff=0.15).move_to(UP * 2.6)
        data = [("KLL", "kll", C_KLL, f"{VALUE['kll']:.0f}%"), ("t-digest", "tdigest", C_TD, "0.8%"), ("DDSketch", "ddsketch", C_DD, "0.6%"), ("ReqSketch", "req", C_REQ, "0.2%")]
        for i, (n, k, c, l) in enumerate(data):
            y = 1.3 - 0.8 * i
            nm = Text(n, font_size=28, color=c).move_to([0, y, 0]).align_to([-3.9, 0, 0], RIGHT)
            sz = Text(f"{SIM['bytes'][k] / 1000:.1f} KB", font_size=22, color=C_DIM).move_to([-3.0, y, 0])
            r = Rectangle(width=max(0.04, VALUE[k] / 25 * 6.4), height=0.45, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([-2.1, y, 0], aligned_edge=LEFT)
            rows.add(VGroup(VGroup(nm, sz), r, Text(l, font_size=28, weight=BOLD).next_to(r, RIGHT, buff=0.2)))
        with self.say("rv_6"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl))
            self.play(LaggedStart(*[FadeIn(r[0]) for r in rows], lag_ratio=0.2))
        with self.say("rv_7"):
            for r in rows:
                self.play(GrowFromEdge(r[1], LEFT), FadeIn(r[2]), run_time=0.9)
        with self.say("rv_8"):
            self.play(FadeIn(Text("one synthetic dataset; median errors were all below 2%", font_size=24, color=C_MAYBE).move_to(DOWN * 2.05)))
        self.clear_all()


# ======================================================================
class S10ProsCons(NarratedScene):
    def construct(self):
        self.section_title(9, "Pros and cons")
        pros = ["Tiny, for any amount of data", "Sharpest at the extremes", "Digests can be merged", "Any percentile, any time"]
        cons = ["No proven error limit", "Order can change the result", "Values can't be removed"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, 28) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        crow = VGroup(*[bullet_row(t, False, 28) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        pcol.move_to(UP * 0.35).align_to(LEFT * 6.2, LEFT)
        ccol.align_to(RIGHT * 0.8, LEFT).align_to(pcol, UP)
        divider = Line(UP * 2.4, DOWN * 2.2, color=C_DIM, stroke_width=2).move_to(RIGHT * 0.1 + UP * 0.25)
        with self.say("pc_1"):
            self.play(FadeIn(ph, shift=DOWN * 0.2), FadeIn(ch, shift=DOWN * 0.2), Create(divider))
        for i, r in enumerate([*prow, *crow]):
            with self.say(f"pc_{i + 2}"):
                self.play(FadeIn(r, shift=RIGHT * 0.3))
                self.play(Indicate(r[1], color=C_NO if i < len(prow) else C_FP, scale_factor=1.05))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S11Uses(NarratedScene):
    def construct(self):
        self.section_title(10, "Where it shines")
        with self.say("u_1"):
            t = Text("How bad is the worst 1%?", font_size=52, weight=BOLD, color=C_TD).move_to(UP * 0.5)
            self.play(Write(t))

        def monitor():
            pts = [LEFT * 0.75 + DOWN * 0.3, LEFT * 0.35 + DOWN * 0.2, LEFT * 0.1 + DOWN * 0.35, RIGHT * 0.15 + UP * 0.5, RIGHT * 0.4 + DOWN * 0.25, RIGHT * 0.75 + DOWN * 0.3]
            return VGroup(VMobject(stroke_color=C_FP, stroke_width=6).set_points_as_corners(pts))

        def lens():
            return VGroup(Circle(0.38, color=C_ITEM, stroke_width=7), Line(DR * 0.27, DR * 0.62, color=C_ITEM, stroke_width=9))

        def rollup():
            s = VGroup(*[Square(0.24, stroke_color=C_K, fill_color=C_K, fill_opacity=0.3) for _ in range(5)]).arrange(RIGHT, buff=0.08).move_to(UP * 0.4)
            top = Rectangle(width=1.5, height=0.35, stroke_color=C_K, fill_color=C_K, fill_opacity=0.6).move_to(DOWN * 0.4)
            return VGroup(*[Line(x.get_bottom(), [x.get_x(), top.get_top()[1], 0], color=C_DIM) for x in s], s, top)

        specs = [("Monitoring", "the slowest requests", monitor(), C_FP),
                 ("Search, analytics", "Elasticsearch percentiles", lens(), C_ITEM),
                 ("Databases", "PostgreSQL, in parallel", database_icon(C_FILTER, scale=0.75), C_FILTER),
                 ("Rollups", "minutes into hours", rollup(), C_K)]
        cards = VGroup()
        for name, desc, icon, col in specs:
            box = RoundedRectangle(corner_radius=0.2, width=5.9, height=2.1, stroke_color=col, fill_color=col, fill_opacity=0.08)
            icon.move_to(box.get_left() + RIGHT * 1.15)
            txt = VGroup(Text(name, font_size=25, weight=BOLD), Text(desc, font_size=19, color=C_DIM))
            txt.arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to(box).align_to(box.get_left() + RIGHT * 2.2, LEFT)
            cards.add(VGroup(box, icon, txt))
        cards.arrange_in_grid(2, 2, buff=0.4).move_to(UP * 0.4)
        for k in range(4):
            with self.say(f"u_{k + 2}"):
                if k == 0:
                    self.play(FadeOut(t), run_time=0.4)
                self.play(FadeIn(cards[k], shift=UP * 0.2))
                self.play(Indicate(cards[k][1], scale_factor=1.1, color=specs[k][3]))
        with self.say("u_6"):
            self.play(FadeOut(cards), run_time=0.5)
            term = RoundedRectangle(corner_radius=0.15, width=11.4, height=3.9, stroke_color=C_DIM,
                                    fill_color="#05080f", fill_opacity=1).move_to(UP * 0.4)
            # Values and answers from the Redis documentation of TDIGEST.QUANTILE.
            lines = [("> TDIGEST.CREATE t COMPRESSION 1000", "OK"), ("> TDIGEST.ADD t 1 2 2 3 3 3 4 4 4 4 5 5 5 5 5", "OK"),
                     ("> TDIGEST.QUANTILE t 0.5 1", '1) "4"\n2) "5"')]
            txt = VGroup()
            for cmd, res in lines:
                txt.add(Text(cmd, font=MONO, font_size=24),
                        VGroup(*[Text(x, font=MONO, font_size=24, color=C_NO) for x in res.split("\n")]).arrange(DOWN, aligned_edge=LEFT, buff=0.1))
            txt.arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(term)
            self.play(FadeIn(term), run_time=0.5)
            for k in range(0, len(txt), 2):
                self.play(AddTextLetterByLetter(txt[k], run_time=0.9), run_time=0.9)
                self.play(FadeIn(txt[k + 1]), run_time=0.3)
        self.clear_all()


# ======================================================================
class S12NotUse(NarratedScene):
    def construct(self):
        self.section_title(11, "When not to use it")
        items = [("Small data", "just sort it"), ("Guaranteed error", "DDSketch, KLL, ReqSketch"),
                 ("Absurd value ranges", "it can fail badly"), ("Removing old values", "one digest per window"),
                 ("Words, not numbers", "no mean to take"), ("“How often?”", "Count-Min")]
        rows = VGroup(*[VGroup(cross_mark(scale=0.7), Text(a, font_size=30), Text("→ " + b, font_size=26, color=C_DIM))
                        .arrange(RIGHT, buff=0.3) for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        col_x = max(r[1].get_right()[0] for r in rows) + 0.6
        for r in rows:
            r[2].align_to([col_x, 0, 0], LEFT)
        rows.move_to(DOWN * 0.05)
        with self.say("n_1"):
            self.play(Write(Text("The wrong tool for…", font_size=40, color=C_FP).to_edge(UP, buff=0.45)))
        for i, r in enumerate(rows):
            with self.say(f"n_{i + 2}"):
                self.play(FadeIn(r[:2], shift=RIGHT * 0.3))
                self.play(FadeIn(r[2]))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S13Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_TD)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))
        cells = Cells(BATCH1).move_to(UP * 1.7)
        st = Strip(W1, M1).move_to(DOWN * 0.3)
        with self.say("s_2"):
            self.play(FadeIn(cells))
            i, an = 0, []
            for k, w in enumerate(W1):
                an.append(TransformFromCopy(VGroup(*cells[i:i + int(w)]), st.cluster(k)))
                i += int(w)
            self.play(LaggedStart(*an, lag_ratio=0.15), run_time=2)
        with self.say("s_3"):
            a = VGroup(*[Text(s, font_size=28, color=c).next_to(st.boxes[k], DOWN, buff=0.4) for s, c, k in (("small", C_NO, 0), ("small", C_NO, 5))])
            b = Text("large", font_size=28, color=C_TD).next_to(VGroup(st.boxes[2], st.boxes[3]), DOWN, buff=0.4)
            self.play(FadeIn(a), FadeIn(b))
        with self.say("s_4"):
            self.play(FadeOut(VGroup(cells, st, a, b)), run_time=0.4)
            r = VGroup(*[VGroup(Text(a, font_size=36, weight=BOLD, color=c), Text(b, font_size=30)).arrange(RIGHT, buff=0.4) for a, b, c in
                         (("add", "buffer, sort, sweep", C_ITEM), ("merge", "the same", C_TD), ("ask", "interpolate", C_MAYBE))])
            r.arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in r], lag_ratio=0.5), run_time=2)
        with self.say("s_5"):
            self.play(FadeOut(r), run_time=0.4)
            v = VGroup(*[VGroup(Text(a, font_size=32, weight=BOLD, color=c), Text(b, font_size=26, color=C_DIM)).arrange(DOWN, buff=0.15) for a, b, c in
                         (("DDSketch", "error relative to the value", C_DD), ("KLL", "the same limit everywhere", C_KLL),
                          ("ReqSketch", "a limit that tightens at one end", C_REQ))]).arrange(DOWN, buff=0.5).move_to(UP * 0.35)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in v], lag_ratio=0.6), run_time=2.5)
        with self.say("s_6"):
            self.play(FadeOut(v), run_time=0.4)
            q = Text("“How slow is the slowest 1%?”", font_size=48, weight=BOLD).move_to(UP * 0.8)
            r = Text("endless data, a few kilobytes", font_size=34, color=C_TD).next_to(q, DOWN, buff=0.5)
            self.play(Write(q))
            self.play(FadeIn(r, shift=UP * 0.2))
        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD)))
        self.wait(1)
        self.clear_all()
