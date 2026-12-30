"""Quotient filters: history, how they work, their variants, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import random

from manim import *

from common import *

# ---------------------------------------------------------------- example data
# The worked example: 7-bit fingerprints, cut into a 3-bit quotient and a 4-bit remainder.
Q_BITS, R_BITS = 3, 4
FP = {"cat": 0b001_0011, "dog": 0b100_0101, "owl": 0b001_1010, "fox": 0b010_1100, "bat": 0b001_0111, "hen": 0b111_1001,
      "rat": 0b011_0110, "gnu": 0b100_0101}  # rat and gnu are never inserted
MEMBERS = ["cat", "dog", "owl", "fox", "bat", "hen"]  # in insertion order
COLOR = {"cat": BLUE_C, "dog": GREEN_C, "owl": GOLD_C, "fox": ORANGE, "bat": PURPLE_B, "hen": MAROON_B,
         "rat": BLUE_C, "gnu": BLUE_C}
C_META = (C_QUO, BLUE_B, C_MAYBE)


def cut(name, r_bits=R_BITS):
    """(quotient, remainder) of an item's fingerprint."""
    return FP[name] >> r_bits, FP[name] & ((1 << r_bits) - 1)


def quo_s(name, r_bits=R_BITS):
    return format(cut(name, r_bits)[0], f"0{Q_BITS + R_BITS - r_bits}b")


def rem_s(name, r_bits=R_BITS):
    return format(cut(name, r_bits)[1], f"0{r_bits}b")


def place(quotients):
    """Slots for a sorted list of quotients: each item takes its own slot, or the next free one."""
    out, last = [], -1
    for q in quotients:
        last = max(q, last + 1)
        out.append(last)
    return out


def layout(members, r_bits=R_BITS):
    """Item -> slot."""
    order = sorted(members, key=lambda n: FP[n])
    slots = place([cut(n, r_bits)[0] for n in order])
    assert slots[-1] < 2 ** (Q_BITS + R_BITS - r_bits), "the example must not wrap around"
    return dict(zip(order, slots))


def metadata(members):
    """The three bits of every slot: occupied, continuation, shifted."""
    where, prev = layout(members), None
    bits = [[0, 0, 0] for _ in range(2 ** Q_BITS)]
    for n, s in where.items():
        q = cut(n)[0]
        bits[q][0] = 1
        bits[s][1] = int(q == prev)
        bits[s][2] = int(s != q)
        prev = q
    return bits


FULL = layout(MEMBERS)
META = metadata(MEMBERS)

# Sanity checks for the claims in the narration.
assert FP["cat"] == 19 and cut("cat") == (1, 3)
assert FULL == {"cat": 1, "bat": 2, "owl": 3, "fox": 4, "dog": 5, "hen": 7}
assert layout(["cat", "dog", "owl"])["owl"] == 2 and layout(["cat", "dog", "owl", "fox"])["fox"] == 3
assert [s for s in range(8) if META[s][0]] == [1, 2, 4, 7]
assert [s for s in range(8) if META[s][1]] == [2, 3] and [s for s in range(8) if META[s][2]] == [2, 3, 4, 5]
assert cut("fox") == (2, 0b1100) and not META[cut("rat")[0]][0]
assert FP["gnu"] == FP["dog"] and layout([m for m in MEMBERS if m != "bat"])["dog"] == cut("dog")[0]


def simulate(load, n=120, seed=29):
    """Cluster lengths around a simulated table with n slots, as a list of slot -> cluster number (or None)."""
    rnd = random.Random(seed)
    big = 4096  # simulate a large table and show a window of it
    slots = place(sorted(rnd.randrange(big) for _ in range(round(load * big))))
    used = {s for s in slots if s < big}
    start = next(s for s in range(1000, big) if s not in used)
    out, k = [], 0
    for s in range(start, start + n):
        if s in used:
            out.append(k)
        else:
            k += 1
            out.append(None)
    return out


def run_lengths(view):
    ids = [c for c in view if c is not None]
    return [ids.count(c) for c in sorted(set(ids))]


SIMS = {a: simulate(a) for a in (0.50, 0.75, 0.90)}
_mean = [sum(v) / len(v) for v in map(run_lengths, SIMS.values())]
assert _mean[0] < _mean[1] < _mean[2]
# The visible window should be about as full as the caption says.
assert all(abs(sum(c is not None for c in v) / len(v) - a) < 0.06 for a, v in SIMS.items())


def fly_together(scene, parts, whole):
    """Copies of `parts` move into one place and become `whole`."""
    copies = [p.copy() for p in parts]
    scene.play(*[c.animate.move_to(whole).set_opacity(0.2) for c in copies], run_time=0.9)
    scene.play(*[FadeOut(c) for c in copies], FadeIn(whole, scale=1.1), run_time=0.5)


