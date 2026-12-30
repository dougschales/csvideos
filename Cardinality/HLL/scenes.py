"""HyperLogLog and its newer variants: history, how they work, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import math

from manim import *

from common import *
from sketch import (HASH_BITS, M, P, VISITORS, alpha, estimate, hll, one_register, rho, simulate, split,
                    toy_hash, ull_update)

# ---------------------------------------------------------------- example data
FINAL = hll(VISITORS)
MONDAY, TUESDAY = VISITORS[:25], VISITORS[15:]
RUN_SEEDS = range(10, 15)
RUNS = [one_register(1000, s) for s in RUN_SEEDS]
ARITH = sum(2 ** r for r in FINAL) / M
HARM = M / sum(2.0 ** -r for r in FINAL)
ULL_STEPS = [3, 5, 4, 7]

# Sanity checks for the numbers spoken in the narration.
assert len(set(VISITORS)) == 40
assert [split(v) for v in ("ana", "ben", "cleo", "dan")] == [(5, 2), (1, 1), (5, 4), (5, 1)]
assert toy_hash("ana").startswith("101")
assert max(RUNS) == 16  # 2^16 = 65,536
assert round(ARITH, 1) == 40.5 and len(VISITORS) / M == 5 and round(HARM, 1) == 7.5 and round(estimate(FINAL), 1) == 37.5
assert max(FINAL) == 8  # 2^8 = 256
assert round(1.04 / math.sqrt(8), 2) == 0.37 and round(104 / math.sqrt(16384), 2) == 0.81
assert 16384 * 6 / 8 == 12 * 1024
assert len(MONDAY) == len(TUESDAY) == 25 and len(set(MONDAY) & set(TUESDAY)) == 10
assert [max(a, b) for a, b in zip(hll(MONDAY), hll(TUESDAY))] == FINAL
_r, ULL_STATES = 0, []
for _k in ULL_STEPS:
    _r = ull_update(_r, _k)
    ULL_STATES.append(_r)
assert ULL_STATES == [0b00001100, 0b00010101, 0b00010111, 0b00011101]
assert ull_update(0b00011010, 8) == 0b00100001  # example from the UltraLogLog paper


def hash_card(name: str, font_size=36) -> VGroup:
    """name -> 12 hash bits; index bits and leading-zero run are colored. [0]=pill, [1]=arrow, [2]=bits"""
    h = toy_hash(name)
    bits = Bits(h, font_size=font_size)
    k = rho(h[P:])
    for i, b in enumerate(bits):
        b.set_color(C_IDX if i < P else C_HLL if i < P + k else GREY_D)
    bits[P:].shift(RIGHT * 0.3)
    p = pill(name, C_ITEM, font_size=30)
    a = Arrow(ORIGIN, RIGHT * 0.9, buff=0, color=C_DIM, stroke_width=4)
    return VGroup(p, a, bits).arrange(RIGHT, buff=0.3)


def coin(face: str, scale=1.0) -> VGroup:
    col = C_HLL if face == "H" else GREY_B
    c = Circle(0.38, stroke_color=col, fill_color=col, fill_opacity=0.25)
    return VGroup(c, Text(face, font_size=30, weight=BOLD, color=col).move_to(c)).scale(scale)


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("HyperLogLog", font_size=84, weight=BOLD)
        sub = Text("Counting billions with a few kilobytes", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        row = RegisterRow(FINAL, cell=0.7, font_size=28, show_index=False).next_to(sub, DOWN, buff=0.7)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(LaggedStart(*[FadeIn(VGroup(c, n), scale=1.3) for c, n in zip(row.cells, row.nums)],
                              lag_ratio=0.12), run_time=1.2)
        self.wait(1.2)
        self.play(FadeOut(VGroup(title, sub, row)))

        with self.say("intro_1"):
            cols = [BLUE_C, GREEN_C, BLUE_C, PINK, BLUE_C, GREEN_C, GOLD_C, PINK]
            ppl = VGroup(*[person_icon(c, 1.3) for c in cols]).arrange(RIGHT, buff=0.7).move_to(UP * 1.5)
            v = Text("8 page views", font_size=34, color=C_DIM).next_to(ppl, DOWN, buff=0.6)
            self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.4) for p in ppl], lag_ratio=0.15), run_time=1.6)
            self.play(FadeIn(v))
            keep = [0, 1, 3, 6]
            d = Text("4 distinct visitors", font_size=40, color=C_MAYBE).next_to(v, DOWN, buff=0.4)
            self.play(*[ppl[i].animate.set_opacity(0.15) for i in range(8) if i not in keep], FadeIn(d, shift=UP * 0.2))

        with self.say("intro_2"):
            self.clear_all(0.4)
            ex = Text("exact: remember every ID", font_size=32, color=C_FP).move_to(UP * 2.2 + LEFT * 3.2)
            big = Rectangle(width=4.4, height=3.0, stroke_color=C_FP, fill_color=C_FP, fill_opacity=0.25)
            big.next_to(ex, DOWN, buff=0.35)
            bl = Text("8 GB", font_size=52, weight=BOLD).move_to(big)
            bn = Text("1,000,000,000 × 8 bytes", font_size=22, color=C_DIM).next_to(bl, DOWN, buff=0.2)
            self.play(FadeIn(ex))
            self.play(GrowFromEdge(big, DOWN), run_time=1.2)
            self.play(FadeIn(bl), FadeIn(bn))

        with self.say("intro_3"):
            hl = Text("HyperLogLog", font_size=32, color=C_HLL).move_to(UP * 2.2 + RIGHT * 3.2)
            dot = Square(0.06, stroke_width=0, fill_color=C_HLL, fill_opacity=1).move_to([3.2, big.get_y(), 0])
            ring = Circle(0.3, color=C_HLL, stroke_width=3).move_to(dot)
            kb = Text("12 KB", font_size=52, weight=BOLD).next_to(ring, DOWN, buff=0.3)
            er = Text("typical error 0.81%", font_size=24, color=C_DIM).next_to(kb, DOWN, buff=0.2)
            ns = Text("(not to scale: really far smaller)", font_size=18, color=C_DIM).next_to(ring, UP, buff=0.25)
            self.play(FadeIn(hl), FadeIn(dot), Create(ring))
            self.play(FadeIn(kb), FadeIn(er), FadeIn(ns))

        with self.say("intro_4"):
            self.clear_all(0.4)
            a = VGroup(Text("Membership", font_size=36, color=C_FILTER, weight=BOLD),
                       Text("Have I seen this item?", font_size=30)).arrange(DOWN, buff=0.3)
            b = VGroup(Text("Cardinality", font_size=36, color=C_HLL, weight=BOLD),
                       Text("How many different items?", font_size=30)).arrange(DOWN, buff=0.3)
            VGroup(a, b).arrange(RIGHT, buff=1.6).move_to(UP * 0.6)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.play(FadeIn(b, shift=UP * 0.2))
            self.play(Create(SurroundingRectangle(b, color=C_HLL, buff=0.3, corner_radius=0.15)))

        with self.say("intro_5"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "Merging sketches", "Newer variants: UltraLogLog",
                      "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(f"{i + 1}", font_size=28, color=C_HLL, weight=BOLD),
                                   Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                            for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def paper(self, year, name, authors, venue, color=C_HLL):
        y = Text(year, font_size=72, weight=BOLD, color=color)
        n = VGroup(*[Text(s, font_size=36, weight=BOLD) for s in name.split("\n")]).arrange(DOWN, buff=0.15)
        a = Text(authors, font_size=26, color=C_DIM)
        v = Text(venue, font_size=20, color=C_DIM)
        return VGroup(y, n, a, v).arrange(DOWN, buff=0.35).move_to(UP * 0.5)

    def construct(self):
        self.section_title(1, "A little history")

        with self.say("hist_1"):
            db = database_icon(scale=1.6).move_to(LEFT * 3.5 + UP * 0.4)
            q = Text("How many\ndistinct values?", font_size=36, line_spacing=1.0).move_to(RIGHT * 2.2 + UP * 1.0)
            who = Text("Philippe Flajolet  &  Nigel Martin", font_size=28, color=C_HLL).next_to(q, DOWN, buff=0.6)
            self.play(FadeIn(db), Write(q))
            self.play(FadeIn(who, shift=UP * 0.2))

        with self.say("hist_2"):
            self.clear_all(0.4)
            c = self.paper("1985", "Probabilistic Counting Algorithms\nfor Data Base Applications",
                           "Philippe Flajolet, G. Nigel Martin", "Journal of Computer and System Sciences")
            self.play(FadeIn(c[0], scale=1.3))
            self.play(FadeIn(c[1:], shift=UP * 0.2))

        with self.say("hist_3"):
            c2 = self.paper("2003", "LogLog Counting of Large Cardinalities",
                            "Marianne Durand, Philippe Flajolet", "European Symposium on Algorithms")
            self.play(FadeOut(c, shift=LEFT), FadeIn(c2, shift=LEFT))

        with self.say("hist_4"):
            c3 = self.paper("2007", "HyperLogLog: the analysis of a near-optimal\ncardinality estimation algorithm",
                            "P. Flajolet, É. Fusy, O. Gandouet, F. Meunier", "Analysis of Algorithms (AofA)")
            self.play(FadeOut(c2, shift=LEFT), FadeIn(c3, shift=LEFT))
            self.play(Indicate(c3[0], color=C_MAYBE))

        with self.say("hist_5"):
            self.clear_all(0.4)
            r = VGroup(
                MathTex(r"n \text{ up to } 2^{64}", font_size=50),
                MathTex(r"\log_2 n \le 64", font_size=50, color=C_HLL),
                MathTex(r"\log_2 \log_2 n \le 6 \text{ bits}", font_size=50, color=C_MAYBE),
            ).arrange(DOWN, buff=0.75).move_to(UP * 0.4)
            notes = [None, "the number a register stores", "the space it takes"]
            for i, m in enumerate(r):
                if i:
                    a = Arrow(r[i - 1].get_bottom(), m.get_top(), buff=0.1, color=C_DIM, stroke_width=4)
                    t = Text(notes[i], font_size=22, color=C_DIM).next_to(m, RIGHT, buff=0.4)
                    self.play(GrowArrow(a), FadeIn(m), FadeIn(t))
                else:
                    self.play(FadeIn(m))

        with self.say("hist_6"):
            self.clear_all(0.4)
            line = Line(LEFT * 6.2, RIGHT * 6.2, color=C_DIM, stroke_width=3).move_to(UP * 0.1)
            ev = [(1985, "Flajolet–Martin", C_DIM), (2003, "LogLog", C_DIM), (2007, "HyperLogLog", C_HLL),
                  (2013, "HyperLogLog++", C_DIM), (2022, "HyperLogLogLog", C_DIM), (2024, "UltraLogLog", C_ULL),
                  (2025, "ExaLogLog", C_NO)]
            marks = VGroup()
            for k, (y, n, col) in enumerate(ev):
                d = Dot(line.point_from_proportion((k + 0.5) / len(ev)), color=col, radius=0.09)
                up = k % 2 == 0
                lab = VGroup(Text(str(y), font_size=22, color=col), Text(n, font_size=22, color=col))
                lab.arrange(DOWN if up else UP, buff=0.08).next_to(d, UP if up else DOWN, buff=0.3)
                marks.add(VGroup(d, lab))
            self.play(Create(line))
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in marks], lag_ratio=0.3, run_time=3))
            self.play(Indicate(marks[5], color=C_ULL))
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The idea: coin flips")

        with self.say("id_1"):
            cs = VGroup(*[coin(f, 1.5) for f in "TTH"]).arrange(RIGHT, buff=0.4).move_to(UP * 0.8)
            for c in cs:
                self.play(FadeIn(c, shift=DOWN * 0.6), run_time=0.5)
            t = Text("heads after 3 flips", font_size=34, color=C_HLL).next_to(cs, DOWN, buff=0.6)
            self.play(FadeIn(t))

        with self.say("id_2"):
            self.play(FadeOut(VGroup(cs, t)), run_time=0.4)
            rows = VGroup()
            for k, seq in enumerate(["H", "TH", "TTH", "TTTH"], 1):
                coins = VGroup(*[coin(f, 0.8) for f in seq]).arrange(RIGHT, buff=0.12)
                bar = Rectangle(width=7 / 2 ** k, height=0.42, stroke_width=0, fill_color=C_HLL, fill_opacity=0.7)
                p = MathTex(rf"\tfrac{{1}}{{{2 ** k}}}", font_size=40)
                y = 2.3 - 0.95 * (k - 1)
                coins.move_to([0, y, 0]).align_to([-6, 0, 0], LEFT)
                bar.move_to([0, y, 0]).align_to([-1.8, 0, 0], LEFT)
                p.next_to(bar, RIGHT, buff=0.25)
                rows.add(VGroup(coins, bar, p))
            f = MathTex(r"P(k \text{ flips}) = \frac{1}{2^k}", font_size=46, color=C_MAYBE).move_to(DOWN * 1.8)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.4), run_time=2.5)
            self.play(Write(f))

        with self.say("id_3"):
            self.play(FadeOut(VGroup(rows, f)), run_time=0.4)
            cs = VGroup(*[coin(x, 1.0) for x in "T" * 9 + "H"]).arrange(RIGHT, buff=0.15).move_to(UP * 1.4)
            g = MathTex(r"\text{longest game } = 10", r"\;\Rightarrow\;", r"\text{about } 2^{10} = 1024 \text{ games}",
                        font_size=44).move_to(DOWN * 0.3)
            g[2].set_color(C_MAYBE)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.3) for c in cs], lag_ratio=0.12), run_time=1.5)
            self.play(Write(g))

        with self.say("id_4"):
            self.play(FadeOut(VGroup(cs, g)), run_time=0.4)
            word = pill("any item", C_ITEM, font_size=32).move_to(LEFT * 5 + UP * 1.2)
            hb = labeled_box("hash", color=C_FILTER, width=1.8, height=1.1).move_to(LEFT * 2 + UP * 1.2)
            bits = Bits("001011010", font_size=44, step=0.42).move_to(RIGHT * 2.8 + UP * 1.2)
            a1 = Arrow(word.get_right(), hb.get_left(), buff=0.1, color=C_DIM, stroke_width=4)
            a2 = Arrow(hb.get_right(), bits.get_left(), buff=0.15, color=C_DIM, stroke_width=4)
            self.play(FadeIn(word), GrowArrow(a1), FadeIn(hb))
            self.play(GrowArrow(a2), LaggedStart(*[FadeIn(b, shift=DOWN * 0.2) for b in bits], lag_ratio=0.1))

        with self.say("id_5"):
            box = SurroundingRectangle(bits[:3], color=C_HLL, buff=0.12)
            pos = Text("position 3", font_size=32, color=C_HLL).next_to(box, DOWN, buff=0.3)
            self.play(bits[3:].animate.set_color(GREY_D), bits[:3].animate.set_color(C_HLL), Create(box))
            self.play(FadeIn(pos, shift=UP * 0.2))

        with self.say("id_6"):
            self.clear_all(0.4)
            stream = ["1", "3", "1", "2", "5", "1", "2", "4"]
            tl = Text("positions in the stream", font_size=26, color=C_DIM).move_to(UP * 2.5)
            items = VGroup(*[Text(s, font=MONO, font_size=42) for s in stream]).arrange(RIGHT, buff=0.75).move_to(UP * 1.6)
            rl = Text("record", font_size=30, color=C_HLL)
            cell = Square(1.3, stroke_color=C_HLL).move_to(DOWN * 0.7)
            rl.next_to(cell, UP, buff=0.2)
            num = Text("0", font=MONO, font_size=60, weight=BOLD, color=C_HLL).move_to(cell)
            self.play(FadeIn(tl), FadeIn(items), FadeIn(cell), FadeIn(rl), FadeIn(num), run_time=0.7)
            best = 0
            for it, s in zip(items, stream):
                anims = [Indicate(it, color=C_MAYBE)]
                if int(s) > best:
                    best = int(s)
                    anims.append(Transform(num, Text(s, font=MONO, font_size=60, weight=BOLD, color=C_HLL).move_to(cell)))
                self.play(*anims, run_time=0.6)

        with self.say("id_7"):
            dup = Text("5", font=MONO, font_size=42, color=C_MAYBE).next_to(items, RIGHT, buff=0.75)
            VGroup(dup)
            dl = Text("same item again", font_size=24, color=C_MAYBE).next_to(dup, DOWN, buff=0.25)
            dl.align_to([6.7, 0, 0], RIGHT)
            self.play(FadeIn(dup, shift=LEFT * 0.4), FadeIn(dl))
            same = Text("max(5, 5) = 5", font=MONO, font_size=32).next_to(cell, RIGHT, buff=0.6)
            ck = check_mark().next_to(same, RIGHT, buff=0.3)
            self.play(Indicate(items[4], color=C_MAYBE), FadeIn(same), FadeIn(ck))

        with self.say("id_8"):
            self.clear_all(0.4)
            head = Text("true count: 1,000", font_size=32, color=C_NO).move_to(UP * 2.9)
            table = VGroup()
            for i, r in enumerate(RUNS):
                y = 1.9 - 0.8 * i
                a = Text(f"run {i + 1}", font_size=26, color=C_DIM).move_to([-4.6, y, 0])
                b = Text(f"record {r}", font_size=28, color=C_HLL).move_to([-2.2, y, 0])
                e = Text(f"→  {2 ** r:,}", font_size=30).move_to([0, y, 0]).align_to([0, 0, 0], LEFT)
                table.add(VGroup(a, b, e))
            self.play(FadeIn(head))
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in table], lag_ratio=0.4), run_time=3)

        with self.say("id_9"):
            w = table[RUNS.index(16)]
            self.play(w[2].animate.set_color(C_FP),
                      Create(SurroundingRectangle(w, color=C_FP, buff=0.15)))
            x = Text("66× too high", font_size=30, color=C_FP).next_to(w, RIGHT, buff=0.6)
            self.play(FadeIn(x))
        self.clear_all()


# ======================================================================
class S04Registers(NarratedScene):
    def construct(self):
        self.section_title(3, "HyperLogLog, step by step")
        row = RegisterRow([0] * M).move_to(DOWN * 1.1)
        top = UP * 2.3

        with self.say("rg_1"):
            lab = Text("registers", font_size=26, color=C_DIM).next_to(row, UP, buff=0.4)
            self.play(LaggedStart(*[FadeIn(VGroup(row.cells[i], row.nums[i], row.idx[i]), shift=UP * 0.2)
                                    for i in range(M)], lag_ratio=0.1), FadeIn(lab))

        def index_of(card):
            b = Brace(card[2][:P], DOWN, color=C_IDX, buff=0.12)
            i = Text(f"register {int(toy_hash(card.name)[:P], 2)}", font_size=24, color=C_IDX).next_to(b, DOWN, buff=0.1)
            return VGroup(b, i)

        def pos_of(card):
            k = rho(toy_hash(card.name)[P:])
            b = Brace(card[2][P:P + k], DOWN, color=C_HLL, buff=0.12)
            t = Text(f"position {k}", font_size=24, color=C_HLL).next_to(b, DOWN, buff=0.1)
            if t.get_left()[0] < card[2][P].get_left()[0]:
                t.align_to(card[2][P], LEFT)
            return VGroup(b, t)

        def make(name):
            c = hash_card(name).move_to(top)
            c.name = name
            return c

        with self.say("rg_2"):
            card = make("ana")
            self.play(FadeOut(lab), FadeIn(card))
            br1 = Brace(card[2][:P], DOWN, color=C_IDX, buff=0.12)
            t1 = Text("which register", font_size=24, color=C_IDX).next_to(br1, DOWN, buff=0.1)
            t1.shift(LEFT * 0.7)
            br2 = Brace(card[2][P:], DOWN, color=C_HLL, buff=0.12)
            t2 = Text("coin flips", font_size=24, color=C_HLL).next_to(br2, DOWN, buff=0.1)
            self.play(GrowFromCenter(br1), FadeIn(t1))
            self.play(GrowFromCenter(br2), FadeIn(t2))
            old = VGroup(br1, t1, br2, t2)

        def visit(cue, name, first=False):
            nonlocal card, old
            i, k = split(name)
            with self.say(cue):
                if first:
                    self.play(FadeOut(old), run_time=0.4)
                else:
                    new = make(name)
                    self.play(FadeOut(VGroup(card, old), shift=UP * 0.3), FadeIn(new, shift=UP * 0.3), run_time=0.7)
                    card = new
                ix, ps = index_of(card), pos_of(card)
                ix[1].align_to(card[2][P - 1], RIGHT)
                self.play(FadeIn(ix), row.mark(i, C_IDX))
                self.play(FadeIn(ps))
                fly = Text(str(k), font=MONO, font_size=36, weight=BOLD, color=C_HLL).move_to(ps[1])
                target = row.cells[i].get_top() + UP * 0.35
                self.play(fly.animate.move_to(target), run_time=0.8)
                cur = row.values[i]
                if k > cur:
                    self.play(FadeOut(fly, target_position=row.cells[i]), row.set_value(i, k), run_time=0.6)
                    self.play(Indicate(row.nums[i], color=C_MAYBE))
                    note = VGroup()
                else:
                    note = Text(f"{k} ≤ {cur}: no change", font_size=24, color=C_DIM).next_to(fly, RIGHT, buff=0.25)
                    self.play(FadeIn(note), fly.animate.set_color(GREY_B))
                    self.wait(1.2)
                    self.play(FadeOut(fly, shift=UP * 0.3), run_time=0.5)
                self.play(row.unmark(i), run_time=0.4)
                old = VGroup(ix, ps, note)

        visit("rg_3", "ana", first=True)
        visit("rg_4", "ben")
        visit("rg_5", "ana")
        visit("rg_6", "cleo")
        visit("rg_7", "dan")

        with self.say("rg_8"):
            self.play(FadeOut(VGroup(card, old)), run_time=0.4)
            f = MathTex(r"R[i] \;\leftarrow\; \max(R[i],\ k)", font_size=56, color=C_MAYBE).move_to(UP * 1.7)
            s = Text("constant time, however many items you add", font_size=26, color=C_DIM).next_to(f, DOWN, buff=0.35)
            self.play(Write(f))
            self.play(FadeIn(s))

        with self.say("rg_9"):
            self.play(FadeOut(VGroup(f, s)), run_time=0.4)
            cnt_l = Text("distinct visitors:", font_size=34).move_to(UP * 1.7 + LEFT * 0.6)
            cnt = Integer(4, font_size=56, color=C_MAYBE).next_to(cnt_l, RIGHT, buff=0.35)
            self.play(FadeIn(cnt_l), FadeIn(cnt), run_time=0.5)
            for n in range(5, len(VISITORS) + 1):
                i, k = split(VISITORS[n - 1])
                dot = Dot(row.cells[i].get_top() + UP * 1.1, color=C_ITEM, radius=0.09)
                cnt.set_value(n).next_to(cnt_l, RIGHT, buff=0.35)
                anims = [dot.animate(rate_func=linear).move_to(row.cells[i].get_top())]
                if k > row.values[i]:
                    anims.append(row.set_value(i, k))
                self.play(*anims, run_time=0.13)
                self.remove(dot)
            assert row.values == FINAL
            self.play(Circumscribe(VGroup(row.cells), color=C_MAYBE))
        self.clear_all()


# ======================================================================
class S05Estimate(NarratedScene):
    def construct(self):
        self.section_title(4, "From registers to a count")
        row = RegisterRow(FINAL).move_to(UP * 1.9)

        with self.say("es_1"):
            q = Text("?", font_size=110, weight=BOLD, color=C_MAYBE).move_to(DOWN * 0.8)
            self.play(FadeIn(row))
            self.play(FadeIn(q, scale=1.5))

        with self.say("es_2"):
            self.play(FadeOut(q), run_time=0.3)
            pw = VGroup(*[Text(str(2 ** r), font_size=30).next_to(row.idx[i], DOWN, buff=0.55)
                          for i, r in enumerate(FINAL)])
            pl = MathTex(r"2^M", font_size=40, color=C_DIM).next_to(pw, LEFT, buff=0.5)
            self.play(FadeIn(pl), LaggedStart(*[TransformFromCopy(row.nums[i], pw[i]) for i in range(M)], lag_ratio=0.12),
                      run_time=2)

        with self.say("es_3"):
            out = FINAL.index(max(FINAL))
            am = VGroup(Text("ordinary mean", font_size=30, color=C_FP), Text(f"{ARITH:.1f}", font_size=44, color=C_FP))
            am.arrange(DOWN, buff=0.2).move_to(LEFT * 4 + DOWN * 1.3)
            tm = VGroup(Text("true share", font_size=30), Text("40 / 8 = 5", font_size=44))
            tm.arrange(DOWN, buff=0.2).move_to(DOWN * 1.3)
            self.play(pw[out].animate.set_color(C_FP), Create(SurroundingRectangle(pw[out], color=C_FP, buff=0.12)))
            self.play(FadeIn(am, shift=UP * 0.2))
            self.play(FadeIn(tm, shift=UP * 0.2))

        with self.say("es_4"):
            hm = VGroup(Text("harmonic mean", font_size=30, color=C_NO), Text(f"{HARM:.1f}", font_size=44, color=C_NO))
            hm.arrange(DOWN, buff=0.2).move_to(RIGHT * 4 + DOWN * 1.3)
            self.play(FadeIn(hm, shift=UP * 0.2))
            self.play(Circumscribe(hm, color=C_NO))

        with self.say("es_5"):
            self.clear_all(0.4)
            f = MathTex("E", "=", r"\alpha", r"\cdot", "m", r"\cdot", r"\underbrace{\frac{m}{\sum_j 2^{-M_j}}}_{\text{harmonic mean}}",
                        font_size=60).move_to(UP * 1.2)
            f[2].set_color(C_IDX)
            f[4].set_color(C_MAYBE)
            f[6].set_color(C_NO)
            self.play(Write(f), run_time=2)
            self.play(Indicate(f[4]), run_time=0.8)
            self.play(Indicate(f[2]), run_time=0.8)

        with self.say("es_6"):
            n = MathTex(rf"E = {alpha(M):.3f} \times 8 \times {HARM:.2f} \approx", rf"{estimate(FINAL):.1f}", font_size=50)
            n[1].set_color(C_MAYBE)
            n.move_to(DOWN * 0.9)
            t = Text("true count: 40", font_size=32, color=C_NO).next_to(n, DOWN, buff=0.4)
            self.play(Write(n))
            self.play(FadeIn(t, shift=UP * 0.2))

        with self.say("es_7"):
            self.clear_all(0.4)
            e = MathTex(r"\text{standard error} \approx \frac{1.04}{\sqrt{m}}", font_size=60, color=C_MAYBE).move_to(UP * 1.8)
            l1 = MathTex(r"m = 8:", r"\quad 37\%", font_size=46).move_to(DOWN * 0.1)
            l1[1].set_color(C_FP)
            self.play(Write(e))
            self.play(FadeIn(l1, shift=UP * 0.2))

        with self.say("es_8"):
            l2 = MathTex(r"m = 16{,}384:", r"\quad 0.81\%", font_size=46).next_to(l1, DOWN, buff=0.45)
            l2[1].set_color(C_NO)
            l3 = MathTex(r"16{,}384 \times 6 \text{ bits} = 12 \text{ KB}", font_size=40, color=C_HLL).next_to(l2, DOWN, buff=0.45)
            self.play(FadeIn(l2, shift=UP * 0.2))
            self.play(FadeIn(l3, shift=UP * 0.2))

        with self.say("es_9"):
            self.clear_all(0.4)
            xs = [10 ** (1 + 4 * i / 80) for i in range(81)]
            pts = [round(x) for x in xs]
            ax = Axes(x_range=[1, 5, 1], y_range=[-40, 40, 20], x_length=10, y_length=4.2, tips=False,
                      axis_config={"color": C_DIM}, x_axis_config={"include_ticks": False}).move_to(UP * 0.55 + RIGHT * 0.2)
            yl = VGroup(*[Text(f"{v:+d}%" if v else "0", font_size=20, color=C_DIM).next_to(ax.c2p(1, v), LEFT, buff=0.15)
                          for v in (-40, -20, 0, 20, 40)])
            xl = VGroup(*[Text(f"{10 ** v:,}", font_size=20, color=C_DIM).next_to(ax.c2p(v, -40), DOWN, buff=0.12)
                          for v in range(1, 6)])
            xt = Text("true distinct count", font_size=22, color=C_DIM).next_to(xl, DOWN, buff=0.1)
            yt = Text("error of the estimate", font_size=22, color=C_DIM).next_to(ax, UP, buff=0.15).align_to(yl, LEFT)
            self.play(Create(ax), FadeIn(yl), FadeIn(xl), FadeIn(xt), FadeIn(yt), run_time=0.8)
            legend = VGroup()
            for m, seed, col in ((64, 3, C_FP), (1024, 3, C_HLL), (16384, 3, C_NO)):
                err = simulate(m, pts, seed)
                g = VMobject(stroke_color=col, stroke_width=4)
                g.set_points_as_corners([ax.c2p(math.log10(p), max(-40, min(40, 100 * v))) for p, v in zip(pts, err)])
                legend.add(VGroup(Line(ORIGIN, RIGHT * 0.5, color=col, stroke_width=5),
                                  Text(f"m = {m:,}", font_size=22, color=col)).arrange(RIGHT, buff=0.15))
                legend.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(ax.c2p(4.3, -30))
                self.play(Create(g, rate_func=linear), FadeIn(legend[-1]), run_time=1.8)

        with self.say("es_10"):
            self.clear_all(0.4)
            rows = VGroup(*[VGroup(Text(n, font_size=34), Text("12 KB", font_size=34, color=C_HLL),
                                   Text("±0.81%", font_size=34, color=C_NO)) for n in
                            ("100 thousand", "100 million", "100 billion")])
            for i, r in enumerate(rows):
                for c, x in zip(r, (-3.4, 0.8, 3.8)):
                    c.move_to([x, 1.4 - i, 0])
            hd = VGroup(*[Text(t, font_size=24, color=C_DIM).move_to([x, 2.4, 0]) for t, x in
                          (("distinct items", -3.4), ("memory", 0.8), ("typical error", 3.8))])
            self.play(FadeIn(hd), LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in rows], lag_ratio=0.4), run_time=2)

        with self.say("es_11"):
            self.clear_all(0.4)
            sp = RegisterRow([0, 0, 2, 0, 0, 0, 1, 0, 0, 0], cell=0.9, show_index=False).move_to(UP * 1.2)
            t1 = Text("mostly empty registers", font_size=28, color=C_DIM).next_to(sp, UP, buff=0.35)
            t2 = Text("few items: count the zeros instead", font_size=30, color=C_MAYBE).next_to(sp, DOWN, buff=0.5)
            t3 = MathTex(r"E = m \ln\!\left(\frac{m}{\text{zeros}}\right)", font_size=46).next_to(t2, DOWN, buff=0.35)
            t4 = Text("“linear counting”", font_size=24, color=C_DIM).next_to(t3, RIGHT, buff=0.5)
            self.play(FadeIn(sp), FadeIn(t1))
            self.play(FadeIn(t2), Write(t3), FadeIn(t4))
        self.clear_all()


# ======================================================================
class S06Merge(NarratedScene):
    def construct(self):
        self.section_title(5, "Merging sketches")
        a = RegisterRow(hll(MONDAY), color=C_ITEM, cell=0.8, font_size=32, show_index=False).move_to(UP * 2.2 + RIGHT * 1.2)
        b = RegisterRow(hll(TUESDAY), color=PINK, cell=0.8, font_size=32, show_index=False).move_to(UP * 0.9 + RIGHT * 1.2)
        la = Text("Monday", font_size=32, color=C_ITEM).next_to(a, LEFT, buff=0.5)
        lb = Text("Tuesday", font_size=32, color=PINK).next_to(b, LEFT, buff=0.5)

        with self.say("mg_1"):
            self.play(FadeIn(la), FadeIn(a))
            self.play(FadeIn(lb), FadeIn(b))

        with self.say("mg_2"):
            c1 = Circle(1.05, color=C_ITEM, fill_opacity=0.2).move_to(DOWN * 1.35 + LEFT * 2.4)
            c2 = Circle(1.05, color=PINK, fill_opacity=0.2).move_to(DOWN * 1.35 + LEFT * 1.2)
            ns = VGroup(Text("15", font_size=28).move_to(c1.get_center() + LEFT * 0.45),
                        Text("10", font_size=28).move_to((c1.get_center() + c2.get_center()) / 2),
                        Text("15", font_size=28).move_to(c2.get_center() + RIGHT * 0.45))
            w = VGroup(VGroup(Text("25 + 25 = 50", font_size=32), cross_mark(scale=0.9)).arrange(RIGHT, buff=0.3),
                       VGroup(Text("distinct: 40", font_size=32), check_mark(scale=0.9)).arrange(RIGHT, buff=0.3))
            w.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(DOWN * 1.35 + RIGHT * 2.6)
            self.play(FadeIn(c1), FadeIn(c2), FadeIn(ns))
            self.play(FadeIn(w[0]))
            self.play(FadeIn(w[1]))
            venn = VGroup(c1, c2, ns, w)

        with self.say("mg_3"):
            self.play(FadeOut(venn), run_time=0.4)
            u = RegisterRow([0] * M, cell=0.8, font_size=32, show_index=False).move_to(DOWN * 0.8 + RIGHT * 1.2)
            lu = Text("max", font_size=32, color=C_HLL).next_to(u, LEFT, buff=0.5)
            self.play(FadeIn(u), FadeIn(lu))
            for i in range(M):
                win = a if a.values[i] >= b.values[i] else b
                self.play(Indicate(win.nums[i], color=C_MAYBE, scale_factor=1.5), u.set_value(i, FINAL[i]), run_time=0.55)

        with self.say("mg_4"):
            t = Text("identical to one sketch of all 40 visitors", font_size=30, color=C_NO).next_to(u, DOWN, buff=0.5)
            t.set_x(0)
            self.play(Circumscribe(u.cells, color=C_NO), FadeIn(t))

        with self.say("mg_5"):
            self.clear_all(0.4)
            srv = VGroup(*[labeled_box(f"server {n}", "12 KB", C_ITEM, 2.3, 1.1, 24) for n in ("1", "2", "3", "…")])
            srv.arrange(RIGHT, buff=0.5).move_to(UP * 1.9)
            tot = labeled_box("merged sketch", "12 KB", C_HLL, 3.6, 1.2, 28).move_to(DOWN * 1.2)
            ar = [Arrow(s.get_bottom(), tot.get_top() + RIGHT * (i - 1.5) * 0.6, buff=0.12, color=C_DIM, stroke_width=4)
                  for i, s in enumerate(srv)]
            self.play(LaggedStart(*[FadeIn(s) for s in srv], lag_ratio=0.15))
            self.play(LaggedStart(*[GrowArrow(x) for x in ar], lag_ratio=0.1))
            self.play(FadeIn(tot, shift=DOWN * 0.2))
        self.clear_all()


# ======================================================================
class S07Variants(NarratedScene):
    def construct(self):
        self.section_title(6, "Newer variants")

        def card(name, year, color):
            n = Text(name, font_size=46, weight=BOLD, color=color)
            y = Text(year, font_size=26, color=C_DIM)
            return VGroup(n, y).arrange(DOWN, buff=0.2).move_to(UP * 2.0)

        with self.say("vr_1"):
            c = card("HyperLogLog++", "Heule, Nunkesser, Hall · Google · 2013", C_HLL)
            self.play(FadeIn(c, shift=UP * 0.2))

        with self.say("vr_2"):
            fs = VGroup(*[bullet_row(t, True, 30) for t in ("64-bit hashes", "bias correction at small counts",
                                                           "compact form for nearly empty sketches")])
            fs.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(DOWN * 0.4)
            self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.3) for f in fs], lag_ratio=0.6), run_time=3)

        with self.say("vr_3"):
            self.clear_all(0.4)
            c = card("HyperLogLogLog", "Karppa, Pagh · 2022", C_HLL)

            def regs(nbits, color):
                return VGroup(*[Square(0.5, stroke_color=color, fill_color=color, fill_opacity=0.3)
                                for _ in range(nbits)]).arrange(RIGHT, buff=0.05)
            r6 = VGroup(regs(6, C_HLL), Text("6 bits", font_size=26, color=C_DIM)).arrange(RIGHT, buff=0.3)
            r3 = VGroup(regs(3, C_NO), Text("3 bits, with rare large values stored separately", font_size=26,
                                            color=C_DIM)).arrange(RIGHT, buff=0.3)
            VGroup(r6, r3).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.1)
            res = VGroup(bullet_row("about 40% smaller", True), bullet_row("much slower inserts", False))
            res.arrange(RIGHT, buff=1.0).move_to(DOWN * 1.7)
            self.play(FadeIn(c), FadeIn(r6))
            self.play(TransformFromCopy(r6[0], r3[0]), FadeIn(r3[1]))
            self.play(FadeIn(res[0]))
            self.play(FadeIn(res[1]))

        with self.say("vr_4"):
            self.clear_all(0.4)
            c = card("UltraLogLog", "Otmar Ertl · Dynatrace Research · VLDB 2024", C_ULL)
            r = VGroup(regs(6, C_HLL), regs(2, C_ULL)).arrange(RIGHT, buff=0.05).scale(1.6).move_to(DOWN * 0.3)
            b1 = Brace(r[0], DOWN, color=C_HLL)
            b2 = Brace(r[1], DOWN, color=C_ULL)
            t1 = Text("6 bits", font_size=28, color=C_HLL).next_to(b1, DOWN, buff=0.1)
            t2 = Text("+ 2 bits", font_size=28, color=C_ULL).next_to(b2, DOWN, buff=0.1)
            self.play(FadeIn(c), FadeIn(r[0]), FadeIn(b1), FadeIn(t1))
            self.play(FadeIn(r[1], shift=LEFT * 0.4), FadeIn(b2), FadeIn(t2))
        self.clear_all()


# ======================================================================
class S08Ultra(NarratedScene):
    """How UltraLogLog registers work (continues the chapter started in S07Variants)."""

    def ladder(self, seen, top=7, color=C_HLL):
        """Values 1..top as boxes; seen ones are filled."""
        g = VGroup()
        for v in range(1, top + 1):
            on = v in seen
            s = Square(0.62, stroke_color=color if on else GREY_D, stroke_width=2.5,
                       fill_color=color, fill_opacity=0.45 if on else 0)
            g.add(VGroup(s, Text(str(v), font=MONO, font_size=26, color=WHITE if on else GREY_D).move_to(s)))
        return g.arrange(RIGHT, buff=0.1)

    def construct(self):
        self.add(self.header("UltraLogLog"))

        with self.say("ul_1"):
            q = Text("Bigger registers, less memory?", font_size=48, weight=BOLD).move_to(UP * 0.7)
            s = Text("HyperLogLog forgets everything below the record", font_size=30, color=C_DIM).next_to(q, DOWN, buff=0.5)
            self.play(Write(q))
            self.play(FadeIn(s))

        with self.say("ul_2"):
            self.play(FadeOut(VGroup(q, s)), run_time=0.4)
            l1 = self.ladder({1, 2, 3, 4, 5, 6}).move_to(LEFT * 2.0 + UP * 1.6)
            l2 = self.ladder({1, 2, 3, 6}).move_to(LEFT * 2.0 + DOWN * 0.5)
            t1 = Text("register A: values seen", font_size=24, color=C_DIM).next_to(l1, UP, buff=0.2).align_to(l1, LEFT)
            t2 = Text("register B: values seen", font_size=24, color=C_DIM).next_to(l2, UP, buff=0.2).align_to(l2, LEFT)
            self.play(FadeIn(l1), FadeIn(t1), FadeIn(l2), FadeIn(t2))
            self.play(*[Create(SurroundingRectangle(l[3:5], color=C_ULL, buff=0.08)) for l in (l1, l2)])

        with self.say("ul_3"):
            m1 = Text("probably\nmany items", font_size=30, line_spacing=1.0, color=C_NO).next_to(l1, RIGHT, buff=0.8)
            m2 = Text("maybe just\na lucky 6", font_size=30, line_spacing=1.0, color=C_MAYBE).next_to(l2, RIGHT, buff=0.8)
            self.play(FadeIn(m1, shift=RIGHT * 0.2))
            self.play(FadeIn(m2, shift=RIGHT * 0.2))
            h = Text("HyperLogLog stores 6 for both", font_size=30, color=C_FP).move_to(DOWN * 2.1)
            self.play(FadeIn(h))

        # ---- the register layout and a worked example
        def reg(r):
            bits = Bits(f"{r:08b}", font_size=46, step=0.62)
            boxes = VGroup(*[Square(0.62, stroke_color=C_HLL if i < 6 else C_ULL, stroke_width=2.5).move_to(b)
                             for i, b in enumerate(bits)])
            for i, b in enumerate(bits):
                b.set_color(C_HLL if i < 6 else C_ULL)
            return VGroup(boxes, bits).move_to(UP * 1.5)

        with self.say("ul_4"):
            self.play(*[FadeOut(m) for m in self.mobjects[1:]], run_time=0.4)
            box = reg(0)
            b1 = Brace(box[0][:6], UP, color=C_HLL, buff=0.1)
            b2 = Brace(box[0][6:], UP, color=C_ULL, buff=0.1)
            n1 = Text("record u", font_size=26, color=C_HLL).next_to(b1, UP, buff=0.08)
            n2 = Text("u−1, u−2 seen?", font_size=26, color=C_ULL).next_to(b2, UP, buff=0.08)
            n2.shift(RIGHT * 0.6)
            self.play(FadeIn(box), GrowFromCenter(b1), FadeIn(n1))
            self.play(GrowFromCenter(b2), FadeIn(n2))

        lad = self.ladder(set(), 8).move_to(DOWN * 1.5 + RIGHT * 0.6)
        ll = Text("values", font_size=24, color=C_DIM).next_to(lad, LEFT, buff=0.35)
        seen, frame, prev = set(), None, None
        for step, (key, k, r) in enumerate(zip(("ul_5", "ul_6", "ul_7", "ul_8"), ULL_STEPS, ULL_STATES)):
            with self.say(key):
                if step == 0:
                    self.play(FadeIn(lad), FadeIn(ll), run_time=0.6)
                inc = VGroup(Text("incoming value:", font_size=28, color=C_DIM),
                             Text(str(k), font=MONO, font_size=44, weight=BOLD, color=C_MAYBE)).arrange(RIGHT, buff=0.25)
                inc.move_to(UP * 0.35)
                outs = [FadeOut(prev)] if prev else []
                self.play(FadeIn(inc, shift=DOWN * 0.2), *outs, run_time=0.7)
                prev = inc
                seen.add(k)
                u = r >> 2
                newlad = self.ladder(seen, 8).move_to(lad)
                for v in seen:
                    if v < u - 2:  # forgotten by the register
                        newlad[v - 1].set_opacity(0.25)
                nf = VGroup(SurroundingRectangle(newlad[u - 3:u - 1], color=C_ULL, buff=0.05),
                            SurroundingRectangle(newlad[u - 1], color=C_HLL, buff=0.05))
                self.play(Transform(lad, newlad), *([Transform(frame, nf)] if frame else [Create(nf)]))
                frame = frame or nf
                nb = reg(r)
                changed = [i for i in range(8) if f"{r:08b}"[i] != f"{ULL_STATES[step - 1] if step else 0:08b}"[i]]
                self.play(Transform(box, nb))
                self.play(*[Indicate(box[1][i], color=C_MAYBE, scale_factor=1.4) for i in changed])
                dec = Text(f"u = {u};   {u - 1}: {'seen' if r & 2 else 'no'},   {u - 2}: {'seen' if r & 1 else 'no'}",
                           font_size=26).move_to(DOWN * 0.5)
                self.play(FadeIn(dec), run_time=0.5)
                prev = VGroup(inc, dec)

        with self.say("ul_9"):
            self.play(*[FadeOut(m) for m in self.mobjects[1:]], run_time=0.4)
            a = VGroup(*[Rectangle(width=0.6, height=0.5, stroke_color=C_HLL, fill_color=C_HLL, fill_opacity=0.35)
                         for _ in range(15)]).arrange(RIGHT, buff=0.06)
            # Same error: registers needed scale with MVP / register size (4.63/8 versus 6.48/6).
            b = VGroup(*[Rectangle(width=0.8, height=0.5, stroke_color=C_ULL, fill_color=C_ULL, fill_opacity=0.35)
                         for _ in range(8)]).arrange(RIGHT, buff=0.06)
            la = Text("HyperLogLog: more, smaller registers", font_size=26, color=C_HLL)
            lb = Text("UltraLogLog: fewer, larger registers", font_size=26, color=C_ULL)
            VGroup(la, a, lb, b).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(UP * 0.5)
            lb.shift(DOWN * 0.3)
            b.shift(DOWN * 0.3)
            same = Text("same accuracy", font_size=28, color=C_DIM).next_to(b, DOWN, buff=0.5)
            self.play(FadeIn(la), FadeIn(a))
            self.play(FadeIn(lb), FadeIn(b))
            self.play(FadeIn(same))

        # ---- memory comparison, from the memory-variance products in Ertl's papers
        base = 12.0
        data = [("HyperLogLog", 6.48, C_HLL, ""), ("UltraLogLog (fast estimator)", 4.94, C_ULL, "−24%"),
                ("UltraLogLog", 4.63, C_ULL, "−28%"), ("ExaLogLog", 3.67, C_NO, "−43%")]
        bars = VGroup()
        for i, (n, mvp, col, pct) in enumerate(data):
            assert not pct or abs((1 - mvp / 6.48) * 100 - int(pct[1:-1])) < 0.75
            y = 1.7 - i * 0.95
            lab = Text(n, font_size=24, color=col).move_to([0, y, 0]).align_to([-1.9, 0, 0], RIGHT)
            bar = Rectangle(width=5.4 * mvp / 6.48, height=0.5, stroke_width=0, fill_color=col, fill_opacity=0.75)
            bar.move_to([0, y, 0]).align_to([-1.6, 0, 0], LEFT)
            val = Text(f"{base * mvp / 6.48:.1f} KB  {pct}", font_size=24).next_to(bar, RIGHT, buff=0.2)
            bars.add(VGroup(lab, bar, val))

        def show(b):
            return AnimationGroup(FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2]))

        with self.say("ul_10"):
            self.play(*[FadeOut(m) for m in self.mobjects[1:]], run_time=0.4)
            t = Text("memory for a 0.81% error (theory)", font_size=26, color=C_DIM).move_to(UP * 2.5)
            self.play(FadeIn(t), show(bars[0]))
            self.play(show(bars[2]))
            self.play(show(bars[1]))

        with self.say("ul_11"):
            tr = VGroup(*[bullet_row(x, True, 24) for x in ("constant-time inserts", "ignores duplicates", "mergeable")])
            tr.arrange(RIGHT, buff=0.7).move_to(DOWN * 2.15)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in tr], lag_ratio=0.5), run_time=2)

        with self.say("ul_12"):
            self.play(show(bars[3]))
            self.play(Indicate(bars[3][2], color=C_NO))
        self.clear_all()


# ======================================================================
class S09ProsCons(NarratedScene):
    def construct(self):
        self.section_title(7, "Pros and cons")
        pros = ["Tiny, fixed memory", "Fast inserts", "Merges without extra error"]
        cons = ["Only an estimate", "Half the error: 4× memory", "No deletions", "Only a count, no items"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, 28) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        crow = VGroup(*[bullet_row(t, False, 28) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        ccol.move_to(UP * 0.35).align_to(RIGHT * 0.6, LEFT)
        pcol.align_to(LEFT * 6.2, LEFT).align_to(ccol, UP)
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
class S10Uses(NarratedScene):
    def construct(self):
        self.section_title(8, "Where it shines")

        with self.say("u_1"):
            t = Text("How many different…?", font_size=52, weight=BOLD, color=C_HLL).move_to(UP * 0.5)
            self.play(Write(t))

        def bar_chart():
            return VGroup(*[Rectangle(width=0.28, height=h, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.8)
                            for h in (0.5, 0.9, 0.7, 1.2)]).arrange(RIGHT, buff=0.1, aligned_edge=DOWN)

        def plan():
            pts = [UP * 0.55, LEFT * 0.55, RIGHT * 0.55, DOWN * 0.55 + LEFT * 0.95, DOWN * 0.55 + LEFT * 0.15]
            edges = [(0, 1), (0, 2), (1, 3), (1, 4)]
            return VGroup(*[Line(pts[a], pts[b], color=C_DIM) for a, b in edges],
                          *[Dot(p, radius=0.13, color=C_IDX) for p in pts])

        def fan():
            src = Dot(LEFT * 0.8, radius=0.14, color=C_FP)
            ends = [Dot(RIGHT * 0.7 + UP * y, radius=0.07, color=C_DIM) for y in (-0.6, -0.3, 0, 0.3, 0.6)]
            return VGroup(*[Line(src.get_center(), e.get_center(), color=C_FP, stroke_width=2) for e in ends], src, *ends)

        specs = [("Web analytics", "unique visitors", bar_chart(), C_ITEM),
                 ("Data warehouses", "approx. COUNT(DISTINCT)", database_icon(C_FILTER, scale=0.8), C_FILTER),
                 ("Query optimizers", "distinct values per column", plan(), C_IDX),
                 ("Network security", "distinct addresses contacted", fan(), C_FP)]
        cards = VGroup()
        for name, desc, icon, col in specs:
            box = RoundedRectangle(corner_radius=0.2, width=5.9, height=2.1, stroke_color=col, fill_color=col, fill_opacity=0.08)
            icon.move_to(box.get_left() + RIGHT * 1.15)
            txt = VGroup(Text(name, font_size=28, weight=BOLD), Text(desc, font_size=19, color=C_DIM))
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
            term = RoundedRectangle(corner_radius=0.15, width=8.4, height=4.3, stroke_color=C_DIM,
                                    fill_color="#05080f", fill_opacity=1).move_to(UP * 0.4)
            lines = [("> PFADD monday ana ben", "(integer) 1"), ("> PFADD tuesday ana cleo", "(integer) 1"),
                     ("> PFMERGE both monday tuesday", "OK"), ("> PFCOUNT both", "(integer) 3")]
            txt = VGroup()
            for cmd, res in lines:
                txt.add(Text(cmd, font=MONO, font_size=24), Text(res, font=MONO, font_size=24, color=C_NO))
            txt.arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to(term)
            self.play(FadeIn(term), run_time=0.5)
            for k in range(0, len(txt), 2):
                self.play(AddTextLetterByLetter(txt[k], run_time=0.8), run_time=0.8)
                self.play(FadeIn(txt[k + 1]), run_time=0.3)
            self.play(*[txt[k][1:3].animate.set_color(C_HLL) for k in range(0, len(txt), 2)])
        self.clear_all()


# ======================================================================
class S11NotUse(NarratedScene):
    def construct(self):
        self.section_title(9, "When not to use it")
        items = [("Exact numbers", "count exactly"), ("Small sets", "a plain hash set"),
                 ("“Have I seen this?”", "Bloom or cuckoo filter"), ("“How often?”", "count-min sketch"),
                 ("Items that expire", "registers can't forget"), ("Small overlaps", "lost in the error")]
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
class S12Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_HLL)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))

        card = hash_card("cleo").move_to(UP * 2.0)
        row = RegisterRow([0] * M, cell=0.85, font_size=32).move_to(UP * 0.1)
        with self.say("s_2"):
            self.play(FadeIn(card), FadeIn(row))
            i, k = split("cleo")
            self.play(Indicate(card[2][:P], color=C_IDX), row.mark(i, C_IDX))
            self.play(Indicate(card[2][P:P + k], color=C_HLL), row.set_value(i, k))

        with self.say("s_3"):
            self.play(row.unmark(i), *[row.set_value(j, v) for j, v in enumerate(FINAL)])
            f = MathTex(r"E = \alpha\, m \cdot \frac{m}{\sum_j 2^{-M_j}}", font_size=46, color=C_MAYBE).move_to(DOWN * 1.7)
            self.play(Write(f))

        with self.say("s_4"):
            self.play(FadeOut(VGroup(card, f, row)), run_time=0.4)
            a = RegisterRow(hll(MONDAY)[:4], color=C_ITEM, show_index=False, cell=0.75, font_size=30)
            b = RegisterRow(hll(TUESDAY)[:4], color=PINK, show_index=False, cell=0.75, font_size=30)
            c = RegisterRow(FINAL[:4], show_index=False, cell=0.75, font_size=30)
            VGroup(a, b).arrange(RIGHT, buff=1.2).move_to(UP * 1.4)
            c.move_to(DOWN * 0.9)
            mx = Text("max", font_size=32, color=C_HLL).move_to(UP * 0.3)
            ar = [Arrow(s.get_bottom(), c.get_top() + d * 0.5, buff=0.12, color=C_DIM, stroke_width=4)
                  for s, d in ((a, LEFT), (b, RIGHT))]
            self.play(FadeIn(a), FadeIn(b))
            self.play(*[GrowArrow(x) for x in ar], FadeIn(mx), FadeIn(c))

        with self.say("s_5"):
            self.play(FadeOut(VGroup(a, b, c, mx, *ar)), run_time=0.4)
            sq = VGroup(*[Square(0.8, stroke_color=C_HLL if j < 6 else C_ULL, fill_color=C_HLL if j < 6 else C_ULL,
                                 fill_opacity=0.35) for j in range(8)]).arrange(RIGHT, buff=0.08).move_to(UP * 0.9)
            t = Text("UltraLogLog: +2 bits per register, −28% memory", font_size=32, color=C_ULL).next_to(sq, DOWN, buff=0.6)
            self.play(FadeIn(sq[:6]))
            self.play(FadeIn(sq[6:], shift=LEFT * 0.4), FadeIn(t))

        with self.say("s_6"):
            self.play(FadeOut(VGroup(sq, t)), run_time=0.4)
            q = Text("“About how many?”", font_size=52, weight=BOLD).move_to(UP * 0.8)
            r = Text("billions of items, a few kilobytes", font_size=34, color=C_HLL).next_to(q, DOWN, buff=0.5)
            self.play(Write(q))
            self.play(FadeIn(r, shift=UP * 0.2))

        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD)))
        self.wait(1)
        self.clear_all()
