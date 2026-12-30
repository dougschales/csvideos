"""KMV and theta sketches: history, how they work, set operations, variants, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import random

from manim import *

from common import *
from sketch import (VISITORS, kmv, kmv_estimate, simulated_estimate, theta_estimate, theta_sketch, toy_hash)

# ---------------------------------------------------------------- example data
H = {v: toy_hash(v) for v in VISITORS}
MONDAY, TUESDAY = VISITORS[:25], VISITORS[15:]
FIRST = VISITORS[:6]
BOTH = {H[v] for v in set(MONDAY) & set(TUESDAY)}
MON_ONLY = {H[v] for v in set(MONDAY) - set(TUESDAY)}

# Sanity checks for the numbers spoken in the narration.
assert len(set(H.values())) == 40 and len(MONDAY) == len(TUESDAY) == 25 and len(BOTH) == 10 and len(MON_ONLY) == 15
assert [H[v] for v in FIRST] == [679, 453, 115, 101, 884, 228]
assert kmv(FIRST[:4], 4) == [101, 115, 453, 679] and kmv(FIRST, 4) == [101, 115, 228, 453]
assert round(4000 / 453, 1) == 8.8 and round(kmv_estimate(kmv(FIRST, 4)), 1) == 6.6
K8, K_MON, K_TUE = kmv(VISITORS, 8), kmv(MONDAY, 8), kmv(TUESDAY, 8)
assert K8[-1] == 172 and round(kmv_estimate(K8), 1) == 40.7
assert sorted(set(K_MON) | set(K_TUE))[:8] == K8
IN_BOTH = [h for h in K8 if h in K_MON and h in K_TUE]
assert IN_BOTH == [h for h in K8 if h in BOTH] and len(IN_BOTH) == 2 and round(kmv_estimate(K8) * 2 / 8, 1) == 10.2
ONLY_MON = [h for h in K8 if h in K_MON and h not in K_TUE]
assert set(ONLY_MON) <= MON_ONLY and len(ONLY_MON) == 3 and round(kmv_estimate(K8) * 3 / 8) == 15
TH_MON, S_MON = theta_sketch(MONDAY, 8)
TH_TUE, S_TUE = theta_sketch(TUESDAY, 8)
THETA = min(TH_MON, TH_TUE)
UNION = sorted(h for h in set(S_MON) | set(S_TUE) if h < THETA)
COMMON = sorted(h for h in set(S_MON) & set(S_TUE) if h < THETA)
assert THETA == TH_TUE == 295 and TH_MON == 315 and len(UNION) == 12 and len(COMMON) == 3
assert set(UNION) == {h for h in H.values() if h < THETA} and set(COMMON) <= BOTH
assert round(theta_estimate(THETA, UNION), 1) == 40.7 and round(theta_estimate(THETA, COMMON), 1) == 10.2
RUNS_1 = [simulated_estimate(1000, 1, s) for s in range(1, 6)]
RUNS_256 = [simulated_estimate(1000, 256, s) for s in range(1, 6)]
assert all(900 < r < 1100 for r in RUNS_256) and min(RUNS_1) < 500 and max(RUNS_1) > 100_000
assert round(100 / 4096 ** 0.5, 1) == 1.6 and 4096 * 8 == 32 * 1024 and (1.04 * 64) ** 2 * 6 / 8 / 1024 < 3.3
SPEND = [20, 5, 35, 10]
assert sum(SPEND) == 70


def side_color(h):
    return C_BOTH if h in BOTH else C_MON if h in MON_ONLY else C_TUE


def chips(values, color=C_KMV, buff=0.12, **kw):
    return VGroup(*[chip(v, color(v) if callable(color) else color, **kw) for v in values]).arrange(RIGHT, buff=buff)


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("KMV and Theta Sketches", font_size=72, weight=BOLD)
        sub = Text("Counting with the smallest hashes", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        ln = HashLine(8, ends=False).next_to(sub, DOWN, buff=0.9)
        ds = VGroup(*[ln.dot(v, C_KMV if v in K8 else GREY_D) for v in sorted(H.values())])
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(Create(ln), LaggedStart(*[FadeIn(d, scale=2) for d in ds], lag_ratio=0.03), run_time=1.3)
        self.wait(1.2)
        self.play(*[FadeOut(m) for m in (title, sub, ln, ds)])

        a = Circle(1.5, color=C_MON, fill_opacity=0.25).move_to(LEFT * 0.95 + UP * 0.5)
        b = Circle(1.5, color=C_TUE, fill_opacity=0.25).move_to(RIGHT * 0.95 + UP * 0.5)
        la = Text("Monday", font_size=30, color=C_MON).next_to(a, LEFT, buff=0.3)
        lb = Text("Tuesday", font_size=30, color=C_TUE).next_to(b, RIGHT, buff=0.3)
        q = Text("?", font_size=64, weight=BOLD, color=C_MAYBE).move_to(UP * 0.5)
        with self.say("intro_1"):
            self.play(FadeIn(a), FadeIn(la), FadeIn(b), FadeIn(lb))
            self.play(FadeIn(q, scale=1.5), run_time=0.7)
        with self.say("intro_2"):
            hl = Text("HyperLogLog", font_size=34, weight=BOLD, color=C_HLL).to_edge(UP, buff=0.6)
            self.play(FadeIn(hl))
            r = VGroup(*[VGroup(check_mark(scale=0.7) if g else cross_mark(scale=0.7), Text(t, font_size=28)).arrange(RIGHT, buff=0.25)
                         for t, g in (("each day", True), ("both days combined", True), ("who came twice", False))]).arrange(RIGHT, buff=0.8).move_to(DOWN * 1.8)
            for x in r:
                self.play(FadeIn(x, shift=UP * 0.2), run_time=0.8)
        with self.say("intro_3"):
            self.clear_all(0.4)
            n = Text("KMV", font_size=80, weight=BOLD, color=C_KMV).move_to(UP * 2.0)
            m = Text("k minimum values", font_size=36).next_to(n, DOWN, buff=0.3)
            ln = HashLine(10).move_to(DOWN * 0.7)
            ds = VGroup(*[ln.dot(v, C_KMV) for v in sorted(H.values())])
            self.play(FadeIn(n), FadeIn(m, shift=UP * 0.2))
            self.play(Create(ln), FadeIn(ds))
            self.play(ds[8:].animate.set_color(GREY_D), FadeIn(ln.band(0, K8[-1] + 8), scale=0.5))
        with self.say("intro_4"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "Overlaps and differences", "Theta and tuple sketches", "Pros and cons", "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(f"{i + 1}", font_size=28, color=C_KMV, weight=BOLD), Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                            for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.4)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.3, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")
        axis = Line(LEFT * 6.4, RIGHT * 6.4, color=C_DIM, stroke_width=3).move_to(UP * 2.2)
        self.play(Create(axis), run_time=0.6)

        def event(i, year, name, color):
            d = Dot([-5.1 + 2.55 * i, 2.2, 0], color=color, radius=0.1)
            return VGroup(d, Text(str(year), font_size=26, weight=BOLD, color=color).next_to(d, UP, buff=0.18),
                          Text(name, font_size=22, color=color).next_to(d, DOWN, buff=0.2))

        body = VGroup()

        def swap(new):
            nonlocal body
            if len(body):
                self.play(FadeOut(body), run_time=0.4)
            body = new

        def paper(who, title, color):
            return VGroup(Text(who, font_size=30), pill(title, color, font_size=28)).arrange(DOWN, buff=0.45).move_to(DOWN * 0.3)

        with self.say("hist_1"):
            f1, f2 = file_icon(C_MON, None, 1.7), file_icon(C_MON, None, 1.7)
            VGroup(f1, f2).arrange(RIGHT, buff=3.2).move_to(UP * 0.1)
            c1, c2 = [chips(v, C_KMV, font_size=20, width=0.95, height=0.45).next_to(f, DOWN, buff=0.35) for v, f in (((12, 47, 63), f1), ((12, 47, 80), f2))]
            t = Text("nearly the same", font_size=28, color=C_NO).move_to(DOWN * 2.0)
            swap(VGroup(f1, f2, c1, c2, t))
            self.play(FadeIn(event(0, 1997, "similar pages", C_DIM)), FadeIn(f1), FadeIn(f2))
            self.play(LaggedStart(FadeIn(c1, shift=DOWN * 0.2), FadeIn(c2, shift=DOWN * 0.2), lag_ratio=0.4))
            self.play(*[c[i].animate.set_color(C_NO) for c in (c1, c2) for i in (0, 1)], FadeIn(t))
        with self.say("hist_2"):
            swap(paper("Bar-Yossef, Jayram, Kumar, Sivakumar & Trevisan", "“Counting Distinct Elements in a Data Stream”", C_ITEM))
            self.play(FadeIn(event(1, 2002, "counting", C_ITEM)), FadeIn(body, shift=UP * 0.2))
        with self.say("hist_3"):
            swap(paper("Beyer, Haas, Reinwald, Sismanis & Gemulla", "“On Synopses for Distinct-Value Estimation\nUnder Multiset Operations”", C_KMV))
            self.play(FadeIn(event(2, 2007, "KMV", C_KMV)), FadeIn(body, shift=UP * 0.2))
        with self.say("hist_4"):
            srv = VGroup(*[database_icon(PURPLE_B, None, 0.45) for _ in range(18)]).arrange_in_grid(2, 9, buff=0.3)
            swap(VGroup(srv, Text("DataSketches", font_size=40, weight=BOLD, color=PURPLE_A), Text("open source", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.3).move_to(DOWN * 0.45))
            self.play(FadeIn(event(3, 2015, "DataSketches", PURPLE_A)), LaggedStart(*[FadeIn(s) for s in srv], lag_ratio=0.04))
            self.play(FadeIn(body[1:], shift=UP * 0.2))
        with self.say("hist_5"):
            swap(paper("Dasgupta, Lang, Rhodes & Thaler", "“A Framework for Estimating\nStream Expression Cardinalities”", C_THETA))
            self.play(FadeIn(event(4, 2016, "theta sketch", C_THETA)), FadeIn(body, shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The idea: a crowded line")
        ln = HashLine(11.5).move_to(DOWN * 0.6)
        with self.say("id_1"):
            it = pill("cat", C_ITEM, font_size=32).move_to(LEFT * 3.6 + UP * 1.7)
            hb = labeled_box("hash", width=1.8, height=0.95).move_to(UP * 1.7)
            out = Text("0.310", font=MONO, font_size=38, color=C_KMV, weight=BOLD).move_to(RIGHT * 3.4 + UP * 1.7)
            a1 = Arrow(it.get_right(), hb.get_left(), buff=0.15, color=C_DIM)
            a2 = Arrow(hb.get_right(), out.get_left(), buff=0.15, color=C_DIM)
            self.play(FadeIn(it), GrowArrow(a1), FadeIn(hb))
            self.play(GrowArrow(a2), FadeIn(out), Create(ln))
            d = ln.dot(310, radius=0.14)
            self.play(TransformFromCopy(out, d))
        with self.say("id_2"):
            for _ in range(2):
                g = out.copy()
                self.play(Indicate(it, color=C_MAYBE), run_time=0.6)
                self.play(g.animate.scale(0.3).move_to(d).set_opacity(0), Flash(d, color=C_MAYBE), run_time=0.8)
                self.remove(g)
            self.play(FadeIn(Text("same item, same dot", font_size=28, color=C_DIM).next_to(d, UP, buff=0.35)), run_time=0.6)
        rng = random.Random(4)
        few = sorted(rng.sample(range(1000), 5))
        many = sorted(rng.sample(range(1000), 120))
        assert few[0] > 90 and many[0] < 20

        def show(vals, label):
            self.clear_all(0.4)
            l2 = HashLine(11.5).move_to(UP * 0.3)
            ds = VGroup(*[l2.dot(v, C_KMV if v == vals[0] else C_ITEM, 0.11 if len(vals) < 20 else 0.07) for v in vals])
            self.play(FadeIn(l2), FadeIn(Text(label, font_size=36, weight=BOLD).move_to(UP * 2.2)), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(x, shift=DOWN * 0.5) for x in ds], lag_ratio=0.02 if len(vals) > 20 else 0.15), run_time=1.4)
            ar = Arrow(l2.at(vals[0]) + UP * 1.5, l2.at(vals[0]) + UP * 0.15, color=C_KMV, buff=0.05)
            self.play(GrowArrow(ar), FadeIn(Text("smallest", font_size=28, color=C_KMV).next_to(ar.get_start(), RIGHT, buff=0.2)))
            return l2

        with self.say("id_3"):
            show(few, "5 items")
        with self.say("id_4"):
            show(many, "120 items")
        with self.say("id_5"):
            self.clear_all(0.4)
            g = VGroup(VGroup(Text("smallest hash", font_size=28, color=C_DIM), Text("≈ 0.001", font=MONO, font_size=44, color=C_KMV, weight=BOLD)).arrange(DOWN, buff=0.3),
                       Text("→", font_size=54),
                       VGroup(Text("distinct items", font_size=28, color=C_DIM), Text("≈ 1,000", font=MONO, font_size=44, color=C_MAYBE, weight=BOLD)).arrange(DOWN, buff=0.3)).arrange(RIGHT, buff=0.9).move_to(UP * 0.5)
            self.play(FadeIn(g[0]))
            self.play(FadeIn(g[1:], shift=RIGHT * 0.2))
        xs = (-4.0, 0.0, 4.2)
        with self.say("id_6"):
            self.clear_all(0.4)
            self.play(FadeIn(Text("true count: 1,000", font_size=32, color=C_NO).move_to(UP * 3.1)),
                      FadeIn(Text("from the smallest", font_size=28, color=C_FP).move_to([xs[1], 2.3, 0])))
            for i, r in enumerate(RUNS_1):
                y = 1.6 - 0.75 * i
                self.play(FadeIn(Text(f"run {i + 1}", font_size=26, color=C_DIM).move_to([xs[0], y, 0])),
                          FadeIn(Text(f"{r:,}", font=MONO, font_size=32, color=C_FP if r > 5000 else WHITE).move_to([xs[1], y, 0])), run_time=0.6)
        with self.say("id_7"):
            self.play(FadeIn(Text("from the 256th", font_size=28, color=C_KMV).move_to([xs[2], 2.3, 0])))
            for i, r in enumerate(RUNS_256):
                self.play(FadeIn(Text(f"{r:,}", font=MONO, font_size=32, color=C_KMV).move_to([xs[2], 1.6 - 0.75 * i, 0])), run_time=0.6)
        with self.say("id_8"):
            self.clear_all(0.4)
            l3 = HashLine(11.5).move_to(UP * 0.4)
            vs = sorted(H.values())
            ds = VGroup(*[l3.dot(v, C_KMV if i < 8 else GREY_D) for i, v in enumerate(vs)])
            self.play(FadeIn(l3), FadeIn(ds))
            bd = l3.band(0, vs[7] + 8)
            br = Brace(Line(l3.at(0), l3.at(vs[7])), UP, buff=0.4, color=C_KMV)
            self.play(FadeIn(bd), GrowFromCenter(br), FadeIn(Text("the k smallest", font_size=30, color=C_KMV).next_to(br, UP, buff=0.2).align_to(l3, LEFT)))
        self.clear_all()


# ======================================================================
class S04Steps(NarratedScene):
    def construct(self):
        self.section_title(3, "KMV, step by step")
        slots = VGroup(*[RoundedRectangle(corner_radius=0.1, width=1.7, height=0.85, stroke_color=C_DIM, stroke_width=2) for _ in range(4)]).arrange(RIGHT, buff=0.2).move_to(UP * 0.55)
        ln = HashLine(11.5).move_to(DOWN * 1.5)
        kl = Text("k = 4", font_size=32, weight=BOLD, color=C_KMV).next_to(slots, LEFT, buff=0.6)

        def big(name):
            c = chip(H[name], C_KMV, 32, 1.5, 0.65)
            c.add(Text(name, font_size=20, color=C_DIM).next_to(c, DOWN, buff=0.22))
            return c

        with self.say("st_1"):
            self.play(FadeIn(kl), LaggedStart(*[Create(s) for s in slots], lag_ratio=0.15), Create(ln))
        kept, dots = {}, {}

        def place(c, i):
            return c.animate.shift(slots[i].get_center() - c[0].get_center())

        def arrive(name, run_time=0.7):
            p = pill(name, C_ITEM, font_size=30).move_to(LEFT * 1.6 + UP * 2.5)
            a = Arrow(ORIGIN, RIGHT * 1.0, color=C_DIM, buff=0).next_to(p, RIGHT, buff=0.2)
            t = Text(f"{H[name] / 1000:.3f}", font=MONO, font_size=34, weight=BOLD, color=C_KMV).next_to(a, RIGHT, buff=0.25)
            self.play(FadeIn(p, shift=RIGHT * 0.3), GrowArrow(a), FadeIn(t), run_time=run_time)
            return VGroup(p, a, t)

        def insert(name, g, run_time=0.8):
            order = sorted([*kept, name], key=H.get)
            c = big(name)
            c.shift(slots[order.index(name)].get_center() - c[0].get_center())
            d = ln.dot(H[name])
            moves = [place(kept[n], order.index(n)) for n in kept]
            self.play(*moves, FadeIn(c, shift=DOWN * 0.8), TransformFromCopy(g[2], d), run_time=run_time)
            kept[name], dots[name] = c, d
            self.play(FadeOut(g), run_time=0.3)

        with self.say("st_2"):
            insert("ana", arrive("ana"))
        with self.say("st_3"):
            for n in ("ben", "cleo", "dan"):
                insert(n, arrive(n, 0.5), 0.6)
        with self.say("st_4"):
            g = arrive("ben")
            self.play(Indicate(kept["ben"][0], color=C_MAYBE), Indicate(dots["ben"], color=C_MAYBE))
            self.play(FadeIn(Text("already there", font_size=28, color=C_MAYBE).next_to(g, RIGHT, buff=0.5)))
        with self.say("st_5"):
            self.play(*[FadeOut(m) for m in self.mobjects if m.get_center()[1] > 2.0], run_time=0.3)
            g = arrive("eve")
            d = ln.dot(H["eve"], C_FP)
            self.play(TransformFromCopy(g[2], d))
            no = VGroup(Text("larger than 0.679", font_size=28, color=C_FP), cross_mark(scale=0.8)).arrange(RIGHT, buff=0.3).next_to(g, RIGHT, buff=0.5)
            self.play(FadeIn(no), Indicate(kept["ana"][0], color=C_FP))
            self.play(FadeOut(d), run_time=0.4)
        with self.say("st_6"):
            self.play(FadeOut(g), FadeOut(no), run_time=0.3)
            g = arrive("finn")
            ana, da = kept.pop("ana"), dots.pop("ana")
            self.play(ana.animate.shift(RIGHT * 1.95).set_opacity(0.35), da.animate.set_color(GREY_D))
            insert("finn", g)
            self.play(FadeOut(ana, shift=RIGHT * 0.5), FadeOut(da), run_time=0.5)
        with self.say("st_7"):
            row = VGroup(slots, kl, *kept.values())
            self.play(FadeOut(row), *[FadeOut(d) for d in dots.values()], ln.animate.move_to(UP * 0.4), run_time=0.6)
            rng = random.Random(11)
            seen = sorted(H[n] for n in kept)
            bd = ln.band(0, seen[3])
            lab = Text("the four smallest", font_size=28, color=C_KMV).move_to(UP * 1.4).align_to(ln, LEFT)
            self.play(FadeIn(bd), FadeIn(lab), run_time=0.4)
            shown = {v: ln.dot(v, C_KMV, 0.08) for v in seen}
            self.play(*[FadeIn(d) for d in shown.values()], run_time=0.3)
            for _ in range(5):
                new = [v for v in dict.fromkeys(rng.randrange(1000) for _ in range(9)) if v not in shown]
                seen = sorted([*shown, *new])
                out = [shown[v] for v in shown if v > seen[3]]
                ds = VGroup(*[ln.dot(v, C_KMV if v <= seen[3] else GREY_C, 0.08) for v in new])
                shown.update(zip(new, ds))
                self.play(*[d.animate.set_color(GREY_C) for d in out], LaggedStart(*[FadeIn(x, shift=DOWN * 0.4) for x in ds], lag_ratio=0.05), Transform(bd, ln.band(0, seen[3])), run_time=0.8)
        with self.say("st_8"):
            self.clear_all(0.4)
            g = VGroup(Text("4,096 kept", font_size=36, color=C_KMV, weight=BOLD), Text("1,000,000 seen", font_size=36, weight=BOLD)).arrange(RIGHT, buff=1.2).move_to(UP * 2.4)
            grid = VGroup(*[Square(0.13, stroke_width=0, fill_color=GREY_D, fill_opacity=1) for _ in range(1000)]).arrange_in_grid(20, 50, buff=0.055).move_to(DOWN * 0.1)
            self.play(FadeIn(g))
            self.play(FadeIn(grid), run_time=0.8)
            self.play(*[grid[i].animate.set_fill(C_KMV).scale(1.8) for i in (137, 412, 668, 905)])
            self.play(FadeIn(Text("about 4 in 1,000 get in", font_size=30, color=C_KMV).next_to(grid, DOWN, buff=0.22)))
        self.clear_all()


# ======================================================================
class S05Estimate(NarratedScene):
    def construct(self):
        self.section_title(4, "From hashes to a count")
        ln = HashLine(11.5).move_to(UP * 1.5)
        four = kmv(FIRST, 4)
        ds = VGroup(*[ln.dot(v, radius=0.14) for v in four])
        bd = ln.band(0, four[-1])
        with self.say("es_1"):
            self.play(Create(ln), LaggedStart(*[FadeIn(d, scale=2) for d in ds], lag_ratio=0.2))
            end = Text("0.453", font=MONO, font_size=28, color=C_KMV).next_to(ln.at(four[-1]), UP, buff=0.4)
            self.play(GrowFromEdge(bd, LEFT), FadeIn(end))
        with self.say("es_2"):
            more = ln.band(four[-1], 1000, C_MAYBE)
            q = Text("how many here?", font_size=28, color=C_MAYBE).next_to(more, UP, buff=0.2)
            self.play(FadeIn(more), FadeIn(q))
            f1 = MathTex(r"\frac{k}{U_k} = \frac{4}{0.453} \approx 8.8", font_size=54).move_to(DOWN * 1.0)
            self.play(Write(f1))
        with self.say("es_3"):
            self.play(FadeOut(more), FadeOut(q), run_time=0.4)
            self.play(Flash(ds[-1], color=C_FP, flash_radius=0.4), Indicate(ds[-1], color=C_FP, scale_factor=1.6))
            self.play(FadeIn(Text("a little too high", font_size=28, color=C_FP).next_to(f1, DOWN, buff=0.4)))
        with self.say("es_4"):
            self.play(*[FadeOut(m) for m in self.mobjects if m.get_center()[1] < -0.2], run_time=0.4)
            f2 = MathTex(r"\frac{k-1}{U_k}", r"= \frac{3}{0.453} \approx", r"6.6", font_size=54).move_to(DOWN * 0.8)
            f2[0].set_color(C_KMV)
            self.play(Write(f2))
            self.play(FadeIn(Text("true count: 6", font_size=30, color=C_NO).next_to(f2, DOWN, buff=0.45)))
        with self.say("es_5"):
            self.clear_all(0.4)
            ln = HashLine(11.5).move_to(UP * 1.5)
            vs = sorted(H.values())
            ds = VGroup(*[ln.dot(v, C_KMV if v <= K8[-1] else GREY_D) for v in vs])
            self.play(FadeIn(ln), LaggedStart(*[FadeIn(d, shift=DOWN * 0.4) for d in ds], lag_ratio=0.04), run_time=1.6)
            self.play(FadeIn(ln.band(0, K8[-1])), FadeIn(Text("0.172", font=MONO, font_size=28, color=C_KMV).next_to(ln.at(K8[-1]), UP, buff=0.4)),
                      FadeIn(Text("k = 8", font_size=32, weight=BOLD, color=C_KMV).move_to(UP * 2.9)))
        with self.say("es_6"):
            f3 = MathTex(r"\frac{8-1}{0.172} \approx", r"40.7", font_size=54).move_to(DOWN * 0.6)
            self.play(Write(f3))
            self.play(FadeIn(Text("true count: 40", font_size=30, color=C_NO).next_to(f3, DOWN, buff=0.35)))
            self.play(FadeIn(Text("(typical error with k = 8: about 40%)", font_size=26, color=C_MAYBE).move_to(DOWN * 2.3)))
        with self.say("es_7"):
            self.clear_all(0.4)
            f4 = MathTex(r"\text{typical error} \approx \frac{1}{\sqrt{k}}", font_size=52).move_to(UP * 2.2)
            self.play(Write(f4))
            rows = []
            for i, (k, e) in enumerate(((1024, 3.1), (4096, 1.6), (16384, 0.8))):
                y = 0.6 - 0.95 * i
                b = Rectangle(width=e * 1.7, height=0.55, stroke_width=0, fill_color=C_KMV, fill_opacity=0.85).move_to([-1.4, y, 0], aligned_edge=LEFT)
                assert round(100 / k ** 0.5, 1) == e
                rows.append(VGroup(b, Text(f"k = {k:,}", font_size=28).next_to([-1.4, y, 0], LEFT, buff=0.35), Text(f"{e}%", font_size=30, weight=BOLD, color=C_KMV).next_to(b, RIGHT, buff=0.25)))
            for r in rows:
                self.play(grow_bar(r, 0.7))
        with self.say("es_8"):
            self.play(rows[0].animate.set_opacity(0.25), rows[2].animate.set_opacity(0.25))
            self.play(FadeIn(Text("a million or a billion: the same error", font_size=28, color=C_DIM).move_to(DOWN * 2.3)))
        with self.say("es_9"):
            self.clear_all(0.4)
            ttl, rs = bar_chart("Memory for a 1.6% error", [("KMV", 32, C_KMV, "32 KB"), ("HyperLogLog", 3.2, C_HLL, "~3 KB")], scale=0.2, top=0.9, dy=1.3)
            self.play(FadeIn(ttl), grow_bar(rs[0]))
            self.play(grow_bar(rs[1]))
        self.clear_all()


# ======================================================================
class S06SetOps(NarratedScene):
    def construct(self):
        self.section_title(5, "Overlaps and differences")
        with self.say("so_1"):
            regs = VGroup(*[VGroup(Square(0.6, stroke_color=C_DIM), Text(str(v), font=MONO, font_size=28, color=C_HLL)) for v in (3, 1, 4, 2, 5, 3)]).arrange(RIGHT, buff=0.1)
            a = VGroup(Text("HyperLogLog", font_size=30, color=C_HLL, weight=BOLD), regs, Text("records only", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.35)
            sm = chips(K8[:4], C_KMV)
            b = VGroup(Text("KMV", font_size=30, color=C_KMV, weight=BOLD), sm, Text("a sample of the items", font_size=26, color=C_KMV)).arrange(DOWN, buff=0.35)
            VGroup(a, b).arrange(RIGHT, buff=1.4).move_to(UP * 0.5)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.play(FadeIn(b, shift=UP * 0.2))
        x0 = 0.9
        mon, tue = chips(K_MON, C_MON), chips(K_TUE, C_TUE)
        mon.move_to([x0, 2.7, 0])
        tue.move_to([x0, 1.75, 0])
        lm = Text("Monday", font_size=28, color=C_MON).next_to(mon, LEFT, buff=0.35)
        lt = Text("Tuesday", font_size=28, color=C_TUE).next_to(tue, LEFT, buff=0.35)
        with self.say("so_2"):
            self.clear_all(0.4)
            c1 = Circle(1.35, color=C_MON, fill_opacity=0.25).move_to(LEFT * 0.75 + DOWN * 0.95)
            c2 = Circle(1.35, color=C_TUE, fill_opacity=0.25).move_to(RIGHT * 0.75 + DOWN * 0.95)
            ns = VGroup(*[Text(s, font_size=36, weight=BOLD).move_to([x, -0.95, 0]) for s, x in (("15", -1.35), ("10", 0), ("15", 1.35))])
            self.play(FadeIn(c1), FadeIn(c2), FadeIn(ns))
            self.play(FadeIn(lm), LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in mon], lag_ratio=0.06))
            self.play(FadeIn(lt), LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in tue], lag_ratio=0.06))
        un = chips(K8, C_KMV).move_to([x0, 0.35, 0])
        lu = Text("either day", font_size=28, color=C_KMV).next_to(un, LEFT, buff=0.35)
        with self.say("so_3"):
            self.play(FadeOut(VGroup(c1, c2, ns)), run_time=0.4)
            self.play(FadeIn(lu))
            for h, c in zip(K8, un):
                src = [r[ks.index(h)] for r, ks in ((mon, K_MON), (tue, K_TUE)) if h in ks]
                self.play(*[ReplacementTransform(s.copy(), c if i == 0 else c.copy().set_opacity(0)) for i, s in enumerate(src)], run_time=0.45)
        with self.say("so_4"):
            f = MathTex(r"\frac{8-1}{0.172} \approx 40.7", font_size=46).move_to(DOWN * 1.1)
            self.play(Write(f), FadeIn(Text("true: 40", font_size=28, color=C_NO).move_to(DOWN * 2.0)))
        with self.say("so_5"):
            self.play(*[FadeOut(m) for m in self.mobjects if m.get_center()[1] < -0.5], run_time=0.4)
            marks = VGroup()
            for h, c in zip(K8, un):
                yes = h in IN_BOTH
                m = (check_mark(C_NO, 0.7) if yes else cross_mark(GREY_C, 0.6)).next_to(c, DOWN, buff=0.25)
                marks.add(m)
                if yes:
                    self.play(Indicate(mon[K_MON.index(h)], color=C_BOTH), Indicate(tue[K_TUE.index(h)], color=C_BOTH), FadeIn(m), run_time=0.8)
                else:
                    self.play(FadeIn(m), run_time=0.3)
        with self.say("so_6"):
            g = MathTex(r"\frac{2}{8} \times 40.7 \approx", r"10.2", font_size=50).move_to(DOWN * 1.35)
            g[1].set_color(C_BOTH)
            t = Text("true: 10", font_size=28, color=C_NO).move_to(DOWN * 2.25)
            self.play(*[un[K8.index(h)].animate.set_color(C_BOTH) for h in IN_BOTH], Write(g.shift(DOWN * 0.08)))
            self.play(FadeIn(t))
        with self.say("so_7"):
            self.play(FadeOut(g), FadeOut(t), FadeOut(marks), *[Transform(un[K8.index(h)], chip(h, C_KMV).move_to(un[K8.index(h)])) for h in IN_BOTH], run_time=0.5)
            g = MathTex(r"\frac{3}{8} \times 40.7 \approx", r"15", font_size=50).move_to(DOWN * 1.35)
            g[1].set_color(C_MON)
            ms = VGroup(*[check_mark(C_MON, 0.7).next_to(un[K8.index(h)], DOWN, buff=0.25) for h in ONLY_MON])
            self.play(FadeIn(ms), Write(g))
            self.play(FadeIn(Text("Monday, not Tuesday   true: 15", font_size=28, color=C_NO).move_to(DOWN * 2.25)))
        with self.say("so_8"):
            self.clear_all(0.4)

            def venn(l, r, both=False):
                a, b = Circle(0.7, color=C_MON, stroke_width=3).shift(LEFT * 0.4), Circle(0.7, color=C_TUE, stroke_width=3).shift(RIGHT * 0.4)
                g = VGroup(a, b)
                if both:
                    g.add(Intersection(a, b, color=C_BOTH, fill_opacity=0.8, stroke_width=0))
                else:
                    a.set_fill(C_MON, 0.5 if l else 0)
                    b.set_fill(C_TUE, 0.5 if r else 0)
                return g

            parts = VGroup(venn(1, 0), Text("+", font_size=44), venn(0, 1), Text("−", font_size=44), venn(1, 1), Text("=", font_size=44), venn(0, 0, True)).arrange(RIGHT, buff=0.35).move_to(UP * 0.7)
            for p in (parts[0], parts[1:3], parts[3:5], parts[5:]):
                self.play(FadeIn(p), run_time=0.7)
        with self.say("so_9"):
            self.play(FadeOut(parts), run_time=0.4)
            r1 = Rectangle(width=9.6, height=0.7, stroke_width=0, fill_color=C_MON, fill_opacity=0.6).move_to(UP * 1.6)
            r2 = Rectangle(width=9.6, height=0.7, stroke_width=0, fill_color=C_TUE, fill_opacity=0.6).move_to(UP * 0.4)
            sh = Rectangle(width=0.096, height=0.7, stroke_width=0, fill_color=C_BOTH, fill_opacity=1).move_to(DOWN * 0.8).align_to(r1, LEFT)
            self.play(GrowFromEdge(r1, LEFT), GrowFromEdge(r2, LEFT), FadeIn(Text("1,000,000", font_size=28, weight=BOLD).move_to(r1)), FadeIn(Text("1,000,000", font_size=28, weight=BOLD).move_to(r2)))
            self.play(FadeIn(sh, scale=2), FadeIn(Text("10,000 shared", font_size=28, weight=BOLD, color=C_BOTH).next_to(sh, RIGHT, buff=0.3)))
        with self.say("so_10"):
            self.clear_all(0.4)
            ttl, rs = bar_chart("Typical error for an overlap of 10,000 (our simulation)", [("HyperLogLog, 24 KB", 8.3, C_HLL, "±8,000"), ("theta, 32 KB", 1.7, C_THETA, "±1,700")], scale=0.75, top=0.9, dy=1.3)
            self.play(FadeIn(ttl), grow_bar(rs[0]))
            self.play(grow_bar(rs[1]))
        self.clear_all()


# ======================================================================
class S07Theta(NarratedScene):
    def construct(self):
        self.section_title(6, "Theta: draw a line")
        ln = HashLine(11.5).move_to(UP * 1.0)
        vs = sorted(h for v, h in H.items() if v in MONDAY)
        ds = VGroup(*[ln.dot(v, C_MON) for v in vs])
        cut = ln.cut(TH_MON)
        tl = MathTex(r"\theta", font_size=52, color=C_THETA).next_to(cut, UP, buff=0.15)
        with self.say("th_1"):
            self.play(Create(ln), FadeIn(ds))
            self.play(Create(cut), FadeIn(tl))
        with self.say("th_2"):
            self.play(*[d.animate.set_color(GREY_D).set_opacity(0.4) for d, v in zip(ds, vs) if v >= TH_MON], FadeIn(ln.band(0, TH_MON)))
            g = VGroup(MathTex(r"\theta = 0.315", font_size=42, color=C_THETA), Text("+", font_size=36), chips(S_MON, C_MON, buff=0.08, font_size=20, width=0.92, height=0.5)).arrange(RIGHT, buff=0.35).move_to(DOWN * 1.3)
            self.play(FadeIn(g[:2]), LaggedStart(*[FadeIn(c, shift=DOWN * 0.3) for c in g[2]], lag_ratio=0.08))
        with self.say("th_3"):
            self.clear_all(0.4)
            l2 = HashLine(11.5).move_to(UP * 1.2)
            dd = VGroup(*[l2.dot(25 + 50 * i, C_KMV if i < 2 else GREY_D) for i in range(20)])
            c2 = l2.cut(100)
            self.play(FadeIn(l2), FadeIn(dd), Create(c2), FadeIn(MathTex(r"\theta = 0.1", font_size=42, color=C_THETA).next_to(c2, UP, buff=0.15)))
            self.play(FadeIn(Text("we keep 1 in 10", font_size=32, color=C_KMV).move_to(DOWN * 0.6), shift=UP * 0.2))
            self.play(FadeIn(Text("2 kept  ×  10  =  20 items", font_size=36, weight=BOLD).move_to(DOWN * 1.5), shift=UP * 0.2))
        with self.say("th_4"):
            self.clear_all(0.4)
            f = MathTex(r"\text{estimate} = \frac{\text{hashes kept}}{\theta}", font_size=64).move_to(UP * 0.5)
            self.play(Write(f))
            self.play(Circumscribe(f, color=C_THETA))
        L = 10.0
        a, b = HashLine(L, ends=False).move_to(UP * 2.0 + RIGHT * 0.9), HashLine(L, ends=False).move_to(UP * 0.5 + RIGHT * 0.9)

        # Stretch the lines so that only 0 to 0.4 is shown: x = value * 2.5
        def z(v):
            return v * 2.5

        da = VGroup(*[a.dot(z(v), C_MON) for v in S_MON])
        db = VGroup(*[b.dot(z(v), C_TUE) for v in S_TUE])
        ca, cb = a.cut(z(TH_MON)), b.cut(z(TH_TUE))
        ta = Text("0.315", font=MONO, font_size=24, color=C_THETA).next_to(ca, UP, buff=0.12)
        tb = Text("0.295", font=MONO, font_size=24, color=C_THETA).next_to(cb, UP, buff=0.12)
        with self.say("th_5"):
            self.clear_all(0.4)
            self.play(*[FadeIn(m) for m in (a.line, b.line, da, db, ca, cb, ta, tb)],
                      FadeIn(Text("Monday", font_size=26, color=C_MON).next_to(a, LEFT, buff=0.3)), FadeIn(Text("Tuesday", font_size=26, color=C_TUE).next_to(b, LEFT, buff=0.3)))
            self.play(ca.animate.move_to(a.at(z(THETA))), Transform(ta, Text("0.295", font=MONO, font_size=24, color=C_THETA).next_to(a.at(z(THETA)) + UP * 0.45, UP, buff=0.12)))
            drop = [d for d, v in zip(da, S_MON) if v >= THETA]
            assert len(drop) in (0, 1, 2)
            if drop:
                self.play(*[FadeOut(d, shift=DOWN * 0.4) for d in drop])
        c = HashLine(L, ends=False).move_to(DOWN * 1.0 + RIGHT * 0.9)
        with self.say("th_6"):
            dc = VGroup(*[c.dot(z(v), C_KMV) for v in UNION])
            self.play(FadeIn(c.line), FadeIn(c.cut(z(THETA))), FadeIn(Text("combined", font_size=26, color=C_KMV).next_to(c, LEFT, buff=0.3)))
            self.play(LaggedStart(*[TransformFromCopy((da[S_MON.index(v)] if v in S_MON else db[S_TUE.index(v)]), d) for v, d in zip(UNION, dc)], lag_ratio=0.08))
            f = MathTex(r"\frac{12}{0.295} \approx 40.7", font_size=44).move_to(DOWN * 2.05)
            self.play(Write(f))
        with self.say("th_7"):
            links = VGroup(*[DashedLine(a.at(z(v)), c.at(z(v)), color=C_BOTH, stroke_width=3) for v in COMMON])
            self.play(FadeIn(links), *[d.animate.set_color(C_BOTH if v in COMMON else GREY_D) for v, d in zip(UNION, dc)])
            f2 = MathTex(r"\frac{3}{0.295} \approx 10.2", font_size=44, color=C_BOTH).move_to(DOWN * 2.05)
            self.play(FadeOut(f, shift=LEFT), FadeIn(f2, shift=LEFT))

        def sk(name, col):
            return labeled_box(name, "sketch", col, width=2.3, height=1.05, font_size=26)

        with self.say("th_8"):
            self.clear_all(0.4)
            m, t = sk("Monday", C_MON).move_to(LEFT * 5.0 + UP * 1.5), sk("Tuesday", C_TUE).move_to(LEFT * 5.0 + DOWN * 0.5)
            op = pill("and", C_THETA, font_size=30).move_to(LEFT * 2.35 + UP * 0.5)
            r1 = sk("both days", C_BOTH).move_to(UP * 0.5 + RIGHT * 0.1)
            self.play(FadeIn(m), FadeIn(t))
            self.play(FadeIn(op), *[GrowArrow(Arrow(x.get_right(), op.get_left(), buff=0.12, color=C_DIM)) for x in (m, t)])
            self.play(GrowArrow(Arrow(op.get_right(), r1.get_left(), buff=0.1, color=C_DIM)), FadeIn(r1))
        with self.say("th_9"):
            w = sk("Wednesday", C_ITEM).move_to(RIGHT * 0.1 + DOWN * 1.4)
            o2 = pill("not", C_THETA, font_size=30).move_to(RIGHT * 2.75 + UP * 0.5)
            r2 = sk("answer", C_KMV).move_to(RIGHT * 5.2 + UP * 0.5)
            self.play(FadeIn(w), FadeIn(o2), GrowArrow(Arrow(r1.get_right(), o2.get_left(), buff=0.1, color=C_DIM)), GrowArrow(Arrow(w.get_right(), o2.get_corner(DL), buff=0.1, color=C_DIM)))
            self.play(GrowArrow(Arrow(o2.get_right(), r2.get_left(), buff=0.1, color=C_DIM)), FadeIn(r2))
        self.clear_all()


# ======================================================================
class S08Variants(NarratedScene):
    def construct(self):
        self.section_title(7, "The rest of the family")
        ln = HashLine(11.5).move_to(UP * 0.7)
        vs = sorted(H.values())[:16]
        z = 1000 / (vs[-1] * 1.12)
        pos = [v * z for v in vs]
        order = random.Random(2).sample(range(16), 16)
        with self.say("v_1"):
            self.play(FadeIn(Text("Fewer, bigger clean-ups", font_size=38, weight=BOLD, color=C_KMV).to_edge(UP, buff=0.5)))
            self.play(Create(ln.line))
            ds = {i: ln.dot(pos[i]) for i in order}
            self.play(LaggedStart(*[FadeIn(ds[i], shift=DOWN * 0.5) for i in order[:8]], lag_ratio=0.15))
            cnt = Text("8 = k", font_size=34, weight=BOLD).move_to(DOWN * 1.1)
            self.play(FadeIn(cnt), run_time=0.4)
        with self.say("v_2"):
            self.play(LaggedStart(*[FadeIn(ds[i], shift=DOWN * 0.5) for i in order[8:]], lag_ratio=0.15), Transform(cnt, Text("16 = 2k", font_size=34, weight=BOLD).move_to(cnt)), run_time=1.6)
            x = ln.cut(pos[-1] + 40)
            tl = MathTex(r"\theta", font_size=46, color=C_THETA).next_to(x, UP, buff=0.12)
            self.play(FadeIn(x), FadeIn(tl), run_time=0.5)
            self.play(VGroup(x, tl).animate.shift(ln.at((pos[7] + pos[8]) / 2) - x.get_center()), run_time=1.0)
            self.play(*[FadeOut(ds[i], shift=DOWN * 0.6) for i in range(8, 16)], Transform(cnt, Text("8 = k", font_size=34, weight=BOLD).move_to(cnt)))
        rows = VGroup(*[VGroup(chip(h, C_KMV, 30, 1.4, 0.62), fp_label(f"${s}", GOLD_C, 28, 1.2, 0.62)).arrange(RIGHT, buff=0.12) for h, s in zip(K8, SPEND)]).arrange(DOWN, buff=0.22).move_to(LEFT * 3 + UP * 0.35)
        with self.say("v_3"):
            self.clear_all(0.4)
            self.play(FadeIn(Text("Tuple sketch", font_size=38, weight=BOLD, color=GOLD_C).to_edge(UP, buff=0.5)), FadeIn(VGroup(*[r[0] for r in rows])))
            self.play(LaggedStart(*[FadeIn(r[1], shift=LEFT * 0.3) for r in rows], lag_ratio=0.2))
        with self.say("v_4"):
            f = MathTex(r"\frac{20 + 5 + 35 + 10}{\theta}", r"= \frac{70}{0.1} = \$700", font_size=46).move_to(RIGHT * 2.9 + UP * 0.4)
            self.play(Write(f), run_time=1.5)
            self.play(FadeIn(Text("(example with θ = 0.1)", font_size=24, color=C_DIM).next_to(f, DOWN, buff=0.45)))
        with self.say("v_5"):
            self.clear_all(0.4)
            self.play(FadeIn(Text("KMV with counters", font_size=38, weight=BOLD, color=C_ITEM).to_edge(UP, buff=0.5)))
            rs = VGroup(*[VGroup(chip(h, C_KMV, 30, 1.4, 0.62), fp_label(f"× {n}", C_ITEM, 28, 1.2, 0.62)).arrange(RIGHT, buff=0.12) for h, n in zip(K8, (3, 1, 2, 5))]).arrange(DOWN, buff=0.22).move_to(UP * 0.35)
            self.play(LaggedStart(*[FadeIn(r) for r in rs], lag_ratio=0.15))
            new = fp_label("× 0", C_FP, 28, 1.2, 0.62).move_to(rs[1][1])
            self.play(FadeIn(Text("− 1", font_size=32, color=C_FP, weight=BOLD).next_to(rs[1], RIGHT, buff=0.4)), Transform(rs[1][1], new))
        self.clear_all()


# ======================================================================
class S09ProsCons(NarratedScene):
    def construct(self):
        self.section_title(8, "Pros and cons")
        pros = ["Unions, overlaps, differences", "Simple, and quick to update", "Exact for small sets"]
        cons = ["~10× HyperLogLog's memory", "Small overlaps are still hard", "Basic version can't delete"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, font_size=26) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        crow = VGroup(*[bullet_row(t, False, font_size=26) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        ccol.move_to(UP * 0.35).align_to(RIGHT * 0.5, LEFT)
        pcol.align_to(LEFT * 6.3, LEFT).align_to(ccol, UP)
        divider = Line(UP * 2.7, DOWN * 2.2, color=C_DIM, stroke_width=2).move_to(RIGHT * 0.05 + UP * 0.25)
        with self.say("pc_1"):
            self.play(FadeIn(ph, shift=DOWN * 0.2), FadeIn(ch, shift=DOWN * 0.2), Create(divider))
        for k, (row, col) in enumerate([(r, C_NO) for r in prow] + [(r, C_FP) for r in crow]):
            with self.say(f"pc_{k + 2}"):
                if k == 3:
                    self.play(Indicate(ch, color=C_FP))
                self.play(FadeIn(row, shift=RIGHT * 0.3))
                self.play(Indicate(row[1], color=col, scale_factor=1.05))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S10Uses(NarratedScene):
    def construct(self):
        self.section_title(9, "Where it shines")
        with self.say("u_1"):
            cs = VGroup(*[Circle(1.25, color=c, fill_opacity=0.25).move_to(p) for c, p in ((C_MON, LEFT * 0.8 + UP * 1.1), (C_TUE, RIGHT * 0.8 + UP * 1.1), (C_THETA, DOWN * 0.25))])
            self.play(LaggedStart(*[FadeIn(c, scale=0.7) for c in cs], lag_ratio=0.3))
        with self.say("u_2"):
            self.clear_all(0.4)
            ps = VGroup(pill("likes football", C_MON, 30), pill("and", C_THETA, 26), pill("lives in Spain", C_TUE, 30), pill("not", C_THETA, 26), pill("saw the ad", C_FP, 30)).arrange(RIGHT, buff=0.3).move_to(UP * 1.3)
            for p in (ps[0], ps[1:3], ps[3:]):
                self.play(FadeIn(p, shift=UP * 0.2), run_time=0.8)
            ppl = VGroup(*[person_icon(C_KMV, 1.0) for _ in range(7)]).arrange(RIGHT, buff=0.35).move_to(DOWN * 0.9)
            self.play(GrowArrow(Arrow(ps.get_bottom(), ppl.get_top(), buff=0.25, color=C_DIM)), LaggedStart(*[FadeIn(p) for p in ppl], lag_ratio=0.1))
        with self.say("u_3"):
            self.clear_all(0.4)
            db = database_icon(BLUE_D, None, 1.6)
            tx = VGroup(Text("LinkedIn", font_size=44, weight=BOLD, color=C_ITEM), Text("theta sketches in Apache Pinot", font_size=28), Text("How many people will this ad reach?", font_size=28, color=C_DIM)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            VGroup(db, tx).arrange(RIGHT, buff=0.9).move_to(UP * 0.5)
            self.play(FadeIn(db), FadeIn(tx[0]))
            self.play(FadeIn(tx[1:], shift=UP * 0.2))
        with self.say("u_4"):
            self.clear_all(0.4)
            j = VGroup(*[person_icon(C_MON, 1.0) for _ in range(10)]).arrange(RIGHT, buff=0.35).move_to(UP * 1.5 + RIGHT * 1.0)
            f = VGroup(*[p.copy() for p in j]).shift(DOWN * 2.0)
            lj, lf = Text("January", font_size=30, color=C_MON).next_to(j, LEFT, buff=0.5), Text("February", font_size=30, color=C_BOTH)
            lf.next_to(f, LEFT, buff=0.5)
            self.play(FadeIn(lj), LaggedStart(*[FadeIn(p) for p in j], lag_ratio=0.06))
            self.play(FadeIn(lf), *[TransformFromCopy(a, b.set_color(C_BOTH) if i in (0, 2, 3, 6, 8, 9) else b.set_color(GREY_D).set_opacity(0.3)) for i, (a, b) in enumerate(zip(j, f))])
        with self.say("u_5"):
            self.clear_all(0.4)
            days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            bx = VGroup(*[labeled_box(d, None, C_KMV, 1.3, 0.9, 26) for d in days]).arrange(RIGHT, buff=0.25).move_to(UP * 1.6)
            self.play(LaggedStart(*[FadeIn(b) for b in bx], lag_ratio=0.1))
            res = labeled_box("this week", None, C_THETA, 5.0, 1.0, 30).move_to(DOWN * 1.2)
            self.play(*[GrowArrow(Arrow(b.get_bottom(), res.get_top() + RIGHT * 0.65 * (i - 3), buff=0.15, color=C_DIM, stroke_width=3)) for i, b in enumerate(bx)])
            self.play(FadeIn(res))
        with self.say("u_6"):
            self.clear_all(0.4)
            c = chips(K8, lambda h: C_BOTH if h in IN_BOTH else GREY_C).move_to(UP * 1.0)
            self.play(FadeIn(c))
            self.play(*[c[K8.index(h)].animate.shift(UP * 0.2) for h in IN_BOTH])
            self.play(FadeIn(Text("2 of 8 shared:  about 25% alike", font_size=34, weight=BOLD, color=C_BOTH).move_to(DOWN * 0.6)))
        self.clear_all()


# ======================================================================
class S11NotUse(NarratedScene):
    def construct(self):
        self.section_title(10, "When not to use it")
        items = [("Only totals and unions", "HyperLogLog"), ("Tiny group in a huge one", "expect big errors"),
                 ("How often each item appeared", "Count-Min sketch"), ("Was this item seen?", "Bloom filter"),
                 ("The number must be exact", "count exactly")]
        rows = VGroup(*[VGroup(cross_mark(scale=0.7), Text(a, font_size=28), Text("→ " + b, font_size=24, color=C_DIM)).arrange(RIGHT, buff=0.3)
                        for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        col_x = max(r[1].get_right()[0] for r in rows) + 0.4
        for r in rows:
            r[2].move_to(r[1], coor_mask=[0, 1, 0]).align_to([col_x, 0, 0], LEFT)
        rows.move_to(DOWN * 0.05)
        with self.say("n_1"):
            self.play(Write(Text("The wrong tool when…", font_size=40, color=C_FP).to_edge(UP, buff=0.45)))
        for i in range(len(items)):
            with self.say(f"n_{i + 2}"):
                self.play(FadeIn(rows[i][:2], shift=RIGHT * 0.3))
                self.play(FadeIn(rows[i][2]))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S12Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_KMV)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))
        ln = HashLine(11).move_to(UP * 0.9)
        vs = sorted(H.values())
        ds = VGroup(*[ln.dot(v, C_ITEM) for v in vs])
        with self.say("s_2"):
            self.play(Create(ln), LaggedStart(*[FadeIn(d, shift=DOWN * 0.4) for d in ds], lag_ratio=0.03))
            bd = ln.band(0, K8[-1] + 8)
            self.play(FadeIn(bd), ds[:8].animate.set_color(C_KMV), ds[8:].animate.set_color(GREY_D))
        with self.say("s_3"):
            f = MathTex(r"\frac{k-1}{U_k}", font_size=56, color=C_KMV).move_to(DOWN * 1.1)
            self.play(Write(f), Indicate(ds[:8], color=C_MAYBE, scale_factor=1.05))
        with self.say("s_4"):
            self.play(*[FadeOut(m) for m in (ln, ds, bd, f)], run_time=0.4)
            c = chips(K8, side_color).move_to(UP * 0.8)
            self.play(FadeIn(c))
            key = VGroup(*[Text(t, font_size=28, color=q) for t, q in (("Monday only", C_MON), ("both", C_BOTH), ("Tuesday only", C_TUE))]).arrange(RIGHT, buff=0.9).move_to(DOWN * 0.5)
            self.play(FadeIn(key, shift=UP * 0.2))
        with self.say("s_5"):
            self.play(FadeOut(c), FadeOut(key), run_time=0.4)
            f = MathTex(r"\frac{\text{hashes below } \theta}{\theta}", font_size=64, color=C_THETA).move_to(UP * 0.4)
            self.play(Write(f))
        with self.say("s_6"):
            self.clear_all(0.4)
            for k, (a, b, c) in enumerate([("just the total", "HyperLogLog", C_HLL), ("how groups overlap", "KMV or theta", C_KMV)]):
                y = 1.1 - 1.4 * k
                p = pill(a, c, font_size=30)
                p.move_to([-0.6 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=36, weight=BOLD, color=c).move_to([0.0, y, 0], aligned_edge=LEFT)))
        with self.say("s_7"):
            self.clear_all(0.4)
            ln = HashLine(7, ends=False).move_to(DOWN * 1.0)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)), Create(ln),
                      *[FadeIn(ln.dot(v, C_KMV if v in K8 else GREY_D)) for v in vs])
        self.wait(1)
        self.clear_all()