def bench_people(colors, spacing=0.75):
    return VGroup(*[person_icon(c, 0.9) for c in colors]).arrange(RIGHT, buff=spacing - 0.55)


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Quotient Filters", font_size=80, weight=BOLD)
        sub = Text("Fingerprints, cut in two and kept in order", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        deco = split_fp("001", "0011", 40).next_to(sub, DOWN, buff=0.5)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(FadeIn(deco[0], shift=RIGHT * 0.3), FadeIn(deco[1], shift=LEFT * 0.3), run_time=1.0)
        self.wait(1)
        self.play(FadeOut(VGroup(title, sub, deco)))

        with self.say("intro_1"):
            rows = VGroup(*[VGroup(Text(n, font_size=36, weight=BOLD, color=c), bullet_row("delete items", ok, 32)).arrange(RIGHT, buff=0.8)
                            for n, c, ok in (("Bloom", C_BLOOM, False), ("cuckoo", C_CUCKOO, True))]).arrange(DOWN, buff=0.8)
            rows[1][1].align_to(rows[0][1], LEFT)
            rows[1][0].align_to(rows[0][0], LEFT)
            rows.move_to(UP * 0.5)
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(FadeIn(rows[1], shift=UP * 0.2))

        with self.say("intro_2"):
            self.clear_all(0.4)

            def box(w, col, label):
                b = RoundedRectangle(corner_radius=0.12, width=w, height=1.0, stroke_color=col, fill_color=col, fill_opacity=0.25)
                return VGroup(b, Text(label, font_size=26).move_to(b))
            a = VGroup(box(1.9, C_CUCKOO, "full"), Arrow(LEFT * 0.6, RIGHT * 0.6, color=C_DIM), box(3.8, C_CUCKOO, "bigger")).arrange(RIGHT, buff=0.3)
            b = VGroup(box(1.9, C_CUCKOO, "A"), Text("+", font_size=40), box(1.9, C_CUCKOO, "B"), Arrow(LEFT * 0.6, RIGHT * 0.6, color=C_DIM),
                       box(3.8, C_CUCKOO, "A and B")).arrange(RIGHT, buff=0.3)
            VGroup(a, b).arrange(DOWN, buff=0.9).move_to(UP * 0.4)
            self.play(FadeIn(a))
            self.play(FadeIn(cross_mark(scale=1.8).move_to(a[1])))
            self.play(FadeIn(b))
            self.play(FadeIn(cross_mark(scale=1.8).move_to(b[3])))

        with self.say("intro_3"):
            self.clear_all(0.4)
            nm = Text("The quotient filter", font_size=60, weight=BOLD, color=C_QUO).move_to(UP * 1.9)
            hs = [1.5, 0.5, 1.9, 0.9, 2.3, 1.2, 0.7]
            cols = [BLUE_C, GREEN_C, GOLD_C, ORANGE, PURPLE_B, MAROON_B, TEAL_C]
            bars = [Rectangle(width=0.6, height=h, stroke_width=0, fill_color=c, fill_opacity=0.85) for h, c in zip(hs, cols)]
            xs = [(-3 + k) * 0.85 for k in range(7)]
            for b, x in zip(bars, xs):
                b.move_to([x, -1.6, 0], aligned_edge=DOWN)
            self.play(Write(nm), *[FadeIn(b) for b in bars])
            order = sorted(range(7), key=lambda k: hs[k])
            self.play(*[bars[k].animate.set_x(xs[p]) for p, k in enumerate(order)], run_time=1.6)

        with self.say("intro_4"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "Growing and merging", "How accurate, how big", "Variants",
                      "Pros and cons", "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(f"{i + 1}", font_size=28, color=C_QUO, weight=BOLD), Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                            for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.26).move_to(UP * 0.2)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.35), run_time=2.5)
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")
        line = Line(LEFT * 6.2, RIGHT * 6.2, color=C_DIM, stroke_width=3).move_to(UP * 2.0)
        marks = VGroup()
        for k, (y, n) in enumerate([("1973", "Knuth's exercise"), ("1984", "compact tables"), ("2005", "theory"), ("2012", "quotient filter")]):
            col = C_QUO if k == 3 else C_DIM
            d = Dot(line.point_from_proportion((k + 0.5) / 4), color=col, radius=0.09)
            marks.add(VGroup(d, Text(y, font_size=26, color=col, weight=BOLD).next_to(d, UP, buff=0.18),
                             Text(n, font_size=22, color=col).next_to(d, DOWN, buff=0.18)))
        stage = DOWN * 0.7

        with self.say("hist_1"):
            self.play(Create(line))
            self.play(FadeIn(marks[0], shift=UP * 0.2))
            book = labeled_box("The Art of Computer\nProgramming, vol. 3", "Donald Knuth", BLUE_D, 4.6, 2.0, 28).move_to(stage + LEFT * 3.0)
            key = VGroup(fp_label("part A", C_QUO, 26, 1.7, 0.7), fp_label("part B", C_REM, 26, 1.7, 0.7)).arrange(RIGHT, buff=0.05).move_to(stage + RIGHT * 3.0)
            kl = Text("one key", font_size=26, color=C_DIM).next_to(key, UP, buff=0.3)
            st = Text("stored", font_size=26, color=C_REM).next_to(key[1], DOWN, buff=0.3)
            self.play(FadeIn(book, shift=UP * 0.2))
            self.play(FadeIn(key), FadeIn(kl))
            self.play(FadeIn(st), Indicate(key[1], color=C_REM))
        with self.say("hist_2"):
            po = Text("the position", font_size=26, color=C_QUO).next_to(key[0], DOWN, buff=0.3).shift(LEFT * 0.2)
            self.play(key[0].animate.set_opacity(0.3), FadeIn(po))
            self.play(Indicate(po, color=C_QUO))

        with self.say("hist_3"):
            self.play(FadeOut(VGroup(book, key, kl, st, po)), FadeIn(marks[1], shift=UP * 0.2), run_time=0.6)
            nm = Text("John Cleary", font_size=36, weight=BOLD).move_to(stage + UP * 0.9)
            tb = SlotTable(7, 1.0, 0.7, 20).move_to(stage + DOWN * 0.7)
            bitsg = VGroup(*[VGroup(*[Dot(radius=0.06, color=c) for c in C_META]).arrange(RIGHT, buff=0.1).next_to(c, UP, buff=0.12) for c in tb.cells])
            self.play(FadeIn(nm), FadeIn(tb))
            self.play(LaggedStart(*[FadeIn(b, scale=1.5) for b in bitsg], lag_ratio=0.12))
            body = VGroup(nm, tb, bitsg)

        with self.say("hist_4"):
            self.play(FadeOut(body), FadeIn(marks[2], shift=UP * 0.2), run_time=0.6)
            ppl = VGroup(*[VGroup(person_icon(C_DIM), Text(n, font_size=26)).arrange(DOWN, buff=0.2)
                           for n in ("Anna Pagh", "Rasmus Pagh", "S. Srinivasa Rao")]).arrange(RIGHT, buff=1.2)
            body = VGroup(ppl, pill("“An Optimal Bloom Filter Replacement”", C_FILTER, font_size=28)).arrange(DOWN, buff=0.5).move_to(stage)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in ppl], lag_ratio=0.25))
            self.play(FadeIn(body[1]))

        with self.say("hist_5"):
            self.play(FadeOut(body), FadeIn(marks[3], shift=UP * 0.2), run_time=0.6)
            grp = VGroup(*[person_icon(C_QUO if k == 0 else C_DIM, 0.95) for k in range(9)]).arrange(RIGHT, buff=0.35)
            body = VGroup(grp, Text("Michael Bender and eight co-authors", font_size=30)).arrange(DOWN, buff=0.5).move_to(stage)
            self.play(LaggedStart(*[FadeIn(p) for p in grp], lag_ratio=0.1))
            self.play(FadeIn(body[1]))

        with self.say("hist_6"):
            ti = pill("“Don't Thrash: How to Cache Your Hash on Flash”", C_QUO, font_size=32).move_to(stage + DOWN * 1.0)
            self.play(body.animate.shift(UP * 0.55))
            self.play(FadeIn(ti, shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "Cut the fingerprint in two")
        tb = SlotTable().move_to(DOWN * 1.2)

        with self.say("id_1"):
            it = pill("cat", COLOR["cat"], font_size=32)
            ar = Arrow(LEFT * 0.7, RIGHT * 0.7, color=C_DIM)
            fp = fp_label("0010011", C_MAYBE, 32, 2.35, 0.66)
            VGroup(it, ar, fp).arrange(RIGHT, buff=0.4).move_to(UP * 1.8)
            hl = Text("hash", font_size=24, color=C_DIM).next_to(ar, UP, buff=0.1)
            fl = Text("fingerprint", font_size=24, color=C_MAYBE).next_to(fp, UP, buff=0.2)
            self.play(FadeIn(it))
            self.play(GrowArrow(ar), FadeIn(hl), FadeIn(fp, shift=RIGHT * 0.2), FadeIn(fl))

        with self.say("id_2"):
            sp = split_fp(quo_s("cat"), rem_s("cat"), 34).move_to(fp).shift(RIGHT * 0.45)
            self.play(FadeOut(fp), FadeOut(fl), FadeIn(sp))
            self.play(sp[0].animate.shift(LEFT * 0.12), sp[1].animate.shift(RIGHT * 0.35))
            ql = Text("quotient", font_size=26, color=C_QUO).next_to(sp[0], UP, buff=0.2).shift(LEFT * 0.2)
            rl = Text("remainder", font_size=26, color=C_REM).next_to(sp[1], UP, buff=0.2).shift(RIGHT * 0.2)
            self.play(FadeIn(ql, shift=UP * 0.2))
            self.play(FadeIn(rl, shift=UP * 0.2))

        with self.say("id_3"):
            assert 19 // 16 == 1 and 19 % 16 == 3
            dv = MathTex("19", r"\div 16 =", "1", r"\ \text{ remainder }\ ", "3", font_size=54).move_to(DOWN * 0.4)
            dv[2].set_color(C_QUO)
            dv[4].set_color(C_REM)
            self.play(Write(dv[:2]))
            self.play(FadeIn(dv[2], scale=1.4), Indicate(sp[0], color=C_QUO))
            self.play(FadeIn(dv[3:], scale=1.2), Indicate(sp[1], color=C_REM))

        with self.say("id_4"):
            self.play(FadeOut(dv), FadeIn(tb), run_time=0.6)
            down = Arrow(sp[0].get_bottom(), tb.cells[1].get_top(), color=C_QUO, buff=0.12)
            self.play(GrowArrow(down))
            self.play(tb.cells[1].animate.set_fill(C_QUO, 0.35), tb.idx[1].animate.set_color(C_QUO).scale(1.4))

        ch = tb.chip("cat", rem_s("cat"), COLOR["cat"], 1)
        with self.say("id_5"):
            mv = sp[1].copy()
            self.play(mv.animate.move_to(tb.cells[1]).scale(0.7), run_time=1.0)
            self.play(FadeOut(mv), FadeIn(ch), tb.cells[1].animate.set_fill(C_FILTER, 0.07))

        with self.say("id_6"):
            self.play(FadeOut(VGroup(down, sp, ql, rl, it, ar, hl)), run_time=0.5)
            back = split_fp(quo_s("cat"), rem_s("cat"), 34).move_to(UP * 1.8)
            a1 = Text("slot 1", font_size=26, color=C_QUO).next_to(back[0], UP, buff=0.2).shift(LEFT * 0.2)
            a2 = Text("stored", font_size=26, color=C_REM).next_to(back[1], UP, buff=0.2).shift(RIGHT * 0.2)
            self.play(TransformFromCopy(tb.idx[1], back[0]), FadeIn(a1))
            self.play(TransformFromCopy(ch, back[1]), FadeIn(a2))
            self.play(Circumscribe(back, color=C_MAYBE))

        with self.say("id_7"):
            self.play(FadeOut(VGroup(back, a1, a2)), run_time=0.4)
            o = pill("owl", COLOR["owl"], font_size=30).move_to([tb.cells[1].get_x(), 1.5, 0])
            ar = Arrow(o.get_bottom(), tb.cells[1].get_top(), color=COLOR["owl"], buff=0.1)
            self.play(FadeIn(o), GrowArrow(ar))
            self.play(FadeIn(Text("?", font_size=64, weight=BOLD, color=C_FP).next_to(ar, RIGHT, buff=0.3), scale=1.5))
        self.clear_all()


# ======================================================================
class S04Insert(NarratedScene):
    def arrive(self, name):
        """Show a new item with its fingerprint above the table, and point at its own slot."""
        p = pill(name, COLOR[name], font_size=30)
        sp = split_fp(quo_s(name), rem_s(name), 28)
        g = VGroup(p, sp).arrange(RIGHT, buff=0.35).move_to(UP * 2.4)
        q = cut(name)[0]
        home = SurroundingRectangle(self.tb.cells[q], color=C_QUO, buff=0.05, stroke_width=5)
        self.play(FadeIn(g, shift=DOWN * 0.2), run_time=0.7)
        self.play(Indicate(sp[0], color=C_QUO), Create(home), run_time=0.8)
        self.card, self.home = g, home

    def settle(self, name, present, run_time=1.2):
        """Move everybody to their place once `name` has joined."""
        where = layout(present)
        new = self.tb.chip(name, rem_s(name), COLOR[name], where[name])
        moves = [self.chips[n].animate.move_to(self.tb.cells[s]) for n, s in where.items()
                 if n in self.chips and abs(self.chips[n].get_x() - self.tb.cells[s].get_x()) > 0.01]
        if moves:
            self.play(LaggedStart(*reversed(moves), lag_ratio=0.3), run_time=run_time)
        self.play(ReplacementTransform(self.card, new), FadeOut(self.home), run_time=0.9)
        self.chips[name] = new

    def construct(self):
        self.section_title(3, "Making room")
        self.tb = tb = SlotTable().move_to(DOWN * 0.4)
        self.chips = {"cat": tb.chip("cat", rem_s("cat"), COLOR["cat"], 1)}

        with self.say("in_1"):
            self.play(FadeIn(tb), FadeIn(self.chips["cat"]))
            self.arrive("dog")
            self.settle("dog", ["cat", "dog"])
        with self.say("in_2"):
            self.arrive("owl")
            self.play(Wiggle(self.chips["cat"]))
        with self.say("in_3"):
            self.settle("owl", ["cat", "dog", "owl"])
        with self.say("in_4"):
            br = Brace(VGroup(self.chips["cat"], self.chips["owl"]), UP, color=C_QUO)
            bl = Text("a run: quotient 1", font_size=26, color=C_QUO).next_to(br, UP, buff=0.12)
            self.play(GrowFromCenter(br), FadeIn(bl))
            self.play(Indicate(self.chips["cat"][1][1], color=C_REM), run_time=0.8)
            self.play(Indicate(self.chips["owl"][1][1], color=C_REM), run_time=0.8)
        with self.say("in_5"):
            self.play(FadeOut(br), FadeOut(bl), run_time=0.4)
            self.arrive("fox")
            self.settle("fox", ["cat", "dog", "owl", "fox"])
        with self.say("in_6"):
            self.arrive("bat")
            c, o = self.chips["cat"], self.chips["owl"]
            gap = Arrow([(c.get_x() + o.get_x()) / 2, 1.2, 0], [(c.get_x() + o.get_x()) / 2, 0.2, 0], color=COLOR["bat"], buff=0)
            self.play(GrowArrow(gap))
            self.gap = gap
        with self.say("in_7"):
            self.play(FadeOut(self.gap), run_time=0.3)
            self.settle("bat", ["cat", "dog", "owl", "fox", "bat"], run_time=2.0)
            seq = sorted(self.chips, key=lambda n: FP[n])
            ppl = bench_people([COLOR[n] for n in seq]).move_to(DOWN * 2.05)
            bench = Line(ppl.get_left() + LEFT * 0.2, ppl.get_right() + RIGHT * 0.2, color=C_DIM, stroke_width=6).next_to(ppl, DOWN, buff=0.05)
            self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.3) for p in ppl], lag_ratio=0.15), Create(bench))
            self.bench = VGroup(ppl, bench)
        with self.say("in_8"):
            self.play(FadeOut(self.bench), run_time=0.3)
            self.arrive("hen")
            self.settle("hen", MEMBERS)
            seq = sorted(MEMBERS, key=lambda n: FP[n])
            nums = VGroup(*[Text(str(FP[n]), font_size=28, weight=BOLD, color=COLOR[n]).move_to([self.chips[n].get_x(), 0.75, 0]) for n in seq])
            assert [FP[n] for n in seq] == sorted(FP[n] for n in seq)
            ar = Arrow([nums[0].get_x() - 0.4, 1.35, 0], [nums[-1].get_x() + 0.4, 1.35, 0], color=C_QUO, buff=0)
            al = Text("fingerprints, in order", font_size=26, color=C_QUO).next_to(ar, UP, buff=0.12)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in nums], lag_ratio=0.2), GrowArrow(ar), FadeIn(al), run_time=1.6)
        self.clear_all()


