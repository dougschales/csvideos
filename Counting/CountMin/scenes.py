"""The Count-Min sketch and its newer variants: history, how they work, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import math

from manim import *

from common import *
from sketch import COUNTS, D, W, cells, count_min, load_simulation, query, salsa_add, stream

# ---------------------------------------------------------------- example data
STREAM = stream()
EMPTY = [[0] * W for _ in range(D)]
FINAL = count_min(STREAM)
FINAL_CU = count_min(STREAM, conservative=True)
SERVER_A, SERVER_B = STREAM[:14], STREAM[14:]
SIM = load_simulation()
RARE = (3, 62)  # the rare item pointed out in the scatter plot
EPS, DELTA = 0.001, 0.01
WIDTH, DEPTH = math.ceil(math.e / EPS), math.ceil(math.log(1 / DELTA))


def readings(t, item):
    return [t[r][c] for r, c in enumerate(cells(item))]


# Sanity checks for the numbers spoken in the narration.
assert len(STREAM) == 27 and len(COUNTS) == 8 and STREAM[:2] == ["tea", "milk"]
assert (COUNTS["tea"], COUNTS["milk"], COUNTS["plum"]) == (9, 5, 1)
assert cells("tea")[1] == cells("milk")[1] and FINAL[1][cells("tea")[1]] == 14
assert readings(count_min(STREAM[:2]), "milk") == [1, 2, 1]
assert readings(count_min(STREAM[:1]), "milk") == [0, 1, 0]
assert readings(FINAL, "tea") == [11, 14, 9] and readings(FINAL, "plum") == [6, 6, 5]
assert [w for w in COUNTS if query(FINAL, w) != COUNTS[w]] == ["plum"]
assert [w for w in COUNTS if query(FINAL_CU, w) != COUNTS[w]] == ["plum"] and query(FINAL_CU, "plum") == 2
assert [[a + b for a, b in zip(x, y)] for x, y in zip(count_min(SERVER_A), count_min(SERVER_B))] == FINAL
assert (WIDTH, DEPTH) == (2719, 5) and WIDTH * DEPTH * 4 == 54380
assert SIM["N"] == 1_000_000 and round(SIM["distinct"], -3) == 81_000 and SIM["bytes"] == 64 * 1024
assert [round(SIM["mean_error"][k], n) for k, n in (("cm", 0), ("cu", 0), ("salsa", 0), ("elastic", 1))] == [61, 34, 10, 8.5]
assert SIM["under"] == {"cm": 0, "cu": 0, "salsa": 0, "elastic": 51}
assert list(RARE) in SIM["points"]
_v, _l = [12, 3, 255, 9], [0] * 4
salsa_add(_v, _l, 2)
assert _v[2] == 256 and _l == [0, 0, 1, 1]


def word(name, font_size=30, color=C_ITEM):
    return pill(name, color, font_size=font_size)


def drops(src, grid, item):
    """One arrow per row from the item to its counter."""
    return VGroup(*[Arrow(src.get_bottom(), grid.cells[r][c].get_top(), buff=0.06, color=C_ROWS[r], stroke_width=4,
                          tip_length=0.18, max_tip_length_to_length_ratio=0.5) for r, c in enumerate(cells(item))])


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Count-Min Sketch", font_size=80, weight=BOLD)
        sub = Text("Counting millions of things in tens of kilobytes", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        VGroup(title, sub).move_to(UP * 1.6)
        g = CounterGrid(FINAL, cell=0.6, font_size=22, labels=False, row_gap=0.1).next_to(sub, DOWN, buff=0.6)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(LaggedStart(*[FadeIn(VGroup(c, n), scale=1.3) for cr, nr in zip(g.cells, g.nums)
                                for c, n in zip(cr, nr)], lag_ratio=0.05), run_time=1.4)
        self.wait(1.2)
        self.play(FadeOut(VGroup(title, sub, g)))

        with self.say("intro_1"):
            box = RoundedRectangle(corner_radius=0.35, width=8, height=0.9, stroke_color=C_DIM).move_to(UP * 2.0)
            lens = VGroup(Circle(0.14, color=C_DIM, stroke_width=4), Line(DR * 0.1, DR * 0.26, color=C_DIM, stroke_width=4))
            lens.move_to(box.get_left() + RIGHT * 0.5)
            self.play(Create(box), FadeIn(lens), run_time=0.6)
            ws = ["tea", "milk", "tea", "rice", "tea"]
            row = VGroup(*[word(w) for w in ws]).arrange(RIGHT, buff=0.4).move_to(UP * 0.4)
            for w, p in zip(ws, row):
                t = Text(w, font_size=32).move_to(box).align_to(box.get_left() + RIGHT * 0.95, LEFT)
                self.play(FadeIn(t), run_time=0.25)
                self.play(ReplacementTransform(t, p), run_time=0.45)
            q = VGroup(*[Text(s, font_size=34, color=C_MAYBE) for s in ("tea: ?", "milk: ?", "rice: ?")])
            q.arrange(RIGHT, buff=1.2).move_to(DOWN * 1.2)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in q], lag_ratio=0.2))

        with self.say("intro_2"):
            self.clear_all(0.4)
            ex = Text("exact: a name and a counter each", font_size=30, color=C_FP).move_to(UP * 2.4 + LEFT * 3.3)
            big = Rectangle(width=4.4, height=3.2, stroke_color=C_FP, fill_color=C_FP, fill_opacity=0.25)
            big.next_to(ex, DOWN, buff=0.35)
            bl = Text("16 GB", font_size=52, weight=BOLD).move_to(big)
            bn = Text("1,000,000,000 × 16 bytes", font_size=22, color=C_DIM).next_to(bl, DOWN, buff=0.2)
            self.play(FadeIn(ex))
            self.play(GrowFromEdge(big, DOWN), run_time=1.2)
            self.play(FadeIn(bl), FadeIn(bn))

        with self.say("intro_3"):
            hl = Text("Count-Min sketch", font_size=30, color=C_CM).move_to(UP * 2.4 + RIGHT * 3.4)
            dot = Square(0.06, stroke_width=0, fill_color=C_CM, fill_opacity=1).move_to([3.4, big.get_y() + 0.5, 0])
            ring = Circle(0.3, color=C_CM, stroke_width=3).move_to(dot)
            ns = Text("(not to scale: really far smaller)", font_size=18, color=C_DIM).next_to(ring, UP, buff=0.2)
            kb = Text("54 KB", font_size=52, weight=BOLD).next_to(ring, DOWN, buff=0.3)
            er = VGroup(Text("overshoots by at most 0.1% of all traffic,", font_size=20, color=C_DIM),
                        Text("99% of the time", font_size=20, color=C_DIM)).arrange(DOWN, buff=0.1).next_to(kb, DOWN, buff=0.25)
            self.play(FadeIn(hl), FadeIn(dot), Create(ring), FadeIn(ns))
            self.play(FadeIn(kb), FadeIn(er))

        with self.say("intro_4"):
            self.clear_all(0.4)
            rows = VGroup(*[VGroup(Text(a, font_size=34, color=c, weight=BOLD), Text(b, font_size=32)) for a, b, c in
                            (("Bloom filter", "Have I seen it?", C_FILTER), ("HyperLogLog", "How many different ones?", C_ITEM),
                             ("Count-Min", "How often?", C_CM))])
            for i, r in enumerate(rows):
                r[0].move_to([0, 2.0 - 1.3 * i, 0]).align_to([-0.8, 0, 0], RIGHT)
                r[1].move_to([0, 2.0 - 1.3 * i, 0]).align_to([0, 0, 0], LEFT)
                self.play(FadeIn(r, shift=UP * 0.2), run_time=0.9)
            self.play(Create(SurroundingRectangle(rows[2], color=C_CM, buff=0.3, corner_radius=0.15)))

        with self.say("intro_5"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "How accurate it is", "Newer designs: Elastic Sketch and SALSA",
                      "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(f"{i + 1}", font_size=28, color=C_CM, weight=BOLD),
                                   Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                            for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def paper(self, year, name, authors, venue, color=C_CM):
        y = Text(year, font_size=72, weight=BOLD, color=color)
        n = VGroup(*[Text(s, font_size=36, weight=BOLD) for s in name.split("\n")]).arrange(DOWN, buff=0.15)
        a = Text(authors, font_size=26, color=C_DIM)
        v = Text(venue, font_size=20, color=C_DIM)
        return VGroup(y, n, a, v).arrange(DOWN, buff=0.35).move_to(UP * 0.5)

    def construct(self):
        self.section_title(1, "A little history")

        with self.say("hist_1"):
            pipe = Rectangle(width=13, height=1.3, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.12).move_to(UP * 1.2)
            dots = VGroup(*[Dot([-7.5 - (i * 0.37) % 9, 1.2 + 0.5 * math.sin(i * 2.4), 0], radius=0.07, color=C_ITEM)
                            for i in range(60)])
            db = database_icon(C_DIM, scale=0.9).move_to(DOWN * 1.2 + LEFT * 2.5)
            no = VGroup(Text("too much to store", font_size=30), cross_mark()).arrange(RIGHT, buff=0.3).next_to(db, RIGHT, buff=0.6)
            self.play(FadeIn(pipe), run_time=0.4)
            self.play(dots.animate(rate_func=linear).shift(RIGHT * 17), FadeIn(db), FadeIn(no), run_time=5)

        with self.say("hist_2"):
            self.clear_all(0.4)
            c = self.paper("2002", "Finding Frequent Items\nin Data Streams", "Moses Charikar, Kevin Chen, Martin Farach-Colton",
                           "ICALP 2002 · the Count Sketch", C_FILTER)
            self.play(FadeIn(c[0], scale=1.3))
            self.play(FadeIn(c[1:], shift=UP * 0.2))

        with self.say("hist_3"):
            c2 = self.paper("2002", "New Directions in Traffic\nMeasurement and Accounting", "Cristian Estan, George Varghese",
                            "ACM SIGCOMM 2002", C_CU)
            self.play(FadeOut(c, shift=LEFT), FadeIn(c2, shift=LEFT))

        with self.say("hist_4"):
            c3 = self.paper("2005", "An Improved Data Stream Summary:\nThe Count-Min Sketch and its Applications",
                            "Graham Cormode, S. Muthukrishnan", "Journal of Algorithms · first presented at LATIN 2004")
            self.play(FadeOut(c2, shift=LEFT), FadeIn(c3, shift=LEFT))
            self.play(Indicate(c3[0], color=C_MAYBE))

        with self.say("hist_5"):
            self.clear_all(0.4)
            nm = Text("Count-Min", font_size=88, weight=BOLD).move_to(UP * 1.2)
            nm[:5].set_color(C_ITEM)
            nm[6:].set_color(C_CM)
            t1 = Text("insert: +1", font_size=34, color=C_ITEM).move_to(LEFT * 2.2 + DOWN * 0.5)
            t2 = Text("query: smallest", font_size=34, color=C_CM).move_to(RIGHT * 2.2 + DOWN * 0.5)
            self.play(Write(nm))
            self.play(FadeIn(t1, shift=UP * 0.2))
            self.play(FadeIn(t2, shift=UP * 0.2))

        with self.say("hist_6"):
            self.clear_all(0.4)
            line = Line(LEFT * 6.2, RIGHT * 6.2, color=C_DIM, stroke_width=3).move_to(UP * 0.1)
            ev = [("2002", "Count Sketch", C_FILTER), ("2002", "Conservative update", C_CU), ("2004", "Count-Min", C_CM),
                  ("2018", "Elastic Sketch", C_ELASTIC), ("2019", "Learned sketches", C_DIM), ("2021", "SALSA", C_SALSA)]
            marks = VGroup()
            for k, (y, n, col) in enumerate(ev):
                d = Dot(line.point_from_proportion((k + 0.5) / len(ev)), color=col, radius=0.09)
                up = k % 2 == 0
                lab = VGroup(Text(y, font_size=24, color=col), Text(n, font_size=24, color=col))
                lab.arrange(DOWN if up else UP, buff=0.08).next_to(d, UP if up else DOWN, buff=0.3)
                marks.add(VGroup(d, lab))
            self.play(Create(line))
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in marks], lag_ratio=0.3, run_time=3))
            self.play(*[Indicate(marks[k], color=ev[k][2]) for k in (3, 4, 5)])
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The idea: share the counters")

        with self.say("id_1"):
            t = Text("exact counting", font_size=30, color=C_DIM).move_to(UP * 2.9)
            self.play(FadeIn(t), run_time=0.4)
            rows = VGroup()
            for i, (w, n) in enumerate(COUNTS.items()):
                a = Rectangle(width=2.4, height=0.5, stroke_color=C_DIM, stroke_width=2).move_to([-1.0, 2.2 - 0.52 * i, 0])
                b = Rectangle(width=1.2, height=0.5, stroke_color=C_DIM, stroke_width=2).next_to(a, RIGHT, buff=0)
                rows.add(VGroup(a, b, Text(w, font_size=24, color=C_ITEM).move_to(a),
                                Text(str(n), font=MONO, font_size=24).move_to(b)))
            self.play(LaggedStart(*[FadeIn(r, shift=DOWN * 0.2) for r in rows], lag_ratio=0.5), run_time=3.5)
            more = Text("⋮", font_size=36, color=C_FP).next_to(rows, DOWN, buff=0.08)
            g = Text("keeps growing", font_size=28, color=C_FP).next_to(rows, RIGHT, buff=0.6)
            self.play(FadeIn(more), FadeIn(g))

        with self.say("id_2"):
            self.clear_all(0.4)
            g = CounterGrid([[0] * W], cell=1.0, font_size=38, labels=False).move_to(DOWN * 1.0)
            lab = Text("8 counters, no names", font_size=28, color=C_DIM).next_to(g, DOWN, buff=0.35)
            self.play(LaggedStart(*[FadeIn(VGroup(c, n), shift=UP * 0.2) for c, n in zip(g.cells[0], g.nums[0])], lag_ratio=0.1))
            self.play(FadeIn(lab))

        col = cells("tea")[1]
        with self.say("id_3"):
            tea = word("tea", 36).move_to(LEFT * 4.5 + UP * 2.2)
            hb = labeled_box("hash", color=C_ROWS[1], width=1.8, height=1.0).move_to(LEFT * 1.4 + UP * 2.2)
            a1 = Arrow(tea.get_right(), hb.get_left(), buff=0.1, color=C_DIM, stroke_width=4)
            a2 = Arrow(hb.get_bottom(), g.cells[0][col].get_top(), buff=0.1, color=C_ROWS[1], stroke_width=5)
            self.play(FadeIn(tea), GrowArrow(a1), FadeIn(hb))
            self.play(GrowArrow(a2), g.mark(0, col))

        def pump(n0, n1, t):
            for v in range(n0 + 1, n1 + 1):
                self.play(g.set_value(0, col, v), run_time=t)

        with self.say("id_4"):
            n1 = Text("× 9", font_size=32, color=C_ITEM).next_to(tea, DOWN, buff=0.2)
            self.play(FadeIn(n1), run_time=0.4)
            pump(0, 9, 0.25)
            ck = check_mark().next_to(g.cells[0][col], UP, buff=0.2).shift(RIGHT * 0.75)
            self.play(FadeIn(ck))

        with self.say("id_5"):
            milk = word("milk", 36, C_ELASTIC).move_to(RIGHT * 2.6 + UP * 2.2)
            a3 = Arrow(milk.get_left(), hb.get_right(), buff=0.1, color=C_DIM, stroke_width=4)
            n2 = Text("× 5", font_size=32, color=C_ELASTIC).next_to(milk, DOWN, buff=0.2)
            self.play(FadeOut(ck), FadeIn(milk), GrowArrow(a3), FadeIn(n2))
            pump(9, 14, 0.35)

        with self.say("id_6"):
            wr = VGroup(VGroup(Text("tea: 14?", font_size=30), cross_mark(scale=0.8)).arrange(RIGHT, buff=0.25),
                        VGroup(Text("milk: 14?", font_size=30), cross_mark(scale=0.8)).arrange(RIGHT, buff=0.25))
            wr.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(RIGHT * 4.6 + UP * 0.6)
            self.play(g.mark(0, col, C_FP), FadeIn(wr))
            self.play(Wiggle(g.nums[0][col]))

        with self.say("id_7"):
            self.clear_all(0.4)
            tb = Rectangle(width=1.5, height=1.8, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.7).move_to(DOWN * 1.0)
            ob = Rectangle(width=1.5, height=1.0, stroke_width=0, fill_color=C_FP, fill_opacity=0.6).next_to(tb, UP, buff=0)
            l1 = Text("true count: 9", font_size=30, color=C_ITEM).next_to(tb, LEFT, buff=0.5)
            l2 = Text("other items: +5", font_size=30, color=C_FP).next_to(ob, RIGHT, buff=0.5)
            f = MathTex(r"\text{counter} \;\ge\; \text{true count}", font_size=48, color=C_MAYBE).move_to(UP * 2.3)
            self.play(GrowFromEdge(tb, DOWN), FadeIn(l1))
            self.play(GrowFromEdge(ob, DOWN), FadeIn(l2))
            self.play(Write(f))

        with self.say("id_8"):
            self.clear_all(0.4)
            g = CounterGrid(EMPTY, cell=0.7).move_to(DOWN * 0.7 + RIGHT * 0.5)
            t, m = word("tea").move_to(LEFT * 1.0 + UP * 2.4), word("milk", color=C_ELASTIC).move_to(RIGHT * 2.0 + UP * 2.4)
            self.play(FadeIn(g), FadeIn(t), FadeIn(m))
            for r in (1, 0, 2):
                a, b = cells("tea")[r], cells("milk")[r]
                if a == b:
                    self.play(g.cells[r][a].animate.set_fill(C_FP, 0.5).set_stroke(C_FP, 5))
                else:
                    self.play(g.cells[r][a].animate.set_fill(C_ITEM, 0.5).set_stroke(C_ITEM, 5),
                              g.cells[r][b].animate.set_fill(C_ELASTIC, 0.5).set_stroke(C_ELASTIC, 5))
            ok = VGroup(Text("separate", font_size=24, color=C_NO).next_to(g.cells[0], RIGHT, buff=0.3),
                        Text("collision", font_size=24, color=C_FP).next_to(g.cells[1], RIGHT, buff=0.3),
                        Text("separate", font_size=24, color=C_NO).next_to(g.cells[2], RIGHT, buff=0.3))
            self.play(FadeIn(ok))
        self.clear_all()


# ======================================================================
class S04Sketch(NarratedScene):
    def construct(self):
        self.section_title(3, "The sketch, step by step")
        g = CounterGrid(EMPTY).move_to(DOWN * 0.75 + LEFT * 0.4)
        top = UP * 2.6 + LEFT * 0.1

        with self.say("sk_1"):
            self.play(LaggedStart(*[FadeIn(VGroup(g.labels[r], g.cells[r], g.nums[r]), shift=UP * 0.2) for r in range(D)],
                                  lag_ratio=0.4), run_time=2)

        def insert(name, t):
            p = word(name, 34).move_to(top)
            ar = drops(p, g, name)
            self.play(FadeIn(p, shift=DOWN * 0.2))
            for r, c in enumerate(cells(name)):
                self.play(GrowArrow(ar[r]), g.mark(r, c, C_ROWS[r]), run_time=0.6)
                self.play(g.set_value(r, c, t[r][c]), run_time=0.4)
            return VGroup(p, ar)

        def clear_marks(name):
            return [g.unmark(r, c) for r, c in enumerate(cells(name))]

        with self.say("sk_2"):
            cur = insert("tea", count_min(STREAM[:1]))
        with self.say("sk_3"):
            self.play(FadeOut(cur), *clear_marks("tea"), run_time=0.5)
            cur = insert("milk", count_min(STREAM[:2]))
            self.play(Indicate(g.nums[1][cells("milk")[1]], color=C_FP, scale_factor=1.6))

        def ask(name, table):
            """Show the query, highlight the counters, list the readings."""
            vals = readings(table, name)
            p = word(f"{name}?", 34, C_MAYBE).move_to(top)
            cs = cells(name)
            self.play(FadeIn(p), *[g.mark(r, c) for r, c in enumerate(cs)])
            nums = VGroup(*[Text(str(v), font=MONO, font_size=34, weight=BOLD).move_to([5.0, g.cells[r].get_y(), 0])
                            for r, v in enumerate(vals)])
            self.play(LaggedStart(*[TransformFromCopy(g.nums[r][c], nums[r]) for r, c in enumerate(cs)], lag_ratio=0.4), run_time=1.6)
            return p, nums, vals

        def pick(nums, vals, good):
            i = vals.index(min(vals))
            m = Text(f"min = {vals[i]}", font_size=36, weight=BOLD, color=C_NO if good else C_FP).move_to([4.9, 2.6, 0])
            box = SurroundingRectangle(nums[i], color=C_NO if good else C_FP, buff=0.15)
            self.play(Create(box), FadeIn(m, shift=UP * 0.2))
            mk = (check_mark if good else cross_mark)(scale=0.9).next_to(m, LEFT, buff=0.3)
            self.play(FadeIn(mk))
            return VGroup(box, m, mk)

        with self.say("sk_4"):
            self.play(FadeOut(cur), *clear_marks("milk"), run_time=0.5)
            p, nums, vals = ask("milk", count_min(STREAM[:2]))
        with self.say("sk_5"):
            res = pick(nums, vals, True)

        with self.say("sk_6"):
            self.play(FadeOut(VGroup(p, nums, res)), *clear_marks("milk"), run_time=0.5)
            cnt = Text("searches: 2", font_size=28, color=C_DIM).move_to([4.4, 2.6, 0])
            self.play(FadeIn(cnt), run_time=0.3)
            for n in range(3, len(STREAM) + 1):
                w = STREAM[n - 1]
                pl = word(w).move_to(top)
                self.add(pl)
                self.play(*g.set_all(count_min(STREAM[:n])),
                          Transform(cnt, Text(f"searches: {n}", font_size=28, color=C_DIM).move_to(cnt)),
                          run_time=0.55 if n < 7 else 0.2)
                self.remove(pl)
            self.wait(1)

        with self.say("sk_7"):
            self.play(FadeOut(cnt), run_time=0.3)
            p, nums, vals = ask("tea", FINAL)
            res = pick(nums, vals, True)
        with self.say("sk_8"):
            self.play(FadeOut(VGroup(p, nums, res)), *clear_marks("tea"), run_time=0.5)
            p, nums, vals = ask("plum", FINAL)
            res = pick(nums, vals, False)
            tr = Text("true count: 1", font_size=26, color=C_DIM).next_to(p, LEFT, buff=0.7)
            self.play(FadeIn(tr))

        with self.say("sk_9"):
            self.clear_all(0.4)
            hd = ("word", "true", "estimate")
            xs = (-2.6, 0, 2.6)
            tab = VGroup(VGroup(*[Text(h, font_size=24, color=C_DIM).move_to([x, 2.8, 0]) for h, x in zip(hd, xs)]))
            for i, (w, n) in enumerate(COUNTS.items()):
                e, y = query(FINAL, w), 2.2 - 0.55 * i
                r = VGroup(Text(w, font_size=28, color=C_ITEM), Text(str(n), font=MONO, font_size=28),
                           Text(str(e), font=MONO, font_size=28, weight=BOLD, color=C_NO if e == n else C_FP))
                for o, x in zip(r, xs):
                    o.move_to([x, y, 0])
                tab.add(r)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in tab], lag_ratio=0.25), run_time=2.5)
            self.play(Create(SurroundingRectangle(tab[-1], color=C_FP, buff=0.14)))
        self.clear_all()


# ======================================================================
class S05Error(NarratedScene):
    def construct(self):
        self.section_title(4, "How accurate is it?")
        g = CounterGrid([[0] * 10 for _ in range(4)], cell=0.55, font_size=2, labels=False, row_gap=0.08).move_to(UP * 0.9)
        g.nums.set_opacity(0)

        with self.say("er_1"):
            self.play(FadeIn(g.cells))
            bw, bd = Brace(g.cells, UP, color=C_CM), Brace(g.cells, LEFT, color=C_FILTER)
            tw = Text("width w", font_size=30, color=C_CM).next_to(bw, UP, buff=0.1)
            td = Text("depth d", font_size=30, color=C_FILTER).next_to(bd, LEFT, buff=0.15)
            self.play(GrowFromCenter(bw), FadeIn(tw))
            self.play(GrowFromCenter(bd), FadeIn(td))

        with self.say("er_2"):
            f1 = MathTex(r"\text{average extra in one counter} \approx \frac{N}{w}", font_size=42, color=C_CM).move_to(DOWN * 1.4)
            self.play(*[c.animate.set_fill(C_CM, 0.35) for c in g.cells[1]], Write(f1))

        with self.say("er_3"):
            f2 = MathTex(r"\Pr[\text{all } d \text{ rows unlucky}] = p \cdot p \cdots p = p^d", font_size=42, color=C_FILTER).move_to(DOWN * 1.4)
            self.play(FadeOut(f1), *[c.animate.set_fill(C_CM, 0) for c in g.cells[1]], run_time=0.5)
            self.play(LaggedStart(*[row[c].animate.set_fill(C_FP, 0.6) for row, c in zip(g.cells, (2, 7, 4, 8))], lag_ratio=0.4), Write(f2))

        with self.say("er_4"):
            self.clear_all(0.4)
            l1 = MathTex(r"\text{true} \;\le\; \text{estimate}", r"\quad\text{always}", font_size=48).move_to(UP * 1.9)
            l2 = MathTex(r"\text{estimate} \;\le\; \text{true} + \varepsilon N", r"\quad\text{with probability} \ge 1-\delta", font_size=48).move_to(UP * 0.7)
            l1[1].set_color(C_NO)
            l2[1].set_color(C_MAYBE)
            self.play(Write(l1))
            self.play(Write(l2))
            s = MathTex(r"w = \left\lceil \frac{e}{\varepsilon} \right\rceil", r"\qquad d = \left\lceil \ln \frac{1}{\delta} \right\rceil", font_size=48).move_to(DOWN * 1.2)
            s[0].set_color(C_CM)
            s[1].set_color(C_FILTER)
            self.play(FadeIn(s, shift=UP * 0.2))

        with self.say("er_5"):
            self.play(FadeOut(l1), FadeOut(l2), s.animate.move_to(UP * 2.1), run_time=0.6)
            e = MathTex(r"\varepsilon = 0.001,\; \delta = 0.01", font_size=40, color=C_DIM).move_to(UP * 0.9)
            r = VGroup(Text(f"{WIDTH:,} columns", font_size=36, color=C_CM), Text("×", font_size=36),
                       Text(f"{DEPTH} rows", font_size=36, color=C_FILTER), Text("×", font_size=36),
                       Text("4 bytes", font_size=36)).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.2)
            k = Text("≈ 54 KB", font_size=56, weight=BOLD, color=C_MAYBE).move_to(DOWN * 1.4)
            self.play(FadeIn(e))
            self.play(FadeIn(r, shift=UP * 0.2))
            self.play(FadeIn(k, scale=1.2))

        with self.say("er_6"):
            self.play(FadeOut(VGroup(e, r, k)), run_time=0.4)
            b1 = bullet_row("number of different items: not in the formula", True, 30)
            b2 = bullet_row("half the error: only 2× the memory", True, 30)
            b3 = Text("(HyperLogLog needs 4×)", font_size=24, color=C_DIM)
            VGroup(b1, b2).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(DOWN * 0.1)
            b3.next_to(b2, DOWN, buff=0.25)
            self.play(FadeIn(b1, shift=RIGHT * 0.2))
            self.wait(1.5)
            self.play(FadeIn(b2, shift=RIGHT * 0.2), FadeIn(b3))

        with self.say("er_7"):
            self.clear_all(0.4)
            t = Text("same possible error, very different meaning", font_size=28, color=C_DIM).move_to(UP * 2.7)
            pop = Rectangle(width=8, height=0.7, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.75)
            rare = Rectangle(width=0.12, height=0.7, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.75)
            pop.move_to(UP * 1.2).align_to([-4.2, 0, 0], LEFT)
            rare.move_to(DOWN * 0.8).align_to([-4.2, 0, 0], LEFT)
            errs = [Rectangle(width=0.9, height=0.7, stroke_width=0, fill_color=C_FP, fill_opacity=0.75).next_to(x, RIGHT, buff=0)
                    for x in (pop, rare)]
            lp = Text("popular", font_size=28).next_to(pop, LEFT, buff=0.3)
            lr = Text("rare", font_size=28).next_to(rare, LEFT, buff=0.3)
            le = Text("+ εN", font_size=26, color=C_FP).next_to(errs[1], RIGHT, buff=0.25)
            self.play(FadeIn(t), FadeIn(lp), GrowFromEdge(pop, LEFT), FadeIn(lr), GrowFromEdge(rare, LEFT))
            self.play(*[GrowFromEdge(x, LEFT) for x in errs], FadeIn(le))

        with self.say("er_8"):
            self.clear_all(0.4)
            ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1], x_length=8.4, y_length=4.5, tips=False,
                      axis_config={"color": C_DIM}).move_to(UP * 0.6 + RIGHT * 0.3)
            lab = VGroup(*[Text(f"{10 ** v:,}", font_size=18, color=C_DIM).next_to(ax.c2p(v, 0), DOWN, buff=0.13) for v in range(6)],
                         *[Text(f"{10 ** v:,}", font_size=18, color=C_DIM).next_to(ax.c2p(0, v), LEFT, buff=0.13) for v in range(1, 6)])
            xt = Text("true count", font_size=22, color=C_DIM).next_to(ax, DOWN, buff=0.42)
            yt = Text("estimate", font_size=22, color=C_DIM).rotate(PI / 2).next_to(ax, LEFT, buff=0.85)
            diag = DashedLine(ax.c2p(0, 0), ax.c2p(5, 5), color=C_NO, stroke_width=3)
            dl = Text("perfect", font_size=22, color=C_NO).move_to(ax.c2p(4.1, 2.75))
            self.play(Create(ax), FadeIn(lab), FadeIn(xt), FadeIn(yt), Create(diag), FadeIn(dl))

            def pt(p):
                return ax.c2p(math.log10(p[0]), math.log10(p[1]))
            ds = VGroup(*[Dot(pt(p), radius=0.05, color=C_CM) for p in SIM["points"]])
            self.play(LaggedStart(*[FadeIn(d, scale=2) for d in ds], lag_ratio=0.02), run_time=3)
            big = Ellipse(width=3.2, height=0.75, color=C_MAYBE).rotate(math.atan2(4.5, 8.4)).move_to(ax.c2p(4.1, 4.1))
            self.play(Create(big))

        with self.say("er_9"):
            tgt = Circle(0.16, color=C_FP, stroke_width=4).move_to(pt(RARE))
            tl = Text(f"seen {RARE[0]} times, estimate {RARE[1]}", font_size=24, color=C_FP).move_to(ax.c2p(1.6, 3.5))
            ar = Arrow(tl.get_bottom(), tgt.get_top(), buff=0.08, color=C_FP, stroke_width=4)
            self.play(FadeOut(big), Create(tgt), FadeIn(tl), GrowArrow(ar))
        self.clear_all()


# ======================================================================
class S06Merge(NarratedScene):
    def construct(self):
        self.section_title(5, "Merging, and finding the top items")
        opt = dict(cell=0.5, font_size=20, labels=False, gap=0.05, row_gap=0.1)
        a = CounterGrid(count_min(SERVER_A), color=C_ITEM, **opt).move_to(LEFT * 3.4 + UP * 1.5)
        b = CounterGrid(count_min(SERVER_B), color=PINK, **opt).move_to(RIGHT * 3.4 + UP * 1.5)
        la = Text("server A", font_size=26, color=C_ITEM).next_to(a, UP, buff=0.2)
        lb = Text("server B", font_size=26, color=PINK).next_to(b, UP, buff=0.2)

        with self.say("mg_1"):
            self.play(FadeIn(a), FadeIn(la))
            self.play(FadeIn(b), FadeIn(lb))

        with self.say("mg_2"):
            pl = Text("+", font_size=60, color=C_MAYBE).move_to(UP * 1.5)
            s = CounterGrid(EMPTY, **{**opt, "cell": 0.6, "font_size": 24}).move_to(DOWN * 1.25)
            eq = Text("=", font_size=48, color=C_MAYBE).next_to(s, LEFT, buff=0.4)
            self.play(FadeIn(pl), FadeIn(eq), FadeIn(s))
            for r in range(D):
                self.play(*[Indicate(x.nums[r], color=C_MAYBE) for x in (a, b)],
                          *[s.set_value(r, c, v) for c, v in enumerate(FINAL[r]) if v], run_time=1.1)

        with self.say("mg_3"):
            t = Text("identical to one sketch of all 27 searches", font_size=26, color=C_NO).next_to(s, UP, buff=0.12)
            self.play(Circumscribe(s.cells, color=C_NO), FadeIn(t))

        with self.say("mg_4"):
            self.clear_all(0.4)
            g = CounterGrid(FINAL, cell=0.6, font_size=24, labels=False, row_gap=0.12).move_to(LEFT * 3.0 + UP * 0.4)
            gl = Text("sketch: only numbers", font_size=26, color=C_DIM).next_to(g, UP, buff=0.35)
            box = RoundedRectangle(corner_radius=0.15, width=3.6, height=3.0, stroke_color=C_CM).move_to(RIGHT * 4.0 + UP * 0.4)
            bl = Text("top 3", font_size=28, color=C_CM, weight=BOLD).next_to(box, UP, buff=0.2)

            def entries(e):
                return VGroup(*[VGroup(word(w, 26), Text(str(n), font=MONO, font_size=30, weight=BOLD)).arrange(RIGHT, buff=0.5)
                                .move_to(box.get_top() + DOWN * (0.6 + 0.9 * i)) for i, (w, n) in enumerate(e)])
            es = entries([("tea", 9), ("milk", 5), ("fish", 3)])
            self.play(FadeIn(g), FadeIn(gl))
            self.play(Create(box), FadeIn(bl), LaggedStart(*[FadeIn(x) for x in es], lag_ratio=0.3))

        with self.say("mg_5"):
            q = VGroup(word("rice", 26, C_MAYBE), Text("estimate 4", font_size=26)).arrange(RIGHT, buff=0.3).move_to(DOWN * 1.9 + LEFT * 1.0)
            self.play(FadeIn(q), *[g.mark(r, c) for r, c in enumerate(cells("rice"))])
            c = MathTex("4 > 3", font_size=40, color=C_MAYBE).next_to(q, RIGHT, buff=0.7)
            self.play(FadeIn(c), Indicate(es[2], color=C_FP))
            new = entries([("tea", 9), ("milk", 5), ("rice", 4)])[2]
            self.play(FadeOut(es[2], shift=RIGHT * 0.8), FadeIn(new, shift=UP * 0.6))
        self.clear_all()


# ======================================================================
class S07Variants(NarratedScene):
    def construct(self):
        self.section_title(6, "Two classic variations")

        with self.say("vr_1"):
            q = Text("Same memory, better answers?", font_size=48, weight=BOLD).move_to(UP * 0.7)
            self.play(Write(q))
            cs = VGroup(pill("Count Sketch", C_FILTER, 30), pill("Conservative update", C_CU, 30)).arrange(RIGHT, buff=0.6)
            self.play(FadeIn(cs.next_to(q, DOWN, buff=0.7), shift=UP * 0.2))

        with self.say("vr_2"):
            self.clear_all(0.4)
            hd = Text("Count Sketch", font_size=40, weight=BOLD, color=C_FILTER).move_to(UP * 2.8)
            g = CounterGrid(EMPTY, cell=0.65, font_size=26, color=WHITE).move_to(DOWN * 0.7 + RIGHT * 0.3)
            p = word("tea").move_to(UP * 1.75 + RIGHT * 0.3)
            ar = drops(p, g, "tea")
            self.play(FadeIn(hd), FadeIn(g), FadeIn(p))
            for r, s in enumerate((1, -1, 1)):
                c = cells("tea")[r]
                n = Text(f"{s:+d}".replace("-", "−"), font=MONO, font_size=26, weight=BOLD,
                         color=C_NO if s > 0 else C_FP).move_to(g.cells[r][c])
                self.play(GrowArrow(ar[r]), FadeOut(g.nums[r][c]), FadeIn(n), run_time=0.8)
            m = Text("answer: the median", font_size=28, color=C_FILTER).next_to(g, DOWN, buff=0.35)
            self.play(FadeIn(m))

        with self.say("vr_3"):
            self.clear_all(0.4)
            line = NumberLine(x_range=[-4, 4, 1], length=9, color=C_DIM, include_ticks=False).move_to(UP * 0.1)
            z = Line(UP * 0.25, DOWN * 0.25, color=C_NO, stroke_width=6).move_to(line.n2p(0))
            zl = Text("true count", font_size=26, color=C_NO).next_to(z, DOWN, buff=0.2)
            rnd = [0.4, -0.7, 1.1, -0.2, 0.8, -1.3, 0.1, -0.5, 1.6, -0.9]
            ds = VGroup(*[Dot(line.n2p(x) + UP * (0.35 + 0.22 * (i % 4)), color=C_FILTER, radius=0.1) for i, x in enumerate(rnd)])
            l1 = Text("too low", font_size=28, color=C_FP).move_to(line.n2p(-3.2) + UP * 1.0)
            l2 = Text("too high", font_size=28, color=C_FP).move_to(line.n2p(3.2) + UP * 1.0)
            hd = Text("errors on both sides (illustration)", font_size=28, color=C_DIM).move_to(UP * 2.5)
            self.play(FadeIn(hd), Create(line), FadeIn(z), FadeIn(zl))
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.4) for d in ds], lag_ratio=0.15), run_time=2)
            self.play(FadeIn(l1), FadeIn(l2))

        # ---- conservative update, worked example
        with self.say("vr_4"):
            self.clear_all(0.4)
            hd = Text("Conservative update", font_size=40, weight=BOLD, color=C_CU).move_to(UP * 0.9)
            ru = Text("only raise a counter if you must", font_size=32).next_to(hd, DOWN, buff=0.5)
            self.play(Write(hd))
            self.play(FadeIn(ru))

        g = CounterGrid(count_min(STREAM[:1]), cell=0.75, color=C_CU).move_to(DOWN * 0.85 + LEFT * 0.4)
        cs = cells("milk")
        with self.say("vr_5"):
            self.play(FadeOut(ru), hd.animate.scale(0.7).to_edge(UP, buff=0.3), FadeIn(g))
            p = word("milk", 32).move_to(UP * 2.1)
            ar = drops(p, g, "milk")
            self.play(FadeIn(p), *[GrowArrow(a) for a in ar], *[g.mark(r, c, C_ROWS[r]) for r, c in enumerate(cs)])
            vals = VGroup(*[Text(str(v), font=MONO, font_size=34, weight=BOLD).move_to([4.6, g.cells[r].get_y(), 0])
                            for r, v in enumerate(readings(g.values, "milk"))])
            self.play(LaggedStart(*[TransformFromCopy(g.nums[r][c], vals[r]) for r, c in enumerate(cs)], lag_ratio=0.3))
            mn = Text("min = 0", font_size=32, color=C_MAYBE).move_to([4.6, 2.1, 0])
            self.play(FadeIn(mn))

        with self.say("vr_6"):
            nw = Text("new count: 1", font_size=32, color=C_MAYBE).move_to(mn)
            self.play(Transform(mn, nw))
            notes = VGroup(*[Text(t, font_size=26, color=c).move_to([4.8, g.cells[r].get_y(), 0]) for r, (t, c) in
                             enumerate((("0 → 1", C_NO), ("leave at 1", C_DIM), ("0 → 1", C_NO)))])
            self.play(FadeOut(vals), FadeIn(notes[1]), Indicate(g.nums[1][cs[1]], color=C_MAYBE))
            self.play(FadeIn(notes[0]), FadeIn(notes[2]), g.set_value(0, cs[0], 1), g.set_value(2, cs[2], 1))

        with self.say("vr_7"):
            self.play(FadeOut(VGroup(p, ar, mn, notes)), *[g.unmark(r, c) for r, c in enumerate(cs)], run_time=0.5)
            for n in range(3, len(STREAM) + 1, 4):
                t = count_min(STREAM[:n], conservative=True)
                self.play(*g.set_all(t), run_time=0.3)
            assert g.values == FINAL_CU
            q = word("plum?", 32, C_MAYBE).move_to(UP * 2.1)
            pc = cells("plum")
            r = VGroup(Text("5", font=MONO, font_size=44, color=C_FP), Text("→", font_size=36),
                       Text("2", font=MONO, font_size=44, weight=BOLD, color=C_CU)).arrange(RIGHT, buff=0.25).move_to([4.7, -0.85, 0])
            self.play(FadeIn(q), *[g.mark(i, c) for i, c in enumerate(pc)])
            self.play(FadeIn(r), FadeIn(Text("true: 1", font_size=26, color=C_DIM).next_to(r, DOWN, buff=0.3)))

        with self.say("vr_8"):
            self.clear_all(0.4)
            rows = VGroup(bullet_row("must read before writing", False, 32), bullet_row("no subtracting", False, 32),
                          bullet_row("no exact merging", False, 32)).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.7), run_time=3)
        self.clear_all()


# ======================================================================
class S08Elastic(NarratedScene):
    def construct(self):
        self.section_title(7, "Newer designs: Elastic Sketch")

        with self.say("el_1"):
            hs = [4.2 / (i + 1) for i in range(24)]
            bars = VGroup(*[Rectangle(width=0.34, height=h, stroke_width=0, fill_color=C_ELASTIC if i < 3 else C_ITEM,
                                      fill_opacity=0.8) for i, h in enumerate(hs)]).arrange(RIGHT, buff=0.1, aligned_edge=DOWN)
            bars.move_to(UP * 0.4)
            l1 = Text("a few giants", font_size=28, color=C_ELASTIC).next_to(bars[2], UP, buff=0.6).shift(RIGHT * 1.7)
            l2 = Text("a long tail of tiny items", font_size=28, color=C_ITEM).next_to(bars[14], UP, buff=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05), run_time=2)
            self.play(FadeIn(l1), FadeIn(l2))

        with self.say("el_2"):
            self.clear_all(0.4)
            hv = labeled_box("heavy part", "names + own counters", C_ELASTIC, 5.2, 2.2, 34).move_to(LEFT * 3.1 + UP * 0.6)
            lt = labeled_box("light part", "small Count-Min, 8-bit counters", C_CM, 5.8, 2.2, 34).move_to(RIGHT * 3.0 + UP * 0.6)
            t1 = Text("giants", font_size=28, color=C_ELASTIC).next_to(hv, DOWN, buff=0.3)
            t2 = Text("everything else", font_size=28, color=C_CM).next_to(lt, DOWN, buff=0.3)
            self.play(FadeIn(hv, shift=RIGHT * 0.2), FadeIn(t1))
            self.play(FadeIn(lt, shift=LEFT * 0.2), FadeIn(t2))

        # ---- one heavy bucket, one light row
        xs, ws = (-4.6, -2.3, -0.0), 2.2
        frame = VGroup(*[Rectangle(width=ws, height=1.1, stroke_color=C_ELASTIC, stroke_width=3).move_to([x, 1.3, 0]) for x in xs])
        fl = VGroup(*[Text(t, font_size=22, color=C_DIM).next_to(f, UP, buff=0.15) for t, f in
                      zip(("owner", "votes for", "votes against"), frame)])

        def field(i, v, color=WHITE):
            return Text(str(v), font_size=36, weight=BOLD, color=color).move_to(frame[i])
        light = CounterGrid([[2, 0, 5, 1, 0, 3, 0, 1]], cell=0.75, font_size=26, labels=False).move_to(DOWN * 1.5 + LEFT * 1.4)
        ll = Text("light part", font_size=24, color=C_CM).next_to(light, RIGHT, buff=0.4)
        TEA, PLUM = 1, 5  # light counters
        owner, pos, neg = field(0, "plum", C_ITEM), field(1, 3, C_NO), field(2, 0, C_FP)

        with self.say("el_3"):
            self.clear_all(0.4)
            hl = Text("one heavy bucket", font_size=24, color=C_ELASTIC).move_to([4.6, 2.5, 0])
            self.play(Create(frame), FadeIn(fl), FadeIn(hl), FadeIn(light), FadeIn(ll))
            self.play(FadeIn(owner), FadeIn(pos), FadeIn(neg))
            self.play(Indicate(owner), Indicate(pos))

        with self.say("el_4"):
            rule = MathTex(r"0 \;<\; 8 \times 3", font_size=44, color=C_DIM).move_to([4.6, 1.3, 0])
            self.play(FadeIn(rule), run_time=0.4)
            for k in range(1, 24):
                rt = 0.5 if k < 4 else 0.12
                d = word("tea", 24, C_FP).move_to([0, 0.15, 0])
                self.add(d)
                self.play(Transform(neg, field(2, k, C_FP)), light.set_value(0, TEA, k),
                          Transform(rule, MathTex(rf"{k} \;<\; 8 \times 3", font_size=44, color=C_DIM).move_to(rule)), run_time=rt)
                self.remove(d)

        with self.say("el_5"):
            self.play(Transform(neg, field(2, 24, C_FP)),
                      Transform(rule, MathTex(r"24 \;\ge\; 8 \times 3", font_size=44, color=C_FP).move_to(rule)))
            self.play(Circumscribe(rule, color=C_FP))
            mv = VGroup(owner, pos)
            self.play(mv.animate.scale(0.6).move_to(light.cells[0][PLUM].get_top() + UP * 0.45), run_time=1.0)
            self.play(FadeOut(mv, shift=DOWN * 0.4), light.set_value(0, PLUM, 3 + 3), light.mark(0, PLUM))
            owner, pos = field(0, "tea", C_ELASTIC), field(1, 1, C_NO)
            self.play(FadeIn(owner, shift=DOWN * 0.3), FadeIn(pos), Transform(neg, field(2, 1, C_FP)), FadeOut(rule))

        with self.say("el_6"):
            self.play(light.unmark(0, PLUM), run_time=0.3)
            for v in (2, 3, 5, 9, 20, 47, 112, 268, 640):
                self.play(Transform(pos, field(1, v, C_NO)), run_time=0.22)
            t = VGroup(bullet_row("giants: own counter", True, 26), bullet_row("names listed", True, 26))
            t.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([4.6, 1.2, 0])
            self.play(FadeIn(t))
        self.clear_all()


# ======================================================================
class S09Salsa(NarratedScene):
    def construct(self):
        self.section_title(8, "Newer designs: SALSA and beyond", hold=1.2)

        with self.say("sa_1"):
            def reg(v):
                b = f"{v:032b}"
                sq = VGroup(*[Square(0.27, stroke_color=C_DIM, stroke_width=1.5, fill_color=C_CM, fill_opacity=0.8 if x == "1" else 0)
                              for x in b]).arrange(RIGHT, buff=0.03)
                return VGroup(sq, Text(str(v), font=MONO, font_size=26, color=C_CM))
            rs = VGroup(*[reg(v) for v in (3, 17, 9, 82604)])
            for i, r in enumerate(rs):
                r[0].move_to([-0.8, 1.9 - 0.85 * i, 0])
                r[1].next_to(r[0], RIGHT, buff=0.3)
            hd = Text("32 bits each", font_size=28, color=C_DIM).move_to(UP * 2.8)
            self.play(FadeIn(hd), LaggedStart(*[FadeIn(r) for r in rs], lag_ratio=0.3), run_time=2)
            w = Text("mostly unused zeros", font_size=28, color=C_FP).move_to(DOWN * 1.6)
            bx = SurroundingRectangle(VGroup(*[r[0][:24] for r in rs[:3]]), color=C_FP, buff=0.08)
            self.play(Create(bx), FadeIn(w))

        with self.say("sa_2"):
            self.clear_all(0.4)
            a = VGroup(*[Rectangle(width=2.6, height=0.7, stroke_color=C_CM, fill_color=C_CM, fill_opacity=0.3) for _ in range(4)])
            a.arrange(RIGHT, buff=0.08).move_to(UP * 1.5)
            n = 14  # 32-bit counters versus 9-bit cells: 4 * 32 / 9 = 14.2
            b = VGroup(*[Rectangle(width=a.width / n - 0.06, height=0.7, stroke_color=C_SALSA, fill_color=C_SALSA, fill_opacity=0.3)
                         for _ in range(n)]).arrange(RIGHT, buff=0.06).move_to(DOWN * 0.6)
            la = Text("Count-Min: 32-bit counters", font_size=26, color=C_CM).next_to(a, UP, buff=0.2).align_to(a, LEFT)
            lb = Text("SALSA: 8-bit counters + 1 merge bit", font_size=26, color=C_SALSA).next_to(b, UP, buff=0.2).align_to(b, LEFT)
            self.play(FadeIn(a), FadeIn(la))
            self.play(TransformFromCopy(a, b), FadeIn(lb))

        vals, lev = [12, 3, 255, 9, 0, 41, 7, 88], [0] * 8

        with self.say("sa_3"):
            self.clear_all(0.4)
            g = CounterGrid([vals], cell=1.15, font_size=34, color=C_SALSA, labels=False).move_to(UP * 0.5)
            self.play(FadeIn(g))
            c = g.cells[0][2]
            full = Text("full: 11111111", font=MONO, font_size=24, color=C_FP).next_to(c, UP, buff=0.35)
            self.play(g.mark(0, 2, C_FP), FadeIn(full))
            p = Text("+1", font_size=40, weight=BOLD, color=C_MAYBE).next_to(c, DOWN, buff=0.5)
            self.play(FadeIn(p, shift=UP * 0.3))

        with self.say("sa_4"):
            salsa_add(vals, lev, 2)
            c3 = g.cells[0][3]
            wide = Rectangle(width=c3.get_right()[0] - c.get_left()[0], height=1.15, stroke_color=C_MAYBE, stroke_width=6)
            wide.move_to((c.get_center() + c3.get_center()) / 2)
            f = MathTex(r"\max(255 + 1,\; 9) = 256", font_size=42, color=C_MAYBE).move_to(DOWN * 1.3)
            self.play(FadeOut(p), FadeOut(full), FadeIn(f))
            self.play(ReplacementTransform(VGroup(c, c3), wide),
                      ReplacementTransform(VGroup(g.nums[0][2], g.nums[0][3]),
                                           Text(str(vals[2]), font=MONO, font_size=38, weight=BOLD, color=C_SALSA).move_to(wide)))
            t = Text("16 bits: counts to 65,535", font_size=26, color=C_DIM).next_to(wide, UP, buff=0.35)
            self.play(FadeIn(t))

        with self.say("sa_5"):
            self.play(FadeOut(f), run_time=0.3)
            r = VGroup(bullet_row("never too low", True), bullet_row("small counters stay small", True)).arrange(RIGHT, buff=0.9).move_to(DOWN * 1.3)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in r], lag_ratio=0.6), run_time=1.6)

        with self.say("sa_6"):
            self.clear_all(0.4)
            it = word("item").move_to(LEFT * 5.4 + UP * 0.6)
            m = labeled_box("model", "popular?", C_CU, 2.4, 1.4).move_to(LEFT * 2.3 + UP * 0.6)
            y = labeled_box("private counter", None, C_ELASTIC, 4.0, 1.0, 28).move_to(RIGHT * 3.6 + UP * 1.6)
            n = labeled_box("Count-Min sketch", None, C_CM, 4.0, 1.0, 28).move_to(RIGHT * 3.6 + DOWN * 0.4)
            a0 = Arrow(it.get_right(), m.get_left(), buff=0.1, color=C_DIM, stroke_width=4)
            a1 = Arrow(m.get_right(), y.get_left(), buff=0.1, color=C_ELASTIC, stroke_width=4)
            a2 = Arrow(m.get_right(), n.get_left(), buff=0.1, color=C_CM, stroke_width=4)
            t1 = Text("yes", font_size=24, color=C_ELASTIC).next_to(a1.get_center(), UP, buff=0.2)
            t2 = Text("no", font_size=24, color=C_CM).next_to(a2.get_center(), DOWN, buff=0.2)
            cr = Text("Hsu, Indyk, Katabi, Vakilian · ICLR 2019", font_size=20, color=C_DIM).move_to(DOWN * 2.0)
            self.play(FadeIn(it), GrowArrow(a0), FadeIn(m), FadeIn(cr))
            self.play(GrowArrow(a1), FadeIn(t1), FadeIn(y))
            self.play(GrowArrow(a2), FadeIn(t2), FadeIn(n))

        with self.say("sa_7"):
            self.clear_all(0.4)
            hd = Text("Average error per item", font_size=36, weight=BOLD).move_to(UP * 2.8)
            sb = Text(f"{SIM['N']:,} events · {SIM['distinct']:,} different items · 64 KB each", font_size=22, color=C_DIM).next_to(hd, DOWN, buff=0.15)
            data = [("Count-Min", "cm", C_CM, 0), ("Conservative update", "cu", C_CU, 0), ("SALSA", "salsa", C_SALSA, 0),
                    ("Elastic Sketch", "elastic", C_ELASTIC, 1)]
            bars = VGroup()
            for i, (n, k, col, dig) in enumerate(data):
                v, y = SIM["mean_error"][k], 1.3 - 0.95 * i
                lab = Text(n, font_size=26, color=col).move_to([0, y, 0]).align_to([-2.2, 0, 0], RIGHT)
                bar = Rectangle(width=6.6 * v / SIM["mean_error"]["cm"], height=0.52, stroke_width=0, fill_color=col, fill_opacity=0.8)
                bar.move_to([0, y, 0]).align_to([-1.9, 0, 0], LEFT)
                bars.add(VGroup(lab, bar, Text(f"{v:.{dig}f}", font_size=28, weight=BOLD).next_to(bar, RIGHT, buff=0.2)))
            self.play(FadeIn(hd), FadeIn(sb))
            self.play(LaggedStart(*[FadeIn(b[0]) for b in bars], lag_ratio=0.2))

        with self.say("sa_8"):
            for b in bars:
                self.play(GrowFromEdge(b[1], LEFT), FadeIn(b[2]), run_time=1.0)
                self.wait(0.6)

        with self.say("sa_9"):
            nt = Text(f"one synthetic (Zipf) stream; Elastic undercounted {SIM['under']['elastic']} items", font_size=22, color=C_MAYBE)
            self.play(FadeIn(nt.move_to(DOWN * 2.3)))
        self.clear_all()


# ======================================================================
class S10ProsCons(NarratedScene):
    def construct(self):
        self.section_title(9, "Pros and cons")
        pros = ["Small, fixed memory", "Fast inserts and queries", "Never undercounts", "Merge by adding"]
        cons = ["Overcounts rare items", "Error grows with the total", "Stores no names"]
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
            t = Text("What are the giants?", font_size=52, weight=BOLD, color=C_CM).move_to(UP * 0.5)
            self.play(Write(t))

        def trend():
            pts = [LEFT * 0.7 + DOWN * 0.5, LEFT * 0.25 + DOWN * 0.1, RIGHT * 0.15 + DOWN * 0.25, RIGHT * 0.7 + UP * 0.5]
            return VGroup(VMobject(stroke_color=C_ITEM, stroke_width=6).set_points_as_corners(pts), Dot(pts[-1], color=C_ITEM, radius=0.12))

        def fan():
            dst = Dot(RIGHT * 0.7, radius=0.14, color=C_FP)
            return VGroup(*[Line(LEFT * 0.7 + UP * y, dst.get_center(), color=C_FP, stroke_width=9 if y == 0.3 else 2)
                            for y in (-0.6, -0.3, 0, 0.3, 0.6)], dst)

        def cache():
            return VGroup(*[Square(0.4, stroke_color=C_FILTER, fill_color=C_FILTER, fill_opacity=o)
                            for o in (0.9, 0.7, 0.1, 0.5, 0.9, 0.1)]).arrange_in_grid(2, 3, buff=0.08)

        def cluster():
            top = Square(0.4, stroke_color=C_CU, fill_color=C_CU, fill_opacity=0.6).move_to(DOWN * 0.45)
            s = VGroup(*[Square(0.35, stroke_color=C_CU, fill_color=C_CU, fill_opacity=0.25) for _ in range(3)]).arrange(RIGHT, buff=0.2).move_to(UP * 0.4)
            return VGroup(*[Line(x.get_bottom(), top.get_top(), color=C_DIM) for x in s], s, top)

        specs = [("Trending topics", "searches, songs, products", trend(), C_ITEM),
                 ("Network monitoring", "heaviest traffic sources", fan(), C_FP),
                 ("Caches", "Caffeine: what to keep", cache(), C_FILTER),
                 ("Big data", "Spark: sketch, then merge", cluster(), C_CU)]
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
            term = RoundedRectangle(corner_radius=0.15, width=9.4, height=3.9, stroke_color=C_DIM,
                                    fill_color="#05080f", fill_opacity=1).move_to(UP * 0.4)
            lines = [("> CMS.INITBYPROB searches 0.001 0.01", "OK"), ("> CMS.INCRBY searches tea 9 milk 5", "1) (integer) 9\n2) (integer) 5"),
                     ("> CMS.QUERY searches tea", "1) (integer) 9")]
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
        items = [("Exact counts", "count exactly"), ("Few different items", "a plain hash table"),
                 ("Rare items", "lost in the noise"), ("Everything equally common", "no giants to find"),
                 ("“How many different?”", "HyperLogLog"), ("“Have I seen this?”", "Bloom or cuckoo filter")]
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
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_CM)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))

        before = count_min([x for i, x in enumerate(STREAM) if i != 0])  # everything but one tea
        g = CounterGrid(before, cell=0.65, font_size=26).move_to(DOWN * 0.9 + LEFT * 0.4)
        p = word("tea").move_to(UP * 1.9)
        with self.say("s_2"):
            self.play(FadeIn(g), FadeIn(p))
            ar = drops(p, g, "tea")
            self.play(*[GrowArrow(a) for a in ar], *[g.mark(r, c, C_ROWS[r]) for r, c in enumerate(cells("tea"))])
            self.play(*g.set_all(FINAL))

        with self.say("s_3"):
            vals = readings(FINAL, "tea")
            f = MathTex(rf"\min({vals[0]},\, {vals[1]},\, {vals[2]}) = 9", font_size=44, color=C_MAYBE).move_to([4.0, 1.9, 0])
            self.play(FadeOut(ar), Write(f))
            self.play(Indicate(g.nums[2][cells("tea")[2]], color=C_NO, scale_factor=1.6))

        with self.say("s_4"):
            self.play(FadeOut(VGroup(g, p, f)), run_time=0.4)
            r = VGroup(*[VGroup(Text(a, font_size=36, weight=BOLD, color=c), Text(b, font_size=30)).arrange(RIGHT, buff=0.4) for a, b, c in
                         (("wider", "smaller error", C_CM), ("deeper", "smaller risk", C_FILTER), ("merge", "add the tables", C_ITEM))])
            r.arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in r], lag_ratio=0.5), run_time=2)

        with self.say("s_5"):
            self.play(FadeOut(r), run_time=0.4)
            v = VGroup(*[VGroup(Text(a, font_size=32, weight=BOLD, color=c), Text(b, font_size=26, color=C_DIM)).arrange(DOWN, buff=0.15) for a, b, c in
                         (("Conservative update", "raise only what you must", C_CU), ("Elastic Sketch", "separate the giants", C_ELASTIC),
                          ("SALSA", "counters grow on demand", C_SALSA))]).arrange(DOWN, buff=0.55).move_to(UP * 0.35)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in v], lag_ratio=0.7), run_time=3)

        with self.say("s_6"):
            self.play(FadeOut(v), run_time=0.4)
            q = Text("“About how often?”", font_size=52, weight=BOLD).move_to(UP * 0.8)
            r = Text("millions of items, tens of kilobytes", font_size=34, color=C_CM).next_to(q, DOWN, buff=0.5)
            self.play(Write(q))
            self.play(FadeIn(r, shift=UP * 0.2))

        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD)))
        self.wait(1)
        self.clear_all()
