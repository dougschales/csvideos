"""Ribbon filters: history, how they work, their variants, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import random

from manim import *

from common import *

# ---------------------------------------------------------------- example data
# The worked example: 8 slots, a ribbon 4 slots wide, 3-bit fingerprints.
M, W, R = 8, 4, 3
# item -> (start, coefficient pattern, fingerprint)
ITEM = {"cat": (0, 0b1100, 0b010), "dog": (3, 0b1001, 0b001), "owl": (4, 0b1010, 0b100),
        "fox": (4, 0b1101, 0b111), "bat": (1, 0b1001, 0b110), "hen": (0, 0b1011, 0b011),
        "emu": (3, 0b1100, 0b111),  # contradicts dog and owl
        "rat": (2, 0b1011, 0b110), "gnu": (1, 0b1110, 0b001)}  # never inserted
MEMBERS = ["cat", "dog", "owl", "fox", "bat", "hen"]
COLOR = {"cat": BLUE_C, "dog": GREEN_C, "owl": GOLD_C, "fox": ORANGE, "bat": PURPLE_B, "hen": TEAL_C,
         "emu": RED_C, "rat": BLUE_C, "gnu": BLUE_C}


def bits(x, n):
    return format(x, f"0{n}b")


def row_of(item):
    s, c, _ = ITEM[item]
    return c << (M - W - s)


def slots_of(item):
    return [j for j in range(M) if row_of(item) >> (M - 1 - j) & 1]


def band(items, homogeneous=False):
    """On-the-fly Gaussian elimination. Returns (rows, trace of rows hit, final (v, b))."""
    rows, trace = [None] * M, {}
    for it in items:
        v, b, hits = row_of(it), 0 if homogeneous else ITEM[it][2], []
        while v:
            i = M - v.bit_length()
            if rows[i] is None:
                rows[i] = (v, b)
                break
            hits.append(i)
            v, b = v ^ rows[i][0], b ^ rows[i][1]
        trace[it] = (hits, v, b)
    return rows, trace


def solve(rows, free):
    """Back substitution, bottom row first. `free` gives values for the empty rows."""
    z = [0] * M
    for i in reversed(range(M)):
        if rows[i] is None:
            z[i] = free[i]
            continue
        v, b = rows[i]
        for j in range(i + 1, M):
            if v >> (M - 1 - j) & 1:
                b ^= z[j]
        z[i] = b
    return z


def query(z, item):
    out = 0
    for j in slots_of(item):
        out ^= z[j]
    return out


ROWS, TRACE = band(MEMBERS)
Z = solve(ROWS, {6: 0, 7: 0})
HFREE = {6: 0b101, 7: 0b011}
HROWS, _ = band(MEMBERS + ["emu"], homogeneous=True)
HZ = solve(HROWS, HFREE)

# Sanity checks for the numbers spoken in the narration.
assert [TRACE[i][0] for i in MEMBERS] == [[], [], [], [4], [], [0, 1]]
assert ROWS[5] is not None and ROWS[2] is not None and ROWS[6] is None and ROWS[7] is None
_, _t = band(MEMBERS + ["emu"])
assert _t["emu"] == ([3, 4], 0, 0b010)
assert all(query(Z, i) == ITEM[i][2] for i in MEMBERS)
assert query(Z, "rat") == 0b101 and query(Z, "gnu") == ITEM["gnu"][2] == 0b001
assert all(query(HZ, i) == 0 for i in MEMBERS + ["emu"])


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Ribbon Filters", font_size=80, weight=BOLD)
        sub = Text("Membership as a system of equations", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        rb = ribbon_wave(10).next_to(sub, DOWN, buff=0.9)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(Create(rb), run_time=1.5)
        self.wait(1)
        self.play(FadeOut(VGroup(title, sub, rb)))

        with self.say("intro_1"):
            cells = VGroup(*[Square(0.5, stroke_color=C_DIM, stroke_width=2) for _ in range(10)]).arrange(RIGHT, buff=0)
            on = [1, 4, 6, 9]
            for i in on:
                cells[i].set_fill(C_BLOOM, 0.5)
            bt = VGroup(*[Text("1" if i in on else "0", font=MONO, font_size=22).move_to(c) for i, c in enumerate(cells)])
            bl = VGroup(Text("Bloom: bits", font_size=30, color=C_BLOOM), VGroup(cells, bt)).arrange(DOWN, buff=0.35)
            fps = VGroup(*[fp_label(s, C_CUCKOO) for s in ("A7", "3C", "88", "5E", "19")]).arrange(RIGHT, buff=0.12)
            ck = VGroup(Text("cuckoo: fingerprints", font_size=30, color=C_CUCKOO), fps).arrange(DOWN, buff=0.35)
            both = VGroup(bl, ck).arrange(RIGHT, buff=1.0).move_to(UP * 1.6)
            parts = VGroup(fp_label("5B", C_XOR), MathTex(r"\oplus"), fp_label("E2", C_XOR), MathTex(r"\oplus"),
                           fp_label("1E", C_XOR), MathTex("="), fp_label("A7", C_XOR)).arrange(RIGHT, buff=0.2)
            xr = VGroup(Text("xor: fingerprints, spread over 3 slots", font_size=30, color=C_XOR),
                        parts).arrange(DOWN, buff=0.35).move_to(DOWN * 0.8)
            self.play(FadeIn(both[0], shift=UP * 0.2))
            self.play(FadeIn(both[1], shift=UP * 0.2))
            self.play(FadeIn(xr, shift=UP * 0.2))

        with self.say("intro_2"):
            self.clear_all(0.4)
            items = VGroup(*[pill(s, C_ITEM) for s in ("cat", "dog", "owl")]).arrange(DOWN, buff=0.4)
            eqs = VGroup(MathTex(r"z_0 \oplus z_1 = \mathtt{010}"), MathTex(r"z_3 \oplus z_6 = \mathtt{001}"),
                         MathTex(r"z_4 \oplus z_6 = \mathtt{100}"))
            for e, p in zip(eqs, items):
                e.move_to(p)
            tbl = VGroup(*[fp_label(bits(v, R), C_FILTER) for v in Z]).arrange(DOWN, buff=0.03)
            VGroup(items, eqs, tbl).arrange(RIGHT, buff=1.7).move_to(UP * 0.4)
            a1 = Arrow(items.get_right(), eqs.get_left(), color=C_DIM)
            a2 = Arrow(eqs.get_right(), tbl.get_left(), color=C_DIM)
            self.play(LaggedStartMap(FadeIn, items, shift=RIGHT * 0.2, lag_ratio=0.2))
            self.play(GrowArrow(a1), LaggedStartMap(FadeIn, eqs, shift=RIGHT * 0.2, lag_ratio=0.2))
            sl = Text("the solution", font_size=26, color=C_FILTER).next_to(tbl, RIGHT, buff=0.3)
            self.play(GrowArrow(a2), FadeIn(tbl), FadeIn(sl))

        with self.say("intro_3"):
            self.clear_all(0.4)
            nm = Text("The Ribbon filter", font_size=60, weight=BOLD, color=C_RIBBON).move_to(UP * 2.0)
            b1 = Rectangle(width=8, height=0.7, stroke_width=0, fill_color=C_BLOOM, fill_opacity=0.8)
            b2 = Rectangle(width=5.6, height=0.7, stroke_width=0, fill_color=C_RIBBON, fill_opacity=0.8)
            VGroup(b1, b2).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(DOWN * 0.3)
            t1 = Text("Bloom", font_size=26).move_to(b1)
            t2 = Text("Ribbon", font_size=26).move_to(b2)
            self.play(Write(nm))
            self.play(GrowFromEdge(b1, LEFT), FadeIn(t1))
            self.play(GrowFromEdge(b2, LEFT), FadeIn(t2))
            sv = Text("−30%", font_size=34, weight=BOLD, color=C_NO).next_to(b2, RIGHT, buff=0.5)
            self.play(FadeIn(sv, scale=1.4))

        with self.say("intro_4"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "How accurate, how small", "Variants",
                      "Pros and cons", "Where to use it, and where not to"]
            rows = VGroup(*[
                VGroup(Text(f"{i + 1}", font_size=28, color=C_RIBBON, weight=BOLD),
                       Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")
        line = Line(LEFT * 6.4, RIGHT * 6.4, color=C_DIM, stroke_width=3).move_to(UP * 2.0)
        years = [("2004", "Bloomier"), ("2009", "matrix solving"), ("2019", "short blocks"),
                 ("2020", "xor filter"), ("2021", "Ribbon")]
        marks = VGroup()
        for k, (y, n) in enumerate(years):
            col = C_RIBBON if n == "Ribbon" else C_DIM
            d = Dot(line.point_from_proportion((k + 0.5) / 5), color=col, radius=0.09)
            marks.add(VGroup(d, Text(y, font_size=24, color=col, weight=BOLD).next_to(d, UP, buff=0.18),
                             Text(n, font_size=20, color=col).next_to(d, DOWN, buff=0.18)))
        stage = DOWN * 0.7

        with self.say("hist_1"):
            self.play(Create(line))
            self.play(FadeIn(marks[0], shift=UP * 0.2))
            body = VGroup(Text("The Bloomier Filter", font_size=36, weight=BOLD),
                          Text("Chazelle, Kilian, Rubinfeld, Tal", font_size=24, color=C_DIM),
                          VGroup(pill("key", C_ITEM), Arrow(LEFT * 0.5, RIGHT * 0.5, color=C_DIM),
                                 pill("value", C_FILTER)).arrange(RIGHT, buff=0.2)).arrange(DOWN, buff=0.3).move_to(stage)
            self.play(FadeIn(body, shift=UP * 0.2))

        with self.say("hist_2"):
            new = VGroup(Text("Ely Porat", font_size=36, weight=BOLD),
                         Text("“An Optimal Bloom Filter Replacement\nBased on Matrix Solving”", font_size=26,
                              color=C_DIM, line_spacing=1.1),
                         MathTex(r"A \cdot Z = b", font_size=56, color=C_FILTER)).arrange(DOWN, buff=0.3).move_to(stage)
            self.play(FadeOut(body), FadeIn(marks[1], shift=UP * 0.2))
            self.play(FadeIn(new, shift=UP * 0.2))
            body = new

        with self.say("hist_3"):
            self.play(FadeOut(body), run_time=0.4)
            rnd = random.Random(1)
            g = VGroup(*[Square(0.17, stroke_width=0, fill_color=C_FP, fill_opacity=0.8 if rnd.random() < 0.5 else 0.08)
                         for _ in range(18 * 18)]).arrange_in_grid(18, 18, buff=0.015)
            lab = Text("a big, messy system:\nslow to solve", font_size=30, color=C_FP, line_spacing=1.1)
            body = VGroup(g, lab).arrange(RIGHT, buff=0.8).move_to(stage)
            self.play(FadeIn(g, lag_ratio=0.002), run_time=1.5)
            self.play(FadeIn(lab))

        with self.say("hist_4"):
            self.play(FadeOut(body), FadeIn(marks[2], shift=UP * 0.2), run_time=0.6)
            who = Text("Martin Dietzfelbinger  &  Stefan Walzer", font_size=32)
            strip = VGroup(*[Square(0.4, stroke_color=C_DIM, stroke_width=1.5) for _ in range(20)]).arrange(RIGHT, buff=0)
            for j in (7, 9, 10, 12):
                strip[j].set_fill(C_RIBBON, 0.8)
            body = VGroup(who, strip).arrange(DOWN, buff=1.0).move_to(stage)
            br = Brace(strip[7:13], DOWN, color=C_RIBBON)
            bl = Text("one short, random block", font_size=24, color=C_RIBBON).next_to(br, DOWN, buff=0.1)
            self.play(FadeIn(body))
            self.play(GrowFromCenter(br), FadeIn(bl))
            body = VGroup(body, br, bl)

        with self.say("hist_5"):
            self.play(FadeOut(body), FadeIn(marks[3], shift=UP * 0.2), run_time=0.6)
            body = VGroup(Text("Thomas Mueller Graf  &  Daniel Lemire", font_size=32),
                          pill("“Xor Filters: Faster and Smaller\nThan Bloom and Cuckoo Filters”", C_XOR, font_size=28))
            body.arrange(DOWN, buff=0.5).move_to(stage)
            self.play(FadeIn(body, shift=UP * 0.2))

        with self.say("hist_6"):
            self.play(FadeOut(body), FadeIn(marks[4], shift=UP * 0.2), run_time=0.6)
            ppl = VGroup(*[VGroup(person_icon(c), Text(n, font_size=26), Text(o, font_size=20, color=C_DIM))
                           .arrange(DOWN, buff=0.14) for n, o, c in
                           (("Peter C. Dillinger", "Facebook", C_RIBBON),
                            ("Stefan Walzer", "University of Cologne", C_DIM))]).arrange(RIGHT, buff=1.8)
            paper = pill("“Ribbon filter: practically smaller than Bloom and Xor”", C_RIBBON, font_size=26)
            body = VGroup(ppl, paper).arrange(DOWN, buff=0.45).move_to(stage)
            self.play(LaggedStartMap(FadeIn, ppl, shift=UP * 0.2, lag_ratio=0.3))
            self.play(FadeIn(paper, shift=UP * 0.2))

        with self.say("hist_7"):
            self.play(FadeOut(body), run_time=0.4)
            parts = [("R", "apid"), ("I", "ncremental"), ("B", "oolean"), ("B", "anding"), ("ON", " the fly")]
            words = VGroup()
            for a, b in parts:
                t = Text(a + b, font_size=34)
                t[:len(a)].set_color(C_RIBBON)
                words.add(t)
            words.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(stage)
            self.play(LaggedStartMap(FadeIn, words, shift=RIGHT * 0.3, lag_ratio=0.3, run_time=2.5))
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The big idea")

        with self.say("id_1"):
            strip = VGroup(*[Rectangle(width=1.1, height=0.6, stroke_color=C_DIM) for _ in range(6)]).arrange(RIGHT, buff=0)
            chip = fp_label("A7", C_CUCKOO).move_to(strip[2])
            lab = Text("cuckoo: the fingerprint sits in a slot", font_size=28, color=C_CUCKOO).next_to(strip, UP, buff=0.6)
            self.play(FadeIn(strip), FadeIn(lab), FadeIn(chip, shift=DOWN * 0.5))
            q = Text("What if we never store it?", font_size=36, color=C_RIBBON).next_to(strip, DOWN, buff=0.8)
            self.play(FadeIn(q), FadeOut(chip, scale=1.5))

        with self.say("id_2"):
            self.clear_all(0.4)
            tb = SolutionTable([5, 3, 6, 1, 4, 7, 2, 0]).move_to(UP * 0.1)
            it = pill("item", C_ITEM, font_size=30).move_to(UP * 2.4)
            use = [1, 4, 6]
            arr = VGroup(*[Arrow(it.get_bottom(), tb.cells[j].get_top(), buff=0.08, color=C_ITEM, stroke_width=3) for j in use])
            self.play(FadeIn(tb), FadeIn(it))
            self.play(*[GrowArrow(a) for a in arr], *[tb.cells[j].animate.set_fill(C_ITEM, 0.5) for j in use])
            # 011 ^ 100 ^ 010 = 101
            assert 3 ^ 4 ^ 2 == 5
            res = MathTex(r"\mathtt{011} \oplus \mathtt{100} \oplus \mathtt{010} =", font_size=44)
            fp = fp_label("101", C_MAYBE, 30, 1.1, 0.5)
            fl = Text("fingerprint!", font_size=26, color=C_MAYBE)
            VGroup(res, fp, fl).arrange(RIGHT, buff=0.25).move_to(DOWN * 1.6)
            self.play(Write(res))
            self.play(FadeIn(fp, scale=1.4), FadeIn(fl))

        with self.say("id_3"):
            self.clear_all(0.4)
            tt = VGroup(*[MathTex(s, font_size=46) for s in
                          (r"0 \oplus 0 = 0", r"1 \oplus 1 = 0", r"0 \oplus 1 = 1", r"1 \oplus 0 = 1")])
            tt.arrange_in_grid(2, 2, buff=(1.6, 0.5)).move_to(UP * 1.1)
            for k in (0, 1):
                tt[k][0][-1].set_color(C_DIM)
            for k in (2, 3):
                tt[k][0][-1].set_color(C_MAYBE)
            can = MathTex(r"x \oplus a \oplus a = x", font_size=54, color=C_RIBBON).move_to(DOWN * 1.2)
            self.play(LaggedStartMap(FadeIn, tt, lag_ratio=0.2))
            self.play(Write(can))

        with self.say("id_4"):
            self.clear_all(0.4)
            e = MathTex(r"z_1 \oplus z_4 \oplus z_6", "=", r"\mathtt{101}", font_size=64).move_to(UP * 0.6)
            e[0].set_color(C_FILTER)
            e[2].set_color(C_MAYBE)
            l1 = Text("slots of the table", font_size=26, color=C_FILTER).next_to(e[0], DOWN, buff=0.5)
            l2 = Text("fingerprint", font_size=26, color=C_MAYBE).next_to(e[2], DOWN, buff=0.5).shift(RIGHT * 0.4)
            self.play(Write(e))
            self.play(FadeIn(l1), FadeIn(l2))

        with self.say("id_5"):
            sysm = VGroup(MathTex(r"z_1 \oplus z_4 \oplus z_6 = \mathtt{101}"), MathTex(r"z_0 \oplus z_2 \oplus z_5 = \mathtt{011}"),
                          MathTex(r"z_2 \oplus z_3 \oplus z_7 = \mathtt{110}"), MathTex(r"\vdots")).arrange(DOWN, buff=0.3)
            sysm.move_to(UP * 0.6 + LEFT * 2.6)
            find = VGroup(Text("find", font_size=30, color=C_DIM), MathTex(r"z_0, z_1, \dots, z_7", font_size=48, color=C_FILTER))
            find.arrange(DOWN, buff=0.3).move_to(RIGHT * 3.4 + UP * 0.6)
            br = Brace(sysm, RIGHT, color=C_DIM)
            self.play(FadeOut(l1), FadeOut(l2), ReplacementTransform(e, sysm[0]))
            self.play(LaggedStartMap(FadeIn, sysm[1:], shift=UP * 0.2, lag_ratio=0.3))
            self.play(GrowFromCenter(br), FadeIn(find))

        n = 24

        def strip_with(js, color):
            s = VGroup(*[Square(0.42, stroke_color=C_DIM, stroke_width=1.5) for _ in range(n)]).arrange(RIGHT, buff=0)
            for j in js:
                s[j].set_fill(color, 0.85)
            return s

        with self.say("id_6"):
            self.clear_all(0.4)
            s1 = strip_with([3, 11, 20], C_XOR).move_to(UP * 1.3)
            t1 = Text("xor filter: 3 scattered slots", font_size=28, color=C_XOR).next_to(s1, UP, buff=0.3)
            x1 = Text("~23% extra space", font_size=24, color=C_DIM).next_to(s1, DOWN, buff=0.2)
            self.play(FadeIn(s1), FadeIn(t1))
            self.play(FadeIn(x1))

        with self.say("id_7"):
            s2 = strip_with([8, 10, 11, 14], C_RIBBON).move_to(DOWN * 1.1)
            t2 = Text("Ribbon: random slots in one window", font_size=28, color=C_RIBBON).next_to(s2, UP, buff=0.3)
            win = SurroundingRectangle(s2[8:16], color=WHITE, buff=0.05, stroke_width=4)
            st = Text("start", font_size=22).next_to(s2[8], DOWN, buff=0.2)
            wl = Text("window", font_size=22, color=C_DIM).next_to(s2[12:16], DOWN, buff=0.2)
            self.play(FadeIn(s2), FadeIn(t2))
            self.play(Create(win), FadeIn(st), FadeIn(wl))

        rnd = random.Random(7)
        cols, rows, ww, c = 40, 32, 8, 0.135
        starts = [round(k * (cols - ww) / (rows - 1)) for k in range(rows)]
        order = list(range(rows))
        rnd.shuffle(order)
        pats = [[True] + [rnd.random() < 0.5 for _ in range(ww - 1)] for _ in range(rows)]
        top = UP * 2.3 + LEFT * (cols * c / 2 + 2.2)
        rowm = VGroup(*[VGroup(*[Square(c * 0.92, stroke_width=0, fill_color=C_RIBBON, fill_opacity=0.9)
                                 .move_to(top + RIGHT * (starts[k] + d) * c + DOWN * order[k] * c)
                                 for d in range(ww) if pats[k][d]]) for k in range(rows)])
        frame = Rectangle(width=cols * c, height=rows * c, stroke_color=C_DIM, stroke_width=2)
        frame.move_to(top + RIGHT * (cols - 1) * c / 2 + DOWN * (rows - 1) * c / 2)
        with self.say("id_8"):
            self.clear_all(0.4)
            la = Text("one row per item", font_size=26, color=C_DIM).next_to(frame, RIGHT, buff=0.6).shift(UP * 0.8)
            lb = Text("one column per slot", font_size=26, color=C_DIM).next_to(la, DOWN, buff=0.25, aligned_edge=LEFT)
            self.play(Create(frame), FadeIn(la), FadeIn(lb))
            self.play(LaggedStart(*[FadeIn(rowm[k]) for k in sorted(range(rows), key=order.__getitem__)],
                                  lag_ratio=0.08), run_time=2)

        with self.say("id_9"):
            self.play(*[rowm[k].animate.shift(UP * (order[k] - k) * c) for k in range(rows)], run_time=2.5)
            rl = Text("a ribbon!", font_size=40, weight=BOLD, color=C_RIBBON).next_to(lb, DOWN, buff=0.5, aligned_edge=LEFT)
            self.play(FadeIn(rl, scale=1.3))

        with self.say("id_10"):
            sw = SurroundingRectangle(rowm[0], color=WHITE, buff=0.05, stroke_width=3)
            self.play(Create(sw))
            for k in (8, 16, 24, 31):
                self.play(Transform(sw, SurroundingRectangle(rowm[k], color=WHITE, buff=0.05, stroke_width=3)), run_time=0.7)
        self.clear_all()


# ======================================================================
def item_card(name, pos=UP * 2.9, verb="insert", color=None):
    s, c, b = ITEM[name]
    g = VGroup(pill(f"{verb} “{name}”", color or COLOR[name], font_size=26),
               Text(f"start {s}", font_size=26), Text(f"pattern {bits(c, W)}", font_size=26),
               Text(f"fingerprint {bits(b, R)}", font_size=26)).arrange(RIGHT, buff=0.55)
    return g.move_to(pos)


class S04Building(NarratedScene):
    def note(self, *lines, color=WHITE, font_size=28):
        g = VGroup(*[t if isinstance(t, Mobject) else Text(t, font_size=font_size, color=color) for t in lines])
        g.arrange(DOWN, buff=0.28)
        return g.move_to(RIGHT * 3.7 + DOWN * 0.4)

    def swap(self, old, new, **kw):
        self.play(FadeOut(old), FadeIn(new), run_time=0.5, **kw)
        return new

    def xor_step(self, eq, row, v, b, color):
        """Combine the incoming equation with stored row `row`; returns the result (v, b)."""
        ghost = self.stored[row].copy()
        self.play(ghost.animate.shift(UP * self.mx.cell * (row + 1.75)).set_opacity(0.5), run_time=0.7)
        nv, nb = v ^ ROWS[row][0], b ^ ROWS[row][1]
        new = self.mx.equation(nv, nb, color)
        self.play(FadeOut(ghost, scale=0.8), FadeOut(eq, scale=0.8), FadeIn(new), run_time=0.7)
        return new, nv, nb

    def construct(self):
        self.section_title(3, "Building the filter")
        mx = self.mx = EquationMatrix(M, W, R)
        mx.move_to(LEFT * 3.0 + DOWN * 0.55)
        self.stored = {}

        with self.say("bd_1"):
            self.play(FadeIn(mx))
            nt = self.note("8 slots", "window: 4 slots", "fingerprint: 3 bits")
            self.play(LaggedStartMap(FadeIn, nt, shift=RIGHT * 0.2, lag_ratio=0.4))

        with self.say("bd_2"):
            card = item_card("cat")
            self.play(FadeOut(nt), FadeIn(card[0]), run_time=0.5)
            self.play(LaggedStartMap(FadeIn, card[1:], shift=RIGHT * 0.2, lag_ratio=0.4))
            v, b = row_of("cat"), ITEM["cat"][2]
            eq = mx.equation(v, b, COLOR["cat"])
            self.play(FadeIn(eq, shift=DOWN * 0.3))

        with self.say("bd_3"):
            nt = self.note(MathTex(r"z_0 \oplus z_1 = \mathtt{010}", font_size=48, color=COLOR["cat"]))
            self.play(Indicate(eq[0][0], color=C_MAYBE, scale_factor=1.3))
            self.play(Write(nt))

        def put(name, eq, row):
            self.play(mx.drop(eq, row), run_time=0.7)
            tag = Text(name, font_size=20, color=COLOR[name]).next_to(mx.rhs[row], RIGHT, buff=0.15)
            self.play(FadeIn(tag), run_time=0.3)
            self.stored[row] = eq
            self.tags[row] = tag

        self.tags = {}
        with self.say("bd_4"):
            nt = self.swap(nt, self.note("first 1 at slot 0", "→ store in row 0", font_size=30))
            put("cat", eq, 0)

        with self.say("bd_5"):
            self.play(FadeOut(nt), run_time=0.3)
            for nm, r in (("dog", 3), ("owl", 4)):
                card = self.swap(card, item_card(nm))
                eq = mx.equation(row_of(nm), ITEM[nm][2], COLOR[nm])
                self.play(FadeIn(eq, shift=DOWN * 0.3), run_time=0.5)
                put(nm, eq, r)

        with self.say("bd_6"):
            card = self.swap(card, item_card("fox"))
            v, b = row_of("fox"), ITEM["fox"][2]
            eq = mx.equation(v, b, COLOR["fox"])
            self.play(FadeIn(eq, shift=DOWN * 0.3))
            box = mx.row_box(4)
            nt = self.note("row 4 is taken!", color=C_FP, font_size=34)
            self.play(Create(box), FadeIn(nt))

        with self.say("bd_7"):
            calc = Text("fox   1101   111\nowl   1010   100\nXOR   0111   011", font=MONO, font_size=26, line_spacing=1.2)
            assert 0b1101 ^ 0b1010 == 0b0111 and 0b111 ^ 0b100 == 0b011
            nt = self.swap(nt, self.note(calc))
            eq, v, b = self.xor_step(eq, 4, v, b, COLOR["fox"])

        with self.say("bd_8"):
            self.play(FadeOut(box), run_time=0.3)
            nt = self.swap(nt, self.note("still true,", "but now starts at 5", font_size=30))
            put("fox", eq, 5)
            tick = check_mark().next_to(nt, DOWN, buff=0.4)
            self.play(FadeIn(tick))

        with self.say("bd_9"):
            self.play(FadeOut(nt), FadeOut(tick), run_time=0.3)
            card = self.swap(card, item_card("bat"))
            eq = mx.equation(row_of("bat"), ITEM["bat"][2], COLOR["bat"])
            self.play(FadeIn(eq, shift=DOWN * 0.3), run_time=0.5)
            put("bat", eq, 1)
            card = self.swap(card, item_card("hen"))
            v, b = row_of("hen"), ITEM["hen"][2]
            eq = mx.equation(v, b, COLOR["hen"])
            box = mx.row_box(0)
            self.play(FadeIn(eq, shift=DOWN * 0.3), run_time=0.5)
            self.play(Create(box))

        with self.say("bd_10"):
            nt = self.note("XOR with row 0", font_size=30)
            self.play(FadeIn(nt), run_time=0.4)
            eq, v, b = self.xor_step(eq, 0, v, b, COLOR["hen"])
            self.play(Transform(box, mx.row_box(1)))
            nt2 = Text("XOR with row 1", font_size=30).next_to(nt, DOWN, buff=0.3)
            self.play(FadeIn(nt2), run_time=0.4)
            eq, v, b = self.xor_step(eq, 1, v, b, COLOR["hen"])
            assert (v, b) == ROWS[2]
            nt3 = Text("→ row 2", font_size=30, color=C_NO).next_to(nt2, DOWN, buff=0.3)
            self.play(FadeOut(box), FadeIn(nt3), run_time=0.4)
            put("hen", eq, 2)

        with self.say("bd_11"):
            self.play(FadeOut(VGroup(nt, nt2, nt3, card)), run_time=0.4)
            nt = self.note(Text("Gaussian elimination", font_size=34, weight=BOLD, color=C_RIBBON),
                           Text("one item at a time:", font_size=28, color=C_DIM), Text("“on the fly”", font_size=32, color=C_RIBBON))
            self.play(FadeIn(nt))
            self.play(LaggedStart(*[Indicate(self.stored[r], scale_factor=1.04) for r in sorted(self.stored)], lag_ratio=0.25))

        with self.say("bd_12"):
            self.play(FadeOut(nt), run_time=0.3)
            card = item_card("emu")
            v, b = row_of("emu"), ITEM["emu"][2]
            eq = mx.equation(v, b, COLOR["emu"])
            self.play(FadeIn(card), FadeIn(eq, shift=DOWN * 0.3))
            for r in (3, 4):
                box = mx.row_box(r)
                self.play(Create(box), run_time=0.4)
                eq, v, b = self.xor_step(eq, r, v, b, COLOR["emu"])
                self.play(FadeOut(box), run_time=0.2)
            assert v == 0 and b == 0b010
            self.play(Indicate(eq[1], color=C_FP))

        with self.say("bd_13"):
            nt = self.note(MathTex(r"0 = \mathtt{010}\ ?", font_size=60, color=C_FP),
                           Text("contradiction", font_size=30, color=C_FP),
                           Text("→ retry with a new hash seed", font_size=26, color=C_DIM))
            self.play(FadeIn(nt[0], scale=1.3), FadeIn(nt[1]))
            self.play(FadeIn(nt[2], shift=UP * 0.2))

        with self.say("bd_14"):
            self.play(FadeOut(VGroup(card, eq, nt)), run_time=0.4)
            spare = VGroup(*[mx.row_box(r, C_NO) for r in (6, 7)])
            nt = self.note("6 items, 8 slots", Text("spare slots = fewer failures", font_size=28, color=C_NO))
            self.play(Create(spare), FadeIn(nt))
        self.clear_all()


# ======================================================================
class S05Queries(NarratedScene):
    def construct(self):
        self.section_title(4, "Solving it, and asking questions")
        mx = EquationMatrix(M, W, R).move_to(LEFT * 3.0 + DOWN * 0.1)
        owner = {0: "cat", 1: "bat", 2: "hen", 3: "dog", 4: "owl", 5: "fox"}
        eqs = {r: mx.equation(*ROWS[r], COLOR[owner[r]], row=r) for r in owner}
        zx = RIGHT * 2.6
        zcells = VGroup(*[Rectangle(width=1.1, height=mx.cell, stroke_color=C_FILTER, stroke_width=2)
                          .move_to([zx[0], mx.rhs[i].get_y(), 0]) for i in range(M)])
        zidx = VGroup(*[Text(str(i), font_size=18, color=C_DIM).next_to(zcells[i], LEFT, buff=0.15) for i in range(M)])
        ztt = Text("table", font_size=26, color=C_FILTER).next_to(zcells, UP, buff=0.25)

        with self.say("sq_1"):
            self.play(FadeIn(mx), FadeIn(VGroup(*eqs.values())))
            self.play(Create(zcells), FadeIn(zidx), FadeIn(ztt))
            up = Arrow(zcells.get_corner(DR) + RIGHT * 0.5, zcells.get_corner(UR) + RIGHT * 0.5, color=C_RIBBON, buff=0)
            ul = Text("bottom up", font_size=26, color=C_RIBBON).next_to(up, RIGHT, buff=0.2)
            self.play(GrowArrow(up), FadeIn(ul))

        zv = {}

        def val(i, color=C_FILTER):
            zv[i] = fp_label(bits(Z[i], R), color).move_to(zcells[i])
            return zv[i]

        with self.say("sq_2"):
            bx = VGroup(*[mx.row_box(r, C_DIM) for r in (6, 7)])
            self.play(Create(bx))
            fr = Text("free: pick 000", font_size=24, color=C_DIM).next_to(zcells[6:], RIGHT, buff=1.0)
            self.play(FadeIn(val(7, GREY_B)), FadeIn(val(6, GREY_B)), FadeIn(fr))
            self.play(FadeOut(bx), FadeOut(fr))

        with self.say("sq_3"):
            pos = DOWN * 2.35 + RIGHT * 0.2
            calc = None
            for r in (5, 4, 3, 2, 1, 0):
                deps = [j for j in range(r + 1, M) if ROWS[r][0] >> (M - 1 - j) & 1]
                tex = rf"z_{r} = " + r" \oplus ".join([rf"\mathtt{{{bits(ROWS[r][1], R)}}}"] +
                                                      [rf"\mathtt{{{bits(Z[j], R)}}}" for j in deps]) + rf" = \mathtt{{{bits(Z[r], R)}}}"
                new = MathTex(tex, font_size=36).move_to(pos)
                box = mx.row_box(r, C_MAYBE)
                dep = VGroup(*[SurroundingRectangle(zcells[j], color=C_MAYBE, buff=0.02) for j in deps])
                anims = [FadeIn(new), Create(box), Create(dep)] + ([FadeOut(calc)] if calc else [])
                self.play(*anims, run_time=0.5)
                self.wait(0.35)
                self.play(FadeIn(val(r), shift=RIGHT * 0.4), FadeOut(box), FadeOut(dep), run_time=0.45)
                calc = new
            self.play(FadeOut(calc), run_time=0.2)

        tb = SolutionTable(Z).move_to(UP * 0.2)
        with self.say("sq_4"):
            self.play(FadeOut(mx), FadeOut(VGroup(*eqs.values())), FadeOut(VGroup(up, ul, ztt, zidx)), run_time=0.7)
            self.play(*[ReplacementTransform(VGroup(zcells[i], zv[i]), VGroup(tb.cells[i], tb.vals[i])) for i in range(M)],
                      FadeIn(tb.idx), run_time=1.3)
            lab = Text("the whole filter: 8 × 3 = 24 bits", font_size=30, color=C_FILTER).next_to(tb, UP, buff=0.7)
            self.play(FadeIn(lab))

        shown = [lab]

        def ask(name, result_cue=None):
            """Show the hash, the window, the pattern and the XOR for one lookup."""
            s, c, b = ITEM[name]
            card = item_card(name, UP * 2.9, "lookup", C_MAYBE)
            win = SurroundingRectangle(tb.cells[s:s + W], color=C_RIBBON, buff=0.04, stroke_width=5)
            pat = VGroup(*[Text(bits(c, W)[k], font=MONO, font_size=28, weight=BOLD,
                                color=C_RIBBON if bits(c, W)[k] == "1" else GREY_D)
                           .next_to(tb.cells[s + k], UP, buff=0.2) for k in range(W)])
            sel = [tb.cells[j] for j in slots_of(name)]
            self.play(*[FadeOut(m) for m in shown], FadeIn(card), run_time=0.5)
            self.play(Create(win), FadeIn(pat))
            self.play(*[m.animate.set_fill(C_RIBBON, 0.5) for m in sel], run_time=0.5)
            x = MathTex(r" \oplus ".join(rf"\mathtt{{{bits(Z[j], R)}}}" for j in slots_of(name)) + "=", font_size=42)
            res = fp_label(bits(query(Z, name), R), C_MAYBE, 28, 1.1, 0.48)
            VGroup(x, res).arrange(RIGHT, buff=0.2).move_to(DOWN * 1.2)
            self.play(Write(x), FadeIn(res), run_time=0.8)
            shown[:] = [card, win, pat, x, res]
            return card, res, sel

        def verdict(res, name, text, color, good):
            cmp_ = VGroup(Text("fingerprint", font_size=26, color=C_DIM), fp_label(bits(ITEM[name][2], R), C_ITEM, 28, 1.1, 0.48),
                          (check_mark if good else cross_mark)(color, 0.8)).arrange(RIGHT, buff=0.25)
            p = pill(text, color, font_size=28)
            VGroup(cmp_, p).arrange(RIGHT, buff=0.7).move_to(DOWN * 2.05)
            self.play(FadeIn(cmp_))
            self.play(FadeIn(p, scale=1.2))
            shown.extend([cmp_, p])

        def reset(sel):
            self.play(*[m.animate.set_fill(C_FILTER, 0.12) for m in sel], run_time=0.3)

        with self.say("sq_5"):
            card, res, sel = ask("cat")
        with self.say("sq_6"):
            verdict(res, "cat", "probably yes", C_MAYBE, True)
        with self.say("sq_7"):
            reset(sel)
            card, res, sel = ask("rat")
            verdict(res, "rat", "definitely not", C_NO, False)
        with self.say("sq_8"):
            reset(sel)
            card, res, sel = ask("gnu")
            verdict(res, "gnu", "probably yes  (false positive)", C_FP, True)

        with self.say("sq_9"):
            reset(sel)
            self.play(*[FadeOut(m) for m in shown], run_time=0.4)
            ms = VGroup(*[VGroup(pill(m, COLOR[m], font_size=26), check_mark(scale=0.7)).arrange(DOWN, buff=0.2)
                          for m in MEMBERS]).arrange(RIGHT, buff=0.6).move_to(DOWN * 1.5)
            nf = Text("no false negatives", font_size=34, color=C_NO).move_to(UP * 1.8)
            self.play(LaggedStartMap(FadeIn, ms, shift=UP * 0.2, lag_ratio=0.2))
            self.play(FadeIn(nf))

        with self.say("sq_10"):
            self.clear_all(0.4)
            big = VGroup(*[Rectangle(width=0.075, height=0.5, stroke_width=0, fill_color=C_FILTER, fill_opacity=0.35)
                           for _ in range(150)]).arrange(RIGHT, buff=0.01).move_to(UP * 0.6)
            rnd = random.Random(5)
            for j in range(40, 104):
                if j == 40 or rnd.random() < 0.5:
                    big[j].set_fill(C_RIBBON, 1)
            br = Brace(big[40:104], DOWN, color=C_RIBBON)
            bl = Text("64 (or 128) slots", font_size=28, color=C_RIBBON).next_to(br, DOWN, buff=0.15)
            ml = Text("a long table in memory", font_size=26, color=C_DIM).next_to(big, UP, buff=0.4)
            self.play(FadeIn(big), FadeIn(ml))
            self.play(GrowFromCenter(br), FadeIn(bl))
            nb = Text("one small area → few memory reads", font_size=28).next_to(bl, DOWN, buff=0.5)
            self.play(FadeIn(nb))
        self.clear_all()


# ======================================================================
class S06Math(NarratedScene):
    def construct(self):
        self.section_title(5, "How accurate? How small?")

        with self.say("m_1"):
            eps = MathTex(r"\varepsilon = \frac{1}{2^{r}}", font_size=72, color=C_MAYBE).move_to(UP * 1.2)
            rn = Text("r = fingerprint bits", font_size=26, color=C_DIM).next_to(eps, DOWN, buff=0.35)
            self.play(Write(eps), FadeIn(rn))

        with self.say("m_2"):
            rows = VGroup(MathTex(r"r = 3:\quad", r"\tfrac{1}{8}", r"= 12.5\%", font_size=46),
                          MathTex(r"r = 7:\quad", r"\tfrac{1}{128}", r"\approx 0.8\%", font_size=46))
            rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(DOWN * 1.4)
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(FadeIn(rows[1], shift=UP * 0.2))

        with self.say("m_3"):
            self.clear_all(0.4)
            lim = MathTex(r"\text{bits per item} \;\ge\; \log_2 \frac{1}{\varepsilon}", font_size=60).move_to(UP * 0.5)
            ll = Text("the theoretical limit", font_size=28, color=C_NO).next_to(lim, DOWN, buff=0.5)
            self.play(Write(lim))
            self.play(FadeIn(ll), Circumscribe(lim, color=C_NO))

        data = [("Bloom", 44, C_BLOOM, "44%"), ("xor", 23, C_XOR, "23%"), ("Ribbon, width 64", 10, C_RIBBON, "~10%"),
                ("Ribbon, width 128", 5, C_RIBBON, "~5%"), ("best variants", 0.8, C_NO, "<1%")]
        ttl = Text("Extra space above the limit", font_size=34).to_edge(UP, buff=0.5)
        x0, sc = -2.6, 7.2 / 44
        bars = VGroup()
        for k, (n, v, col, s) in enumerate(data):
            y = 1.9 - k * 0.92
            b = Rectangle(width=v * sc, height=0.55, stroke_width=0, fill_color=col, fill_opacity=0.85)
            b.move_to([x0, y, 0], aligned_edge=LEFT)
            bars.add(VGroup(b, Text(n, font_size=26).next_to([x0, y, 0], LEFT, buff=0.25),
                            Text(s, font_size=26, weight=BOLD, color=col).next_to(b, RIGHT, buff=0.2)))
        axis = Line([x0, 2.35, 0], [x0, -2.2, 0], color=C_DIM, stroke_width=2)

        def grow(k):
            self.play(GrowFromEdge(bars[k][0], LEFT), FadeIn(bars[k][1:]), run_time=0.9)

        with self.say("m_4"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl), Create(axis))
            grow(0)
            grow(1)
        with self.say("m_5"):
            grow(2)
            grow(3)
        with self.say("m_6"):
            grow(4)
            self.play(Indicate(bars[4][2], color=C_NO, scale_factor=1.4))

        with self.say("m_7"):
            self.clear_all(0.4)
            h = Text("At a 1% error rate, bits per item", font_size=34).to_edge(UP, buff=0.6)

            def boxes(n, col, name):
                sq = VGroup(*[Square(0.6, stroke_color=col, fill_color=col, fill_opacity=0.5) for _ in range(n)]).arrange(RIGHT, buff=0.08)
                return VGroup(Text(name, font_size=30, color=col), sq, Text(str(n), font_size=36, weight=BOLD, color=col))

            r1, r2 = boxes(10, C_BLOOM, "Bloom"), boxes(7, C_RIBBON, "Ribbon")
            for rr, y in ((r1, 1.3), (r2, 0.1)):
                rr[0].move_to([-5.0, y, 0])
                rr[1].move_to([-3.8, y, 0], aligned_edge=LEFT)
                rr[2].next_to(rr[1], RIGHT, buff=0.35)
            self.play(FadeIn(h))
            for rr in (r1, r2):
                self.play(FadeIn(rr[0]), LaggedStartMap(FadeIn, rr[1], lag_ratio=0.1), FadeIn(rr[2]), run_time=1.1)

        with self.say("m_8"):
            gb = VGroup(Text("1 billion items:", font_size=30, color=C_DIM), Text("1.25 GB", font_size=36, color=C_BLOOM, weight=BOLD),
                        Text("vs", font_size=28, color=C_DIM), Text("0.9 GB", font_size=36, color=C_RIBBON, weight=BOLD))
            gb.arrange(RIGHT, buff=0.4).move_to(DOWN * 1.5)
            self.play(FadeIn(gb, shift=UP * 0.2))

        with self.say("m_9"):
            self.clear_all(0.4)
            h = Text("Lookup time per item (authors' benchmark)", font_size=32).to_edge(UP, buff=0.6)
            sc = 6.0 / 42
            g = VGroup()
            for k, (n, v, col) in enumerate((("blocked Bloom", 14, C_BLOOM), ("Ribbon", 42, C_RIBBON))):
                y = 1.2 - k * 1.2
                b = Rectangle(width=v * sc, height=0.7, stroke_width=0, fill_color=col, fill_opacity=0.85)
                b.move_to([-2.6, y, 0], aligned_edge=LEFT)
                g.add(VGroup(b, Text(n, font_size=28).next_to([-2.6, y, 0], LEFT, buff=0.3)))
            self.play(FadeIn(h))
            for row in g:
                self.play(GrowFromEdge(row[0], LEFT), FadeIn(row[1]))

        with self.say("m_10"):
            ns = VGroup(Text("14 ns", font_size=28).next_to(g[0][0], RIGHT, buff=0.2),
                        Text("42 ns", font_size=28).next_to(g[1][0], RIGHT, buff=0.2))
            disk = Text("a disk read: thousands of times longer", font_size=28, color=C_DIM).move_to(DOWN * 1.6)
            self.play(FadeIn(ns))
            self.play(FadeIn(disk, shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S07Variants(NarratedScene):
    def variant_title(self, n, name):
        return VGroup(Text(f"Variant {n}", font_size=24, color=C_DIM),
                      Text(name, font_size=38, weight=BOLD, color=C_RIBBON)).arrange(RIGHT, buff=0.4).to_edge(UP, buff=0.4)

    def construct(self):
        self.section_title(6, "Variants")

        with self.say("v_1"):
            t = Text("Standard Ribbon", font_size=44, weight=BOLD, color=C_RIBBON).move_to(UP * 1.6)
            c = VGroup(bullet_row("building can fail", False, 32), bullet_row("bigger sets need more spare slots", False, 32))
            c.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(DOWN * 0.3)
            self.play(Write(t))
            self.play(FadeIn(c[0], shift=RIGHT * 0.3))
            self.play(FadeIn(c[1], shift=RIGHT * 0.3))

        # ---- homogeneous
        mx = EquationMatrix(M, W, R).move_to(LEFT * 3.0 + DOWN * 0.55)
        owner = {0: "cat", 1: "bat", 2: "hen", 3: "dog", 4: "owl", 5: "fox"}
        old = {r: mx.equation(*ROWS[r], COLOR[owner[r]], row=r) for r in owner}
        zero = {r: mx.equation(ROWS[r][0], 0, COLOR[owner[r]], row=r) for r in owner}
        with self.say("v_2"):
            self.clear_all(0.4)
            t = self.variant_title(1, "Homogeneous Ribbon")
            self.play(FadeIn(t), FadeIn(mx), FadeIn(VGroup(*old.values())))
            self.play(LaggedStart(*[Transform(old[r][1], zero[r][1]) for r in owner], lag_ratio=0.15))
            n1 = Text("every fingerprint = 000", font_size=30, color=C_RIBBON).move_to(RIGHT * 3.7 + UP * 1.0)
            self.play(FadeIn(n1))

        with self.say("v_3"):
            z0 = MathTex(r"\text{emu: } 0 = \mathtt{000}", font_size=46, color=C_NO).move_to(RIGHT * 3.4 + DOWN * 0.2)
            ck = check_mark().next_to(z0, RIGHT, buff=0.3)
            nf = Text("never fails to build", font_size=30, color=C_NO).next_to(z0, DOWN, buff=0.4)
            self.play(Write(z0), FadeIn(ck))
            self.play(FadeIn(nf))

        with self.say("v_4"):
            self.play(*[FadeOut(m) for m in self.mobjects if m is not t], run_time=0.5)
            tb0 = SolutionTable([0] * M, color=C_FP).move_to(UP * 1.2)
            bad = Text("all zeros: says yes to everything", font_size=26, color=C_FP).next_to(tb0, UP, buff=0.25)
            self.play(FadeIn(tb0), FadeIn(bad))
            tb = SolutionTable(HZ).move_to(DOWN * 1.3)
            fl = Text("random bits here", font_size=26, color=C_MAYBE).next_to(tb.cells[6:], UP, buff=0.25)
            self.play(FadeIn(tb.cells), FadeIn(tb.idx))
            self.play(FadeIn(VGroup(tb.vals[6], tb.vals[7])), tb.cells[6].animate.set_fill(C_MAYBE, 0.4),
                      tb.cells[7].animate.set_fill(C_MAYBE, 0.4), FadeIn(fl))
            self.play(LaggedStart(*[FadeIn(tb.vals[i], shift=LEFT * 0.3) for i in reversed(range(6))], lag_ratio=0.25))

        with self.say("v_5"):
            self.play(FadeOut(VGroup(tb0, bad, fl)), tb.animate.move_to(UP * 0.9),
                      run_time=0.6)
            q1 = VGroup(pill("dog ?", COLOR["dog"]), MathTex(rf"\mathtt{{{bits(HZ[3], R)}}} \oplus \mathtt{{{bits(HZ[6], R)}}} = \mathtt{{000}}",
                                                            font_size=40), Text("probably yes", font_size=26, color=C_MAYBE))
            nz = query(HZ, "rat")
            assert nz != 0 and slots_of("dog") == [3, 6]
            q2 = VGroup(pill("rat ?", C_ITEM), MathTex(" \\oplus ".join(rf"\mathtt{{{bits(HZ[j], R)}}}" for j in slots_of("rat"))
                                                      + rf" = \mathtt{{{bits(nz, R)}}}", font_size=40),
                        Text("definitely not", font_size=26, color=C_NO))
            for q in (q1, q2):
                q.arrange(RIGHT, buff=0.5)
            VGroup(q1, q2).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(DOWN * 1.0)
            self.play(FadeIn(q1, shift=UP * 0.2))
            self.play(FadeIn(q2, shift=UP * 0.2))
            e = MathTex(r"\varepsilon \gtrsim 2^{-r}", font_size=40, color=C_MAYBE).move_to(DOWN * 2.3)
            self.play(FadeIn(e))

        # ---- balanced
        fills = [0.55, 1.3, 0.8, 0.95, 0.7, 1.25, 0.6, 0.85]
        with self.say("v_6"):
            self.clear_all(0.4)
            t = self.variant_title(2, "Balanced Ribbon")
            shard = VGroup(*[Rectangle(width=1.1, height=2.4, stroke_color=C_DIM) for _ in fills]).arrange(RIGHT, buff=0.25).move_to(DOWN * 0.4)

            def level(k, f, col=C_RIBBON):
                r = Rectangle(width=1.0, height=2.4 * f, stroke_width=0, fill_color=col, fill_opacity=0.75)
                return r.move_to(shard[k].get_bottom(), aligned_edge=DOWN)

            lv = [level(k, min(f, 1)) for k, f in enumerate(fills)]
            over = {k: Rectangle(width=1.0, height=2.4 * (f - 1), stroke_width=0, fill_color=C_FP, fill_opacity=0.85)
                    .move_to(shard[k].get_top(), aligned_edge=DOWN) for k, f in enumerate(fills) if f > 1}
            sl = Text("shards", font_size=24, color=C_DIM).next_to(shard, DOWN, buff=0.2)
            self.play(FadeIn(t), Create(shard), FadeIn(sl))
            self.play(*[GrowFromEdge(m, DOWN) for m in lv])
            self.play(*[GrowFromEdge(m, DOWN) for m in over.values()], run_time=0.6)
            self.play(over[1].animate.move_to(lv[0].get_top(), aligned_edge=DOWN).set_fill(C_MAYBE),
                      over[5].animate(path_arc=0).move_to(lv[6].get_top(), aligned_edge=DOWN).set_fill(C_MAYBE), run_time=1.2)

        with self.say("v_7"):
            self.play(*[Transform(lv[k], level(k, 0.98)) for k in range(8)], *[FadeOut(o) for o in over.values()], run_time=1.5)
            ov = Text("< 1% overhead  (experimental)", font_size=30, color=C_NO).next_to(shard, UP, buff=0.35)
            self.play(FadeIn(ov))

        # ---- BuRR
        with self.say("v_8"):
            self.clear_all(0.4)
            t = self.variant_title(3, "BuRR: Bumped Ribbon Retrieval")
            n1 = 24
            items = VGroup(*[Dot(radius=0.11, color=C_ITEM) for _ in range(n1 + 3)]).arrange(RIGHT, buff=0.17).move_to(UP * 1.9)
            l1 = VGroup(*[Square(0.36, stroke_color=C_RIBBON, stroke_width=2) for _ in range(n1)]).arrange(RIGHT, buff=0).move_to(UP * 0.6)
            t1 = Text("layer 1", font_size=22, color=C_RIBBON).next_to(l1, LEFT, buff=0.25)
            ct = Text("more items than slots", font_size=24, color=C_DIM).next_to(items, UP, buff=0.18)
            self.play(FadeIn(t), FadeIn(l1), FadeIn(t1))
            self.play(LaggedStartMap(FadeIn, items, lag_ratio=0.05), FadeIn(ct))

        with self.say("v_9"):
            bumped = [4, 5, 11, 12, 21, 22]
            keep = [i for i in range(n1 + 3) if i not in bumped]
            holes = {8, 15, 19}
            cells = [j for j in range(n1) if j not in holes]
            assert len(keep) == len(cells)
            l2 = VGroup(*[Square(0.36, stroke_color=C_MAYBE, stroke_width=2) for _ in range(5)]).arrange(RIGHT, buff=0).move_to(DOWN * 0.7)
            l3 = VGroup(*[Square(0.36, stroke_color=C_NO, stroke_width=2) for _ in range(2)]).arrange(RIGHT, buff=0).move_to(DOWN * 1.8)
            t2 = Text("layer 2", font_size=22, color=C_MAYBE).next_to(l2, LEFT, buff=0.25)
            t3 = Text("layer 3", font_size=22, color=C_NO).next_to(l3, LEFT, buff=0.25)
            self.play(*[items[i].animate.move_to(l1[c]) for i, c in zip(keep, cells)], FadeOut(ct),
                      *[items[i].animate.set_color(C_FP) for i in bumped], run_time=1.2)
            self.play(FadeIn(l2), FadeIn(t2))
            self.play(*[items[i].animate.move_to(l2[k]).set_color(C_MAYBE) for k, i in enumerate(bumped[:5])],
                      items[bumped[5]].animate.move_to(l2.get_right() + RIGHT * 0.5), run_time=1.0)
            self.play(FadeIn(l3), FadeIn(t3))
            self.play(items[bumped[5]].animate.move_to(l3[0]).set_color(C_NO), run_time=0.7)

        with self.say("v_10"):
            grp = VGroup(*[SurroundingRectangle(l1[4 * g:4 * g + 4], color=WHITE, buff=0.0, stroke_width=3) for g in range(6)])
            meta = VGroup(*[Text(s, font=MONO, font_size=22, color=C_MAYBE).next_to(grp[g], UP, buff=0.12)
                            for g, s in enumerate(("00", "10", "10", "00", "00", "10"))])
            ml = Text("2 bits per group: who was bumped?", font_size=24, color=C_MAYBE).next_to(meta, UP, buff=0.25)
            self.play(Create(grp))
            self.play(FadeIn(meta), FadeIn(ml))

        with self.say("v_11"):
            ov = VGroup(Text("overhead", font_size=26, color=C_DIM), Text("≪ 1%", font_size=48, weight=BOLD, color=C_NO))
            ov.arrange(DOWN, buff=0.15).move_to(RIGHT * 4.2 + DOWN * 1.3)
            self.play(FadeIn(ov, scale=1.3))
            who = Text("Dillinger, Hübschle-Schneider, Sanders, Walzer · 2022", font_size=20, color=C_DIM).move_to(DOWN * 2.5)
            self.play(FadeIn(who))
        self.clear_all()


# ======================================================================
class S08ProsCons(NarratedScene):
    def construct(self):
        self.section_title(7, "Pros and cons")
        pros = ["Very small: ~30% below Bloom", "Tunable: CPU time vs space", "Any fingerprint size"]
        cons = ["Static: no adds, no deletes", "Slower to build (3–4×)", "More memory while building",
                "Lookups slower than Bloom"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, font_size=26) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        crow = VGroup(*[bullet_row(t, False, font_size=26) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ccol.move_to(UP * 0.35).align_to(RIGHT * 0.8, LEFT)
        pcol.align_to(LEFT * 6.3, LEFT).align_to(ccol, UP)
        divider = Line(UP * 2.9, DOWN * 2.4, color=C_DIM, stroke_width=2).move_to(RIGHT * 0.3 + UP * 0.25)

        with self.say("pc_1"):
            self.play(FadeIn(ph, shift=DOWN * 0.2), FadeIn(ch, shift=DOWN * 0.2), Create(divider))
        for i in range(3):
            with self.say(f"pc_{i + 2}"):
                self.play(FadeIn(prow[i], shift=RIGHT * 0.3))
                self.play(Indicate(prow[i][1], color=C_NO, scale_factor=1.05))
        for i in range(4):
            with self.say(f"pc_{i + 5}"):
                if i == 0:
                    self.play(Indicate(ch, color=C_FP))
                self.play(FadeIn(crow[i], shift=RIGHT * 0.3))
                self.play(Indicate(crow[i][1], color=C_FP, scale_factor=1.05))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S09Uses(NarratedScene):
    def construct(self):
        self.section_title(8, "Where Ribbon filters shine")

        with self.say("u_1"):
            b = pill("build once", C_RIBBON, font_size=30)
            line = Line(ORIGIN, RIGHT * 7.5, color=C_FILTER, stroke_width=6)
            g = VGroup(b, line).arrange(RIGHT, buff=0.2).move_to(UP * 0.5)
            lab = Text("look up, look up, look up …", font_size=28, color=C_FILTER).next_to(line, DOWN, buff=0.4)
            self.play(FadeIn(b, scale=1.2))
            self.play(Create(line), FadeIn(lab), run_time=2)
            ticks = VGroup(*[Dot(line.point_from_proportion(p), color=C_MAYBE, radius=0.09) for p in np.linspace(0.05, 0.95, 12)])
            self.play(LaggedStartMap(FadeIn, ticks, scale=2, lag_ratio=0.1))

        with self.say("u_2"):
            self.clear_all(0.4)
            db = database_icon(BLUE_D, None, 1.2)
            nm = VGroup(Text("RocksDB", font_size=52, weight=BOLD), Text("Ribbon option since version 6.15 (2020)", font_size=24, color=C_DIM))
            nm.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
            VGroup(db, nm).arrange(RIGHT, buff=0.7).move_to(UP * 0.4)
            self.play(FadeIn(db), Write(nm[0]))
            self.play(FadeIn(nm[1]))

        counts = [2, 4, 8]
        levels = VGroup()
        for n in counts:
            levels.add(VGroup(*[file_icon(BLUE_D, None, 0.8) for _ in range(n)]).arrange(RIGHT, buff=0.3))
        for k, l in enumerate(levels):
            l.move_to(UP * (1.7 - 1.5 * k) + LEFT * 0.9)
        names = VGroup(*[Text(f"level {k}", font_size=24, color=C_DIM).move_to([-6.0, l.get_y(), 0]) for k, l in enumerate(levels)])
        with self.say("u_3"):
            self.clear_all(0.4)
            for k, l in enumerate(levels):
                self.play(FadeIn(names[k]), LaggedStartMap(FadeIn, l, lag_ratio=0.1), run_time=0.8)
            fl = VGroup(*[filter_icon(C_DIM, 0.35, None).next_to(f, RIGHT, buff=-0.12).shift(UP * 0.2) for l in levels for f in l])
            self.play(LaggedStartMap(FadeIn, fl, lag_ratio=0.05))

        with self.say("u_4"):
            nb = counts[0] + counts[1]
            tag1 = Text("Bloom: fast to build", font_size=24, color=C_BLOOM).move_to([4.6, (levels[0].get_y() + levels[1].get_y()) / 2, 0])
            tag2 = Text("Ribbon: small", font_size=24, color=C_RIBBON).move_to([4.9, levels[2].get_y(), 0])
            self.play(fl[:nb].animate.set_color(C_BLOOM), FadeIn(tag1))
            self.play(fl[nb:].animate.set_color(C_RIBBON), FadeIn(tag2))

        with self.say("u_5"):
            self.clear_all(0.4)
            srv = labeled_box("server", "builds the list", C_FILTER, 2.8, 1.4).move_to(LEFT * 4.5 + UP * 0.4)
            dev = VGroup(*[VGroup(RoundedRectangle(corner_radius=0.08, width=0.55, height=0.95, stroke_color=C_DIM,
                                                   fill_color=C_DIM, fill_opacity=0.15), Dot(radius=0.04, color=C_DIM).shift(DOWN * 0.38))
                           for _ in range(12)]).arrange_in_grid(3, 4, buff=(0.5, 0.35)).move_to(RIGHT * 3.8 + UP * 0.4)
            self.play(FadeIn(srv), FadeIn(dev))
            fi = [filter_icon(C_RIBBON, 0.4, None).move_to(srv) for _ in dev]
            self.play(LaggedStart(*[f.animate.move_to(d) for f, d in zip(fi, dev)], lag_ratio=0.08), run_time=2)

        with self.say("u_6"):
            self.clear_all(0.4)
            arc = VGroup(*[file_icon(GREEN_D, None, 0.9) for _ in range(18)]).arrange_in_grid(3, 6, buff=0.25).move_to(LEFT * 2.2 + UP * 0.3)
            tx = VGroup(Text("written once", font_size=32), Text("searched for years", font_size=32, color=C_RIBBON))
            tx.arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(arc, RIGHT, buff=1.0)
            self.play(LaggedStartMap(FadeIn, arc, lag_ratio=0.05))
            self.play(FadeIn(tx))

        with self.say("u_7"):
            self.clear_all(0.4)
            e = MathTex(r"z_1 \oplus z_4 \oplus z_6 =", font_size=56)
            f = pill("fingerprint", C_MAYBE, font_size=32)
            VGroup(e, f).arrange(RIGHT, buff=0.35).move_to(UP * 0.8)
            v = pill("value", C_FILTER, font_size=32).move_to(f)
            self.play(Write(e), FadeIn(f))
            self.play(FadeOut(f, shift=UP * 0.4), FadeIn(v, shift=UP * 0.4))
            nn = Text("“retrieval”: a map that never stores its keys", font_size=30, color=C_FILTER).move_to(DOWN * 0.9)
            self.play(FadeIn(nn))
        self.clear_all()


# ======================================================================
class S10NotUse(NarratedScene):
    def construct(self):
        self.section_title(9, "When not to use one")
        items = [("Items keep arriving", "Bloom filter"), ("Items must be removed", "cuckoo filter"),
                 ("Short-lived filters", "building costs too much"), ("Speed beats memory", "blocked Bloom, binary fuse"),
                 ("A wrong “yes” is unacceptable", "use an exact set")]
        rows = VGroup(*[VGroup(cross_mark(scale=0.7), Text(a, font_size=28), Text("→ " + b, font_size=24, color=C_DIM))
                        .arrange(RIGHT, buff=0.3) for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        col_x = max(r[1].get_right()[0] for r in rows) + 0.4
        for r in rows:
            r[2].move_to(r[1], coor_mask=[0, 1, 0]).align_to([col_x, 0, 0], LEFT)
        rows.move_to(DOWN * 0.1)
        with self.say("n_1"):
            self.play(Write(Text("The wrong tool when…", font_size=40, color=C_FP).to_edge(UP, buff=0.45)))
        for i in range(5):
            with self.say(f"n_{i + 2}"):
                self.play(FadeIn(rows[i][:2], shift=RIGHT * 0.3))
                self.play(FadeIn(rows[i][2]))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S11Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_RIBBON)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))

        with self.say("s_2"):
            tb = SolutionTable(Z).move_to(UP * 1.2)
            eq = MathTex(r"\text{cat: } z_0 \oplus z_1 = \mathtt{010}", font_size=48, color=C_RIBBON).move_to(DOWN * 0.8)
            self.play(FadeIn(tb))
            self.play(*[tb.cells[j].animate.set_fill(C_RIBBON, 0.5) for j in slots_of("cat")], Write(eq))

        with self.say("s_3"):
            self.play(FadeOut(tb), FadeOut(eq), run_time=0.4)
            c = 0.3
            grid = VGroup(*[Square(c * 0.92, stroke_width=0, fill_color=C_RIBBON if 0 <= j - i <= 4 else GREY_E,
                                   fill_opacity=0.85 if 0 <= j - i <= 4 and (i == j or (i * 7 + j * 5) % 3) else 0.25)
                            .move_to([j * c, -i * c, 0]) for i in range(14) for j in range(18)]).move_to(LEFT * 3.2 + UP * 0.1)
            ws = VGroup(*[Text(s, font_size=32) for s in ("Rapid", "Incremental", "Boolean", "Banding", "ON the fly")])
            ws.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(RIGHT * 3 + UP * 0.1)
            for w, n in zip(ws, (1, 1, 1, 1, 2)):
                w[:n].set_color(C_RIBBON)
            self.play(FadeIn(grid, lag_ratio=0.003), run_time=1.5)
            self.play(LaggedStartMap(FadeIn, ws, shift=RIGHT * 0.2, lag_ratio=0.25))

        rows = VGroup(VGroup(pill("homogeneous", C_RIBBON, font_size=28), Text("never fails to build", font_size=28)),
                      VGroup(pill("balanced", C_RIBBON, font_size=28), Text("< 1% overhead", font_size=28)),
                      VGroup(pill("BuRR", C_RIBBON, font_size=28), Text("< 1% overhead", font_size=28)))
        for k, r in enumerate(rows):
            r[0].move_to([-2.4, 1.4 - k * 0.9, 0])
            r[1].move_to([0.2, 1.4 - k * 0.9, 0], aligned_edge=LEFT)
        with self.say("s_4"):
            self.play(FadeOut(grid), FadeOut(ws), run_time=0.4)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.4))

        with self.say("s_5"):
            tr = VGroup(bullet_row("saves memory", True, 28), bullet_row("costs CPU time, and it's static", False, 28))
            tr.arrange(RIGHT, buff=0.9).move_to(DOWN * 1.7)
            self.play(FadeIn(tr[0], shift=UP * 0.2))
            self.play(FadeIn(tr[1], shift=UP * 0.2))

        with self.say("s_6"):
            self.clear_all(0.4)
            pairs = [("items keep arriving", "Bloom", C_BLOOM), ("items come and go", "cuckoo", C_CUCKOO),
                     ("fixed set, precious memory", "Ribbon", C_RIBBON)]
            for k, (a, b, col) in enumerate(pairs):
                y = 1.6 - 1.2 * k
                p = pill(a, col, font_size=30)
                p.move_to([0.2 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=36, weight=BOLD, color=col)
                                                           .move_to([0.8, y, 0], aligned_edge=LEFT)))

        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)),
                      Create(ribbon_wave(9).move_to(DOWN * 1.2)))
        self.wait(1)
        self.clear_all()