# ======================================================================
class TableScene(NarratedScene):
    """Shared set-up: the full table, with metadata rows above it."""

    AT = RIGHT * 1.0 + DOWN * 0.65

    def build(self):
        self.tb = SlotTable()
        self.tb.shift(self.AT - self.tb.cells.get_center())
        self.chips = {n: self.tb.chip(n, rem_s(n), COLOR[n], s) for n, s in FULL.items()}
        self.labels = [self.tb.meta_label(r, C_META[r]) for r in range(3)]
        self.bits = [[self.tb.meta_bit(r, s, META[s][r], C_META[r]) for s in range(8)] for r in range(3)]

    def slot_box(self, s, color, buff=0.03):
        return SurroundingRectangle(self.tb.cells[s], color=color, buff=buff, stroke_width=6)


class S05Metadata(TableScene):
    def show_row(self, r, run_time=1.4):
        self.play(FadeIn(self.labels[r], shift=RIGHT * 0.2), LaggedStart(*[FadeIn(b) for b in self.bits[r]], lag_ratio=0.08), run_time=run_time)

    def construct(self):
        self.section_title(4, "Three extra bits")
        self.build()
        tb, chips = self.tb, self.chips

        with self.say("mb_1"):
            self.play(FadeIn(tb), *[FadeIn(c) for c in chips.values()])
            h = self.slot_box(2, C_QUO)
            hl = Text("fox's own slot", font_size=26, color=C_QUO).next_to(tb.idx[2], DOWN, buff=0.2)
            self.play(Create(h), FadeIn(hl))
            path = CurvedArrow(tb.cells[2].get_top() + UP * 0.08, tb.cells[4].get_top() + UP * 0.08, angle=-PI / 2, color=COLOR["fox"])
            self.play(Create(path), Indicate(chips["fox"], color=COLOR["fox"]))
        with self.say("mb_2"):
            self.play(FadeOut(VGroup(h, hl, path)), run_time=0.4)
            self.show_row(0)
        with self.say("mb_3"):
            self.play(LaggedStart(*[Indicate(VGroup(self.bits[0][s], tb.idx[s]), color=C_QUO, scale_factor=1.5) for s in (1, 2, 4, 7)], lag_ratio=0.4), run_time=2.4)
        with self.say("mb_4"):
            self.show_row(1)
            self.play(*[Indicate(chips[n], color=C_META[1]) for n in ("bat", "owl")])
            links = VGroup(*[CurvedArrow(tb.cells[s].get_bottom() + DOWN * 0.42, tb.cells[s - 1].get_bottom() + DOWN * 0.42,
                                         angle=-PI / 2, color=C_META[1], tip_length=0.15) for s in (2, 3)])
            self.play(Create(links[0]), Create(links[1]))
        with self.say("mb_5"):
            self.play(FadeOut(links), run_time=0.3)
            self.show_row(2)
            self.play(LaggedStart(*[Indicate(chips[n], color=C_META[2]) for n in ("bat", "owl", "fox", "dog")], lag_ratio=0.25), run_time=1.8)
        with self.say("mb_6"):
            br = Brace(tb.cells[1:6], DOWN, color=WHITE, buff=0.5)
            bl = Text("one cluster", font_size=28).next_to(br, DOWN, buff=0.12)
            self.play(GrowFromCenter(br), FadeIn(bl))
            self.play(Create(self.slot_box(1, WHITE)), Indicate(self.bits[2][1], color=WHITE, scale_factor=1.8))
        self.clear_all()


# ======================================================================
class S06Lookup(TableScene):
    VERDICT = DOWN * 2.2

    def ask(self, name):
        p = pill(name + "?", C_ITEM, font_size=30)
        sp = split_fp(quo_s(name), rem_s(name), 28)
        g = VGroup(p, sp).arrange(RIGHT, buff=0.35).move_to(UP * 2.75)
        self.play(FadeIn(g, shift=DOWN * 0.2), run_time=0.6)
        return g

    def verdict(self, text, color):
        return Text(text, font_size=34, weight=BOLD, color=color).move_to(self.VERDICT)

    def pointer(self, s, color=WHITE):
        return Triangle(color=color, fill_opacity=1).scale(0.14).move_to([self.tb.cells[s].get_x(), self.tb.idx.get_y() - 0.38, 0])

    def construct(self):
        self.section_title(5, "Lookups and deletes")
        self.build()
        tb, chips, bits = self.tb, self.chips, self.bits
        everything = VGroup(tb, *chips.values(), *self.labels, *[b for r in bits for b in r])

        with self.say("q_1"):
            self.play(FadeIn(everything))
            q = self.ask("fox")
            ptr = self.pointer(2)
            self.play(FadeIn(ptr), Indicate(q[1][0], color=C_QUO))
            ring = Circle(radius=0.22, color=C_QUO, stroke_width=4).move_to(bits[0][2])
            self.play(Create(ring))
        with self.say("q_2"):
            r2 = Circle(radius=0.22, color=C_META[2], stroke_width=4).move_to(bits[2][2])
            self.play(FadeOut(ring), Create(r2))
            self.play(ptr.animate.move_to(self.pointer(1)), r2.animate.move_to(bits[2][1]), run_time=1.2)
            st = Text("start of the cluster", font_size=24).next_to(ptr, DOWN, buff=0.15)
            self.play(FadeIn(st))
        with self.say("q_3"):
            self.play(FadeOut(r2), FadeOut(st), run_time=0.3)
            for k, s in enumerate((1, 2)):
                rg = Circle(radius=0.22, color=C_QUO, stroke_width=4).move_to(bits[0][s])
                n = Text(str(k + 1), font_size=30, weight=BOLD, color=C_QUO).next_to(rg, UP, buff=0.12)
                self.play(Create(rg), FadeIn(n, scale=1.4), run_time=0.9)
                if k == 0:
                    marks = VGroup(rg, n)
                else:
                    marks.add(rg, n)
            assert sum(META[s][0] for s in range(1, 3)) == 2
        with self.say("q_4"):
            run1 = SurroundingRectangle(tb.cells[1:4], color=C_DIM, buff=0.03, stroke_width=5)
            l1 = Text("run 1", font_size=24, color=C_DIM).move_to([tb.cells[2].get_x() + 0.6, self.pointer(1).get_y(), 0])
            self.play(Create(run1), FadeIn(l1))
            run2 = self.slot_box(4, C_QUO)
            l2 = Text("run 2", font_size=24, color=C_QUO).next_to(self.pointer(4), RIGHT, buff=0.2)
            self.play(ptr.animate.move_to(self.pointer(4)), Create(run2), FadeIn(l2), run_time=1.2)
            self.play(Indicate(q[1][1], color=C_REM), Indicate(chips["fox"], color=C_MAYBE))
            v = self.verdict("probably yes", C_MAYBE)
            self.play(FadeIn(v, scale=1.2))
        with self.say("q_5"):
            self.play(FadeOut(VGroup(q, ptr, marks, run1, l1, run2, l2, v)), run_time=0.4)
            q = self.ask("rat")
            ptr = self.pointer(3)
            rg = Circle(radius=0.22, color=C_NO, stroke_width=4).move_to(bits[0][3])
            self.play(FadeIn(ptr), Create(rg))
            v = self.verdict("definitely not", C_NO)
            self.play(FadeIn(v, scale=1.2))
        with self.say("q_6"):
            self.play(FadeOut(VGroup(q, ptr, rg, v)), run_time=0.4)
            q = self.ask("gnu")
            bx = self.slot_box(5, C_FP)
            self.play(Create(bx), Indicate(chips["dog"], color=C_FP))
            v = self.verdict("“probably yes”: a false positive", C_FP)
            self.play(FadeIn(v, scale=1.2))
        with self.say("q_7"):
            self.clear_all(0.4)

            def strip(name, col, js, y):
                st = VGroup(*[Rectangle(width=0.17, height=0.6, stroke_color=C_DIM, stroke_width=1, fill_color=col, fill_opacity=0.95 if j in js else 0.06)
                              for j in range(52)]).arrange(RIGHT, buff=0).move_to([1.2, y, 0])
                return VGroup(Text(name, font_size=28, color=col).next_to(st, LEFT, buff=0.35), st)
            a = strip("quotient", C_QUO, range(22, 27), 1.2)
            b = strip("Bloom", C_BLOOM, (3, 11, 20, 29, 34, 41, 49), -0.6)
            na = Text("one small neighborhood", font_size=26, color=C_DIM).next_to(a[1], DOWN, buff=0.2)
            nb = Text("jumps all over memory", font_size=26, color=C_DIM).next_to(b[1], DOWN, buff=0.2)
            self.play(FadeIn(a), FadeIn(na))
            self.play(FadeIn(b), FadeIn(nb))
        with self.say("d_1"):
            self.clear_all(0.4)
            tb2 = SlotTable().move_to(DOWN * 0.1)
            ch = {n: tb2.chip(n, rem_s(n), COLOR[n], s) for n, s in FULL.items()}
            self.play(FadeIn(tb2), *[FadeIn(c) for c in ch.values()], run_time=0.6)
            rm = pill("delete bat", C_FP, font_size=28).move_to(UP * 2.2)
            self.play(FadeIn(rm), Indicate(ch["bat"], color=C_FP))
            self.play(FadeOut(ch["bat"], shift=UP * 0.8))
            rest = layout([m for m in MEMBERS if m != "bat"])
            self.play(LaggedStart(*[ch[n].animate.move_to(tb2.cells[rest[n]]) for n in ("owl", "fox", "dog")], lag_ratio=0.35), run_time=1.6)
            hm = Text("dog is home", font_size=26, color=COLOR["dog"]).next_to(tb2.cells[4], UP, buff=0.25)
            self.play(FadeIn(hm), Indicate(tb2.idx[4], color=COLOR["dog"], scale_factor=1.6))
        with self.say("d_2"):
            self.play(FadeOut(rm), FadeOut(hm), run_time=0.3)
            bad = VGroup(pill("delete gnu", C_FP, font_size=28), Text("never added!", font_size=26, color=C_FP)).arrange(RIGHT, buff=0.3).move_to(UP * 2.2)
            self.play(FadeIn(bad))
            self.play(ch["dog"].animate.set_opacity(0.15), FadeIn(cross_mark(scale=1.6).move_to(ch["dog"])))
            self.play(FadeIn(Text("now dog is lost", font_size=28, color=C_FP).move_to(DOWN * 1.6)))
        self.clear_all()


# ======================================================================
class S07GrowMerge(NarratedScene):
    def construct(self):
        self.section_title(6, "Growing and merging")
        seq = sorted(MEMBERS, key=lambda n: FP[n])

        old = SlotTable(8, 1.25, 0.85, 20).move_to(UP * 1.9)
        chips = {n: old.chip(n, rem_s(n), COLOR[n], s) for n, s in FULL.items()}
        with self.say("g_1"):
            self.play(FadeIn(old), *[FadeIn(c) for c in chips.values()])
            tags = VGroup(pill("sorted", C_QUO, font_size=30), pill("complete fingerprints", C_REM, font_size=30)).arrange(RIGHT, buff=0.8).move_to(DOWN * 0.6)
            self.play(FadeIn(tags[0], shift=UP * 0.2))
            self.play(FadeIn(tags[1], shift=UP * 0.2))
        new = SlotTable(16, 0.82, 0.85, 18).move_to(DOWN * 1.6)
        with self.say("g_2"):
            self.play(FadeOut(tags), FadeIn(new, shift=UP * 0.2))
            t16 = MathTex(r"2^4 = 16", font_size=44, color=C_QUO).move_to(UP * 0.2)
            self.play(FadeIn(t16))
        with self.say("g_3"):
            self.play(FadeOut(t16), run_time=0.3)
            before = VGroup(Text("cat", font_size=28, color=COLOR["cat"]), split_fp(quo_s("cat"), rem_s("cat"), 30)).arrange(RIGHT, buff=0.3).move_to(UP * 0.2 + LEFT * 2.6)
            after = split_fp(quo_s("cat", 3), rem_s("cat", 3), 30).move_to(UP * 0.2 + RIGHT * 2.4)
            ar = Arrow(before.get_right(), after.get_left(), color=C_DIM, buff=0.3)
            self.play(FadeIn(before))
            self.play(GrowArrow(ar), TransformFromCopy(before[1], after), run_time=1.3)
            self.play(Indicate(after[0], color=C_QUO))
        big = layout(MEMBERS, 3)
        with self.say("g_4"):
            self.play(FadeOut(VGroup(before, after, ar)), run_time=0.3)
            moved = []
            for n in seq:
                c = new.chip(n, rem_s(n, 3), COLOR[n], big[n])
                self.play(TransformFromCopy(chips[n], c), run_time=0.75)
                moved.append(c)
        with self.say("g_5"):
            pr = VGroup(Text("remainder: 4 bits → 3 bits", font_size=28, color=C_REM), Text("errors when full: × 2", font_size=28, color=C_FP)).arrange(RIGHT, buff=0.9).move_to(UP * 0.15)
            self.play(FadeIn(pr[0], shift=UP * 0.2))
            self.play(FadeIn(pr[1], shift=UP * 0.2))

        # ---- merging: small tables of fingerprints, shown as plain numbers
        a, b = [5, 19, 44, 77, 90], [12, 23, 60, 71, 101]
        ca, cb = BLUE_C, GOLD_C

        def row(vals, col, y, x0, dx=1.0):
            return [fp_label(str(v), col, 26, 0.86, 0.62).move_to([x0 + k * dx, y, 0]) for k, v in enumerate(vals)]
        ra, rb = row(a, ca, 2.1, -1.2), row(b, cb, 0.9, -1.2)
        la = Text("machine A", font_size=28, color=ca).move_to([-3.4, 2.1, 0])
        lb = Text("machine B", font_size=28, color=cb).move_to([-3.4, 0.9, 0])
        with self.say("g_6"):
            self.clear_all(0.4)
            self.play(FadeIn(la), *[FadeIn(m) for m in ra])
            self.play(FadeIn(lb), *[FadeIn(m) for m in rb])
        with self.say("g_7"):
            merged = sorted([(v, m, ca) for v, m in zip(a, ra)] + [(v, m, cb) for v, m in zip(b, rb)], key=lambda t: t[0])
            out = VGroup()
            for k, (v, m, col) in enumerate(merged):
                t = fp_label(str(v), col, 26, 0.86, 0.62).move_to([-4.5 + k, -1.2, 0])
                out.add(t)
                self.play(TransformFromCopy(m, t), m.animate.set_opacity(0.2), run_time=0.55)
            self.play(FadeIn(Text("one filter, still in order", font_size=28, color=C_QUO).next_to(out, DOWN, buff=0.35)))

        # ---- flash
        with self.say("g_8"):
            self.clear_all(0.4)
            rows = VGroup()
            for name, col, y in (("in order", C_NO, 1.3), ("jumping around", C_FP, -0.8)):
                st = VGroup(*[Square(0.55, stroke_color=C_DIM, stroke_width=2) for _ in range(14)]).arrange(RIGHT, buff=0).move_to([1.6, y, 0])
                rows.add(VGroup(Text(name, font_size=28, color=col).next_to(st, LEFT, buff=0.35), st))
            self.play(FadeIn(rows))
            d1 = Dot(color=C_NO, radius=0.16).move_to(rows[0][1][0])
            d2 = Dot(color=C_FP, radius=0.16).move_to(rows[1][1][2])
            self.play(FadeIn(d1), FadeIn(d2), run_time=0.3)
            hops = [9, 4, 12]
            assert len(set(hops)) == 3
            self.play(d1.animate(rate_func=linear).move_to(rows[0][1][13]),
                      Succession(*[d2.animate(path_arc=-1.2).move_to(rows[1][1][j]) for j in hops]), run_time=3.2)
        with self.say("g_9"):
            self.clear_all(0.4)
            wall = DashedLine(LEFT * 6, RIGHT * 6, color=C_DIM).move_to(UP * 1.05)
            m = Text("memory", font_size=26, color=C_DIM).move_to([-5.1, 1.9, 0])
            f = Text("flash", font_size=26, color=C_DIM).move_to([-5.1, 0.1, 0])

            def bar(w, y, fill, col=C_QUO):
                o = Rectangle(width=w, height=0.6, stroke_color=col, stroke_width=3).move_to([0.6, y, 0])
                i = Rectangle(width=max(w * fill, 0.01), height=0.6, stroke_width=0, fill_color=col, fill_opacity=0.6).align_to(o, LEFT).set_y(y)
                return VGroup(o, i)
            mem = bar(1.8, 1.9, 0.0)
            l1, l2 = bar(4.2, 0.1, 0.0, C_REM), bar(8.4, -1.2, 0.35, C_REM)
            self.play(Create(wall), FadeIn(m), FadeIn(f), FadeIn(mem), FadeIn(l1), FadeIn(l2))
            for k in (1, 2):
                self.play(Transform(mem[1], bar(1.8, 1.9, 1.0)[1]), run_time=0.8)
                drop = mem[1].copy()
                self.play(drop.animate.move_to(l1[0]).set_opacity(0), Transform(mem[1], bar(1.8, 1.9, 0.0)[1]),
                          Transform(l1[1], bar(4.2, 0.1, 0.43 * k, C_REM)[1]), run_time=0.9)
            ar = Arrow(l1.get_bottom(), l2.get_top(), color=C_REM, buff=0.08)
            self.play(GrowArrow(ar), Transform(l1[1], bar(4.2, 0.1, 0.0, C_REM)[1]), Transform(l2[1], bar(8.4, -1.2, 0.35 + 0.43, C_REM)[1]), run_time=1.0)
        with self.say("g_10"):
            self.clear_all(0.4)
            ttl, bars = bar_chart("Adding items on flash (authors' tests)", [("best Bloom for flash", 1, C_BLOOM, "1×"), ("merged quotient filters", 8.6, C_QUO, "8.6× to 11×")],
                                  scale=0.68, x0=-1.6, top=1.0, dy=1.4)
            self.play(FadeIn(ttl))
            self.play(grow_bar(bars[0]))
            self.play(grow_bar(bars[1]))
        self.clear_all()


# ======================================================================
ORIGINAL, BLOOM_BITS, COUNTING = (8 + 3) / 0.75, 8 * 1.44, (8 + 2.125) / 0.95
assert f"{ORIGINAL:.1f} {BLOOM_BITS:.1f} {COUNTING:.1f}" == "14.7 11.5 10.7"


class S08Math(NarratedScene):
    def construct(self):
        self.section_title(7, "How accurate, how big?")
        with self.say("m_1"):
            eps = MathTex(r"\varepsilon \lesssim \frac{1}{2^{r}}", font_size=72, color=C_MAYBE).move_to(UP * 1.2)
            rn = Text("r = bits in the remainder", font_size=26, color=C_REM).next_to(eps, DOWN, buff=0.35)
            self.play(Write(eps), FadeIn(rn))
        with self.say("m_2"):
            rows = VGroup(MathTex(r"r = 4:\quad", r"\tfrac{1}{16}", r"= 6.25\%", font_size=46),
                          MathTex(r"r = 8:\quad", r"\tfrac{1}{256}", r"\approx 0.4\%", font_size=46)).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(DOWN * 1.4)
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(FadeIn(rows[1], shift=UP * 0.2))

        def sim_row(load, y):
            w = 0.092
            cells = VGroup()
            pal = (C_QUO, C_MAYBE)
            for s, c in enumerate(SIMS[load]):
                r = Rectangle(width=w, height=0.62, stroke_width=0, fill_color=GREY_E if c is None else pal[c % 2], fill_opacity=0.6 if c is None else 0.9)
                cells.add(r.move_to([-4.3 + s * w, y, 0]))
            return VGroup(Text(f"{round(load * 100)}% full", font_size=28).move_to([-5.6, y, 0]), cells)
        rows = {a: sim_row(a, y) for a, y in ((0.50, 1.5), (0.75, 0.2), (0.90, -1.1))}
        with self.say("m_3"):
            self.clear_all(0.4)
            cap = Text("Simulated table: each colored stripe is a cluster", font_size=28, color=C_DIM).to_edge(UP, buff=0.55)
            self.play(FadeIn(cap), FadeIn(rows[0.50][0]))
            self.play(Create(rows[0.50][1], lag_ratio=0.02), run_time=1.8)
        with self.say("m_4"):
            for a in (0.75, 0.90):
                self.play(FadeIn(rows[a][0]), Create(rows[a][1], lag_ratio=0.02), run_time=1.8)
        with self.say("m_5"):
            self.clear_all(0.4)
            calc = MathTex(r"\frac{8 + 3}{0.75}", r"\approx 14.7", font_size=72).move_to(UP * 0.9)
            calc[1].set_color(C_QUO)
            lb = VGroup(Text("remainder + extra bits", font_size=26, color=C_REM), Text("÷ how full it may be", font_size=26, color=C_DIM),
                        Text("= bits per item", font_size=26, color=C_QUO)).arrange(RIGHT, buff=0.5).move_to(DOWN * 1.0)
            self.play(Write(calc[0]), FadeIn(lb[:2]))
            self.play(FadeIn(calc[1], shift=RIGHT * 0.2), FadeIn(lb[2]))
        with self.say("m_6"):
            self.clear_all(0.4)
            ttl, bars = bar_chart("Bits per item, at a 0.4% error rate", [("original quotient", ORIGINAL, C_QUO, "14.7"), ("Bloom", BLOOM_BITS, C_BLOOM, "11.5")], scale=0.45, x0=-2.2, top=1.0, dy=1.3)
            self.play(FadeIn(ttl))
            self.play(grow_bar(bars[0]))
            self.play(grow_bar(bars[1]))
        self.clear_all()


# ======================================================================
class S09Variants(NarratedScene):
    def variant_title(self, name, color=C_QUO):
        return Text(name, font_size=38, weight=BOLD, color=color).to_edge(UP, buff=0.4)

    def construct(self):
        self.section_title(8, "Variants")
        with self.say("v_1"):
            t = self.variant_title("Counting quotient filter")
            who = Text("Pandey, Bender, Johnson & Patro, 2017", font_size=28, color=C_DIM).move_to(UP * 1.2)
            pt = pill("“A General-Purpose Counting Filter:\nMaking Every Bit Count”", C_QUO, font_size=30).move_to(DOWN * 0.4)
            self.play(FadeIn(t), FadeIn(who))
            self.play(FadeIn(pt, shift=UP * 0.2))
        with self.say("v_2"):
            self.play(FadeOut(who), FadeOut(pt), run_time=0.4)

            def slot(n, y, name):
                g = VGroup(fp_label("remainder", C_REM, 24, 2.4, 0.7), *[Square(0.7, stroke_color=C_MAYBE, stroke_width=2, fill_color=C_MAYBE, fill_opacity=0.35) for _ in range(n)]).arrange(RIGHT, buff=0.08)
                g.move_to([-1.0, y, 0], aligned_edge=LEFT)
                return VGroup(Text(name, font_size=28).move_to([-3.4, y, 0]), g)
            s3, s2 = slot(3, 1.3, "original"), slot(2, 0.1, "counting")
            n3 = Text("3 bits", font_size=26, color=C_MAYBE).next_to(s3[1], RIGHT, buff=0.3)
            n2 = Text("2.125 bits", font_size=26, color=C_MAYBE).next_to(s2[1], RIGHT, buff=0.3)
            self.play(FadeIn(s3), FadeIn(n3))
            self.play(FadeIn(s2), FadeIn(n2))
            st = VGroup(*[Square(0.5, stroke_color=C_DIM, stroke_width=2) for _ in range(12)]).arrange(RIGHT, buff=0).move_to(DOWN * 1.9)
            self.play(FadeIn(st), run_time=0.5)
            jump = CurvedArrow(st[1].get_top(), st[8].get_top(), angle=-PI / 4, color=C_QUO)
            self.play(Create(jump), st[8].animate.set_fill(C_QUO, 0.8))
        with self.say("v_3"):
            self.clear_all(0.4)
            ttl, bars = bar_chart("Bits per item, at a 0.4% error rate", [("original quotient", ORIGINAL, C_QUO, "14.7"), ("Bloom", BLOOM_BITS, C_BLOOM, "11.5"),
                                                                       ("counting quotient", COUNTING, C_NO, "10.7")], scale=0.45, x0=-2.2, top=1.3, dy=1.15)
            self.play(FadeIn(ttl), FadeIn(bars[0]), FadeIn(bars[1]))
            self.play(grow_bar(bars[2]))
            self.play(Indicate(bars[2][2], color=C_NO))
        with self.say("v_4"):
            self.clear_all(0.4)
            t = self.variant_title("It counts, too")
            many = VGroup(*[fp_label("0011", BLUE_C, 20, 0.95, 0.42) for _ in range(36)]).arrange_in_grid(6, 6, buff=0.1).move_to(LEFT * 2.6 + UP * 0.2)
            ar = Arrow(LEFT * 0.6, RIGHT * 0.6, color=C_DIM).move_to(RIGHT * 2.0 + UP * 0.2)
            two = VGroup(fp_label("0011", BLUE_C, 26, 1.3, 0.62), fp_label("× 1000", C_MAYBE, 26, 1.7, 0.62)).arrange(RIGHT, buff=0.08).move_to(RIGHT * 4.6 + UP * 0.2)
            self.play(FadeIn(t), LaggedStart(*[FadeIn(m) for m in many], lag_ratio=0.03))
            self.play(GrowArrow(ar), FadeIn(two, shift=RIGHT * 0.2), many.animate.set_opacity(0.25))
        with self.say("v_5"):
            self.clear_all(0.4)
            t = self.variant_title("Vector quotient filter")
            fills = [3, 5, 2, 4, 6, 3, 1, 5]
            blocks = VGroup()
            for f in fills:
                g = VGroup(*[Rectangle(width=1.1, height=0.27, stroke_color=C_DIM, stroke_width=1.5, fill_color=C_REM, fill_opacity=0.7 if j < f else 0.05) for j in range(7)]).arrange(UP, buff=0)
                blocks.add(g)
            blocks.arrange(RIGHT, buff=0.35).move_to(DOWN * 1.0)
            it = pill("cat", COLOR["cat"], font_size=30).move_to(UP * 2.0)
            a1, a2 = [Arrow(it.get_bottom(), blocks[k].get_top(), color=COLOR["cat"], buff=0.1, stroke_width=4) for k in (1, 6)]
            assert fills[6] < fills[1]
            self.play(FadeIn(t), FadeIn(blocks), FadeIn(it))
            self.play(GrowArrow(a1), GrowArrow(a2))
            self.play(a1.animate.set_opacity(0.2), blocks[6][fills[6]].animate.set_fill(COLOR["cat"], 1), Circumscribe(blocks[6], color=COLOR["cat"]))
        with self.say("v_6"):
            self.clear_all(0.4)
            ttl, bars = bar_chart("Insert speed at 90% full (authors' tests)", [("cuckoo", 1, C_CUCKOO, "1×"), ("vector quotient", 10, C_QUO, "10×")], scale=0.62, x0=-1.8, top=1.0, dy=1.4)
            self.play(FadeIn(ttl))
            self.play(grow_bar(bars[0]))
            self.play(grow_bar(bars[1]))

        def gens(rows):
            """One row per generation of items: (label, bits left)."""
            g = VGroup()
            for k, (n, b) in enumerate(rows):
                sq = VGroup(*[Square(0.42, stroke_color=C_REM, stroke_width=2, fill_color=C_REM, fill_opacity=0.5) for _ in range(b)]).arrange(RIGHT, buff=0.05)
                y = 1.3 - 0.8 * k
                sq.move_to([-1.2, y, 0], aligned_edge=LEFT)
                g.add(VGroup(Text(n, font_size=26, color=C_DIM).move_to([-1.6, y, 0], aligned_edge=RIGHT), sq))
            return g
        with self.say("v_7"):
            self.clear_all(0.4)
            t = self.variant_title("InfiniFilter")
            g = gens([("oldest items", 5), ("older items", 6), ("recent items", 7), ("newest items", 8)])
            fl = Text("fingerprint bits", font_size=26, color=C_REM).move_to([1.0, 2.05, 0])
            self.play(FadeIn(t), FadeIn(fl))
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in g], lag_ratio=0.4), run_time=2.2)
        with self.say("v_8"):
            sh = VGroup(*[Rectangle(width=w, height=0.5, stroke_width=0, fill_color=c, fill_opacity=0.85) for w, c in ((1.2, GREY_C), (1.2, GREY_B), (2.4, C_REM), (4.8, C_QUO))]).arrange(RIGHT, buff=0.04).move_to(DOWN * 2.1)
            sl = Text("half of the items are newest", font_size=22).move_to(sh[3])
            self.play(FadeIn(sh, shift=UP * 0.2))
            self.play(FadeIn(sl), Indicate(g[3], color=C_QUO, scale_factor=1.05))
        with self.say("v_9"):
            self.clear_all(0.4)
            t = self.variant_title("Maplet: a filter with values")
            tb = SlotTable(5, 2.2, 1.2, 20).move_to(DOWN * 0.1)
            cs = VGroup()
            for s, (r, v, c) in {0: ("0110", "file 3", BLUE_C), 1: ("1011", "file 7", GOLD_C), 3: ("0001", "file 2", GREEN_C)}.items():
                cs.add(VGroup(fp_label(r, c, 24, 1.8, 0.45), fp_label(v, C_MAYBE, 20, 1.8, 0.45)).arrange(DOWN, buff=0.06).move_to(tb.cells[s]))
            self.play(FadeIn(t), FadeIn(tb))
            self.play(LaggedStart(*[FadeIn(c[0]) for c in cs], lag_ratio=0.3))
            self.play(LaggedStart(*[FadeIn(c[1], shift=UP * 0.2) for c in cs], lag_ratio=0.3))
        self.clear_all()


# ======================================================================
class S10ProsCons(NarratedScene):
    def construct(self):
        self.section_title(9, "Pros and cons")
        pros = ["Can delete, grow and merge", "Works in one small area", "Can hold counts and values"]
        cons = ["Original: slow when full, bigger", "Complicated to write", "Growing uses up fingerprint bits"]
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
class S11Uses(NarratedScene):
    def construct(self):
        self.section_title(10, "Where quotient filters shine")
        with self.say("u_1"):
            ps = VGroup(*[pill(s, c, font_size=34) for s, c in (("keeps changing", C_NO), ("keeps growing", C_QUO), ("arrives in pieces", C_REM))]).arrange(DOWN, buff=0.55).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in ps], lag_ratio=0.6), run_time=2.4)
        with self.say("u_2"):
            self.clear_all(0.4)
            dna = "GATTACAGATTGCATTACAG"
            cmap = {"G": GREEN_C, "A": BLUE_C, "T": GOLD_C, "C": MAROON_B}
            row = VGroup(*[Text(ch, font=MONO, font_size=36, weight=BOLD, color=cmap[ch]) for ch in dna]).arrange(RIGHT, buff=0.22).move_to(UP * 1.9)
            for m in row:
                m.set_y(1.9)
            self.play(LaggedStart(*[FadeIn(m) for m in row], lag_ratio=0.05))
            k = 4
            snips = [dna[i:i + k] for i in range(len(dna) - k + 1)]
            top = sorted(set(snips), key=lambda s: (-snips.count(s), snips.index(s)))[:4]
            win = SurroundingRectangle(row[:k], color=WHITE, buff=0.08)
            self.play(Create(win), run_time=0.5)
            self.play(win.animate(rate_func=linear).move_to(row[-k:]), run_time=2.0)
            cnt = VGroup(*[VGroup(Text(s, font=MONO, font_size=30), Text(f"× {snips.count(s)}", font_size=30, color=C_MAYBE)).arrange(RIGHT, buff=0.5) for s in top])
            cnt.arrange_in_grid(2, 2, buff=(1.6, 0.5)).move_to(DOWN * 0.7)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cnt], lag_ratio=0.2))
        with self.say("u_3"):
            self.clear_all(0.4)
            nm = VGroup(Text("Squeakr", font_size=56, weight=BOLD, color=C_QUO), Text("counts DNA snippets", font_size=28, color=C_DIM)).arrange(DOWN, buff=0.25).move_to(UP * 1.2)
            sv = VGroup(Text("1.5× to 4.3×", font_size=48, weight=BOLD, color=C_NO), Text("less memory (authors' tests)", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.2).move_to(DOWN * 1.0)
            self.play(FadeIn(nm, shift=UP * 0.2))
            self.play(FadeIn(sv, scale=1.2))
        chunks = VGroup(*[VGroup(database_icon(BLUE_D, None, 0.85), filter_icon(C_QUO, 0.6, None)).arrange(DOWN, buff=0.3) for _ in range(5)]).arrange(RIGHT, buff=0.95).move_to(DOWN * 0.6)
        with self.say("u_4"):
            self.clear_all(0.4)
            nm = Text("SplinterDB", font_size=40, weight=BOLD).to_edge(UP, buff=0.5)
            q = pill("who has “cat”?", C_ITEM, font_size=26).move_to(UP * 2.0)
            self.play(FadeIn(nm), LaggedStart(*[FadeIn(f) for f in chunks], lag_ratio=0.12), FadeIn(q))
            marks = VGroup(*[(check_mark(C_MAYBE, 0.8) if k == 1 else cross_mark(C_DIM, 0.8)).next_to(f, UP, buff=0.25) for k, f in enumerate(chunks)])
            self.play(LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.15))
            self.play(*[f[0].animate.set_opacity(0.15) for k, f in enumerate(chunks) if k != 1])
        with self.say("u_5"):
            self.clear_all(0.4)
            pair = VGroup(*[VGroup(database_icon(BLUE_D, None, 1.0), filter_icon(C_QUO, 0.7, None)).arrange(DOWN, buff=0.35) for _ in range(2)]).arrange(RIGHT, buff=1.2).move_to(LEFT * 3.2 + UP * 0.2)
            one = VGroup(database_icon(BLUE_D, None, 1.5), filter_icon(C_QUO, 1.05, None)).arrange(DOWN, buff=0.35).move_to(RIGHT * 3.6 + UP * 0.2)
            ar = Arrow(pair.get_right(), one.get_left(), color=C_DIM, buff=0.4)
            self.play(FadeIn(pair))
            self.play(GrowArrow(ar), run_time=0.5)
            for part in (0, 1):
                fly_together(self, [p[part] for p in pair], one[part])
        with self.say("u_6"):
            self.clear_all(0.4)
            ms = VGroup(*[VGroup(labeled_box(f"machine {k + 1}", None, C_FILTER, 2.4, 0.8, 24), filter_icon(C_QUO, 0.55, None)).arrange(RIGHT, buff=0.35) for k in range(3)]).arrange(DOWN, buff=0.5).move_to(LEFT * 3.6 + UP * 0.3)
            big = filter_icon(C_QUO, 1.8, None).move_to(RIGHT * 3.4 + UP * 0.3)
            ars = VGroup(*[Arrow(m.get_right(), big.get_left() + LEFT * 0.1, color=C_DIM, buff=0.3) for m in ms])
            self.play(LaggedStart(*[FadeIn(m) for m in ms], lag_ratio=0.3))
            self.play(*[GrowArrow(a) for a in ars])
            fly_together(self, [m[1] for m in ms], big)
        self.clear_all()


# ======================================================================
class S12NotUse(NarratedScene):
    def construct(self):
        self.section_title(11, "When not to use one")
        items = [("The set never changes", "xor filter"), ("Only adding, size known", "Bloom filter"),
                 ("Never grows or merges", "cuckoo filter"), ("Questions about ranges", "range filter"),
                 ("A wrong “yes” is unacceptable", "use an exact set")]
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
class S13Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_QUO)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))
        tb = SlotTable().move_to(DOWN * 0.7)
        chips = {n: tb.chip(n, rem_s(n), COLOR[n], s) for n, s in FULL.items()}
        with self.say("s_2"):
            sp = split_fp(quo_s("cat"), rem_s("cat"), 34).move_to([tb.cells[1].get_x() + 0.75, 1.7, 0])
            self.play(FadeIn(tb), FadeIn(sp))
            ar = Arrow(sp[0].get_bottom(), tb.cells[1].get_top(), color=C_QUO, buff=0.1)
            self.play(GrowArrow(ar))
            self.play(TransformFromCopy(sp[1], chips["cat"]))
        with self.say("s_3"):
            self.play(FadeOut(sp), FadeOut(ar), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(chips[n], shift=RIGHT * 0.4) for n in sorted(MEMBERS, key=lambda n: FP[n]) if n != "cat"], lag_ratio=0.3), run_time=1.8)
            dots = VGroup(*[VGroup(*[Dot(radius=0.07, color=C_META[r] if META[s][r] else GREY_E) for r in range(3)]).arrange(RIGHT, buff=0.12)
                            .next_to(tb.cells[s], UP, buff=0.2) for s in range(8)])
            self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in dots], lag_ratio=0.1))
        with self.say("s_4"):
            self.play(FadeOut(VGroup(tb, *chips.values(), dots)), run_time=0.4)
            ab = VGroup(*[bullet_row(s, True, 38) for s in ("delete", "grow", "merge")]).arrange(RIGHT, buff=1.1).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in ab], lag_ratio=0.5), run_time=1.8)
        with self.say("s_5"):
            self.play(FadeOut(ab), run_time=0.4)
            tr = VGroup(bullet_row("more complex", False, 34), bullet_row("slower when crowded", False, 34), bullet_row("newer versions fix much of that", True, 34))
            tr.arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(UP * 0.2)
            for r in tr:
                self.play(FadeIn(r, shift=UP * 0.2))
        with self.say("s_6"):
            self.clear_all(0.4)
            for k, (a, b, col) in enumerate([("keep it simple", "Bloom", C_BLOOM), ("items come and go", "cuckoo", C_CUCKOO), ("must grow or merge", "quotient", C_QUO)]):
                y = 1.6 - 1.2 * k
                p = pill(a, col, font_size=30)
                p.move_to([0.2 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=36, weight=BOLD, color=col).move_to([0.8, y, 0], aligned_edge=LEFT)))
        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)),
                      FadeIn(split_fp("001", "0011", 40).move_to(DOWN * 1.0), shift=UP * 0.2))
        self.wait(1)
        self.clear_all()
