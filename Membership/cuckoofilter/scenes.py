"""Cuckoo filters: history, how they work, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import math

from manim import *

from common import *

# ---------------------------------------------------------------- example data
# The filter example: 8 buckets x 2 slots, 8-bit fingerprints shown as hex.
# FP_HASH is the (3-bit) hash of each fingerprint used for the alternate bucket.
NB = 8
FP_HASH = {"A7": 5, "2F": 3, "C1": 6, "3C": 2, "88": 2, "5E": 7, "19": 1, "E0": 5, "47": 6, "6D": 1}
# item -> (fingerprint, first bucket)
ITEM = {"cat": ("A7", 1), "rat": ("6D", 3), "owl": ("2F", 1), "ape": ("C1", 2), "dog": ("3C", 4),
        "bat": ("88", 4), "fox": ("5E", 6), "hen": ("19", 6), "emu": ("E0", 1), "yak": ("47", 2),
        "gnu": ("3C", 4)}
FP_COLOR = {"A7": BLUE_C, "6D": BLUE_C, "2F": TEAL_C, "C1": PURPLE_B, "3C": GREEN_C, "88": PINK,
            "5E": MAROON_B, "19": GOLD_C, "E0": ORANGE, "47": RED_B}


def alt(i, fp):
    return i ^ FP_HASH[fp]


def buckets(item):
    fp, i = ITEM[item]
    return fp, i, alt(i, fp)


# Sanity checks for the numbers spoken in the narration.
assert buckets("cat") == ("A7", 1, 4)
assert buckets("rat") == ("6D", 3, 2)
assert alt(1, "2F") == 2 and alt(4, "88") == 6 and alt(6, "19") == 7
assert buckets("emu")[1:] == (1, 4) and buckets("yak")[1:] == (2, 4)
assert buckets("gnu") == buckets("dog")
for _w in ("owl", "ape", "dog", "bat", "fox", "hen"):
    assert 0 <= alt(ITEM[_w][1], ITEM[_w][0]) < NB


def chip(fp, font_size=26):
    return fp_label(fp, FP_COLOR.get(fp, C_ITEM), font_size=font_size)


def hop_arrow(table, i, j, color=C_CUCKOO, below=False):
    """Curved arrow from bucket i to bucket j, drawn above (or below) the table."""
    if below:
        a, b = table.idx[i].get_bottom() + DOWN * 0.05, table.idx[j].get_bottom() + DOWN * 0.05
    else:
        a, b = table.frames[i].get_top() + UP * 0.05, table.frames[j].get_top() + UP * 0.05
    s = 1 if b[0] > a[0] else -1
    ang = -s * PI / 2.5 if not below else s * PI / 2.5
    return CurvedArrow(a, b, angle=ang, color=color, stroke_width=4, tip_length=0.2)


def xor_line(a, b, font_size=34):
    """'a ⊕ b = c' with the bucket numbers in decimal."""
    return MathTex(f"{a}", r"\oplus", f"{b}", "=", f"{a ^ b}", font_size=font_size)


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Cuckoo Filters", font_size=80, weight=BOLD)
        sub = Text("How they work, and when to use them", font_size=32, color=C_DIM)
        sub.next_to(title, DOWN, buff=0.4)
        t = BucketTable(8, 2, cell_w=0.75, cell_h=0.42, gap=0.15, index_size=1).next_to(sub, DOWN, buff=0.6)
        t.remove(t.idx)
        fps = [chip(fp, 18) for fp in ("A7", "3C", "88", "5E", "19", "C1")]
        for c, (i, s) in zip(fps, [(1, 0), (4, 0), (4, 1), (6, 0), (7, 0), (2, 0)]):
            c.scale(0.8)
            t.place(c, i, s)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(FadeIn(t))
        self.play(LaggedStart(*[FadeIn(c, scale=1.4) for c in fps], lag_ratio=0.15), run_time=1.2)
        self.wait(1.2)
        self.play(FadeOut(VGroup(title, sub, t, *fps)))

        # ---- recap of Bloom filters
        with self.say("intro_1"):
            cells = VGroup(*[Square(0.55, stroke_color=C_DIM, stroke_width=2) for _ in range(12)])
            cells.arrange(RIGHT, buff=0).move_to(UP * 0.4)
            ones = [1, 4, 6, 9]
            bits = VGroup(*[Text("1" if i in ones else "0", font=MONO, font_size=24,
                                 color=WHITE if i in ones else C_DIM).move_to(c) for i, c in enumerate(cells)])
            for i in ones:
                cells[i].set_fill(C_BLOOM, 0.5).set_stroke(C_BLOOM)
            lbl = Text("Bloom filter", font_size=32, color=C_BLOOM).next_to(cells, UP, buff=0.5)
            no = pill("definitely not", C_NO, font_size=26)
            may = pill("probably yes", C_MAYBE, font_size=26)
            VGroup(no, may).arrange(RIGHT, buff=0.8).next_to(cells, DOWN, buff=0.7)
            self.play(FadeIn(lbl), Create(cells), FadeIn(bits))
            self.play(FadeIn(no, shift=UP * 0.2), FadeIn(may, shift=UP * 0.2))

        with self.say("intro_2"):
            self.play(FadeOut(VGroup(no, may)), run_time=0.4)
            a_lbl = pill("cat", C_ITEM, font_size=24).move_to(LEFT * 2.5 + DOWN * 1.6)
            b_lbl = pill("dog", GREEN_C, font_size=24).move_to(RIGHT * 2.5 + DOWN * 1.6)
            arr_a = VGroup(*[Arrow(a_lbl.get_top(), cells[i].get_bottom(), buff=0.08, color=C_ITEM,
                                   stroke_width=3) for i in (1, 6)])
            arr_b = VGroup(*[Arrow(b_lbl.get_top(), cells[i].get_bottom(), buff=0.08, color=GREEN_C,
                                   stroke_width=3) for i in (6, 9)])
            self.play(FadeIn(a_lbl), FadeIn(b_lbl), *[GrowArrow(a) for a in arr_a], *[GrowArrow(a) for a in arr_b])
            dl = Text("delete cat?", font_size=28, color=C_FP).next_to(a_lbl, LEFT, buff=0.3)
            self.play(FadeIn(dl), Circumscribe(cells[6], color=C_FP))
            self.play(cells[6].animate.set_fill(opacity=0).set_stroke(C_FP),
                      Transform(bits[6], Text("0", font=MONO, font_size=24, color=C_FP).move_to(cells[6])))
            warn = Text("dog is lost too!", font_size=28, color=C_FP).next_to(b_lbl, RIGHT, buff=0.3)
            self.play(FadeIn(warn), Wiggle(b_lbl))

        with self.say("intro_3"):
            self.clear_all(0.4)
            t2 = Text("The cuckoo filter", font_size=64, weight=BOLD, color=C_CUCKOO).move_to(UP * 1.0)
            yr = Text("since 2014", font_size=30, color=C_DIM).next_to(t2, DOWN, buff=0.3)
            self.play(Write(t2), FadeIn(yr))

        with self.say("intro_4"):
            feats = VGroup(pill("deletes", C_NO, font_size=30), pill("fast lookups", C_FILTER, font_size=30),
                           pill("compact", C_ITEM, font_size=30)).arrange(RIGHT, buff=0.6).next_to(yr, DOWN, buff=0.8)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.3) for f in feats], lag_ratio=0.3))

        with self.say("intro_5"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "How accurate, how small",
                      "Pros and cons", "Where to use it, and where not to"]
            rows = VGroup(*[
                VGroup(Text(f"{i + 1}", font_size=28, color=C_CUCKOO, weight=BOLD),
                       Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                for i, s in enumerate(topics)
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")

        with self.say("hist_1"):
            n = nest(1.4).move_to(DOWN * 0.6)
            eggs = VGroup(*[egg(scale=1.1) for _ in range(3)]).arrange(RIGHT, buff=0.12)
            eggs.move_to(n.get_center() + UP * 0.05)
            name = Text("the common cuckoo", font_size=40, color=C_CUCKOO).move_to(UP * 2.3)
            self.play(Write(name), Create(n))
            self.play(LaggedStartMap(FadeIn, eggs, scale=0.5, lag_ratio=0.2))

        with self.say("hist_2"):
            ce = egg("#7fa0c0", scale=1.35).move_to(UP * 1.6 + RIGHT * 0.2)
            cl = Text("cuckoo egg", font_size=24, color="#9fc0e0").next_to(ce, RIGHT, buff=0.3)
            self.play(FadeIn(ce, shift=DOWN * 0.4), FadeIn(cl))
            self.play(FadeOut(cl), ce.animate.move_to(eggs[2].get_center() + UP * 0.08),
                      eggs[2].animate.shift(UP * 0.9 + RIGHT * 1.6).rotate(-0.8), run_time=1.2)
            self.play(eggs[2].animate.shift(DOWN * 2.2 + RIGHT * 1.0).rotate(-1.5).set_opacity(0.3), run_time=0.9)
            push = Text("pushes the others out", font_size=28, color=C_DIM).next_to(n, DOWN, buff=0.4)
            self.play(FadeIn(push))

        with self.say("hist_3"):
            self.clear_all(0.4)
            year = Text("2001", font_size=80, weight=BOLD, color=C_CUCKOO).move_to(UP * 1.9)
            who = Text("Rasmus Pagh  &  Flemming Friche Rodler", font_size=34).next_to(year, DOWN, buff=0.4)
            paper = pill("“Cuckoo Hashing”", C_FILTER, font_size=32).next_to(who, DOWN, buff=0.5)
            self.play(FadeIn(year, scale=1.3))
            self.play(Write(who), FadeIn(paper, shift=UP * 0.2))

        with self.say("hist_4"):
            self.play(FadeOut(who), FadeOut(paper), year.animate.scale(0.5).to_corner(UL, buff=0.5), run_time=0.6)
            t = BucketTable(6, 1, cell_w=1.15, cell_h=0.7).move_to(DOWN * 0.3)
            old = chip("old", 26)
            t.place(old, 2)
            self.play(FadeIn(t), FadeIn(old))
            new = fp_label("new", C_CUCKOO, 26).move_to(t.slot_center(2, 0) + UP * 1.8)
            self.play(FadeIn(new, shift=DOWN * 0.2))
            t.take(2, 0)
            self.play(t.move_anim(new, 2, 0), old.animate.shift(UP * 1.1), run_time=0.8)
            arr = hop_arrow(t, 2, 4)
            self.play(Create(arr))
            self.play(t.move_anim(old, 4, 0, path_arc=-PI / 2.5), run_time=0.9)

        with self.say("hist_5"):
            self.play(FadeOut(arr), run_time=0.3)
            bx = VGroup(*[SurroundingRectangle(t.slots[i][0], color=C_MAYBE, buff=0.04, stroke_width=5) for i in (2, 4)])
            lbl = Text("lookup: at most 2 places, worst case", font_size=32, color=C_MAYBE).next_to(t, DOWN, buff=0.8)
            self.play(Create(bx), FadeIn(lbl))

        with self.say("hist_6"):
            self.clear_all(0.4)
            year = Text("2013", font_size=64, weight=BOLD, color=C_CUCKOO).move_to(UP * 2.5)
            ppl = VGroup(*[VGroup(person_icon(C_DIM, 1.0), Text(nm, font_size=24), Text(org, font_size=18, color=C_DIM))
                           .arrange(DOWN, buff=0.15) for nm, org in
                           (("Bin Fan", "Carnegie Mellon"), ("David G. Andersen", "Carnegie Mellon"),
                            ("Michael Kaminsky", "Intel Labs"))]).arrange(RIGHT, buff=1.0).move_to(UP * 0.4)
            memc = pill("MemC3: a faster Memcached, using cuckoo hashing", C_FILTER, font_size=26).move_to(DOWN * 1.7)
            self.play(FadeIn(year))
            self.play(LaggedStartMap(FadeIn, ppl, shift=UP * 0.2, lag_ratio=0.2))
            self.play(FadeIn(memc, shift=UP * 0.2))

        with self.say("hist_7"):
            self.play(FadeOut(memc), Transform(year, Text("2014", font_size=64, weight=BOLD, color=C_CUCKOO).move_to(year)))
            mm = VGroup(person_icon(C_MAYBE, 1.0), Text("Michael Mitzenmacher", font_size=24, color=C_MAYBE),
                        Text("Harvard", font_size=18, color=C_DIM)).arrange(DOWN, buff=0.15)
            four = VGroup(*[p.copy() for p in ppl], mm).arrange(RIGHT, buff=0.7).move_to(UP * 0.4)
            self.play(*[p.animate.move_to(q) for p, q in zip(ppl, four)])
            self.play(FadeIn(mm, shift=LEFT * 0.3))
            note = Text("(also in our Bloom filter video)", font_size=20, color=C_DIM).next_to(mm, DOWN, buff=0.25)
            self.play(FadeIn(note))

        with self.say("hist_8"):
            self.clear_all(0.4)
            page = Rectangle(width=8.6, height=4.4, stroke_color=C_DIM, fill_color=WHITE, fill_opacity=0.06).move_to(UP * 0.3)
            ttl = Text("Cuckoo Filter:\nPractically Better Than Bloom", font_size=36, weight=BOLD,
                       line_spacing=1.1).move_to(page.get_top() + DOWN * 1.0)
            by = Text("B. Fan, D. G. Andersen, M. Kaminsky, M. D. Mitzenmacher", font_size=20,
                      color=C_DIM).next_to(ttl, DOWN, buff=0.3)
            conf = Text("ACM CoNEXT 2014 · Sydney", font_size=20, color=C_DIM).next_to(by, DOWN, buff=0.12)
            lines = VGroup(*[Line(LEFT * 3.4, RIGHT * (3.4 - (i % 3) * 0.7), stroke_color=C_DIM, stroke_width=2)
                             for i in range(4)]).arrange(DOWN, buff=0.18, aligned_edge=LEFT).next_to(conf, DOWN, buff=0.35)
            self.play(FadeIn(page), Write(ttl), run_time=1.5)
            self.play(FadeIn(by), FadeIn(conf), Create(lines))

        with self.say("hist_9"):
            hl = ttl[-26:]  # "PracticallyBetterThanBloom"
            box = SurroundingRectangle(hl, color=C_MAYBE, buff=0.08)
            q = Text("?", font_size=90, color=C_MAYBE, weight=BOLD).next_to(page, RIGHT, buff=0.4)
            self.play(Create(box), hl.animate.set_color(C_MAYBE))
            self.play(FadeIn(q, scale=1.5))

        with self.say("hist_10"):
            self.clear_all(0.4)
            line = Line(LEFT * 6.3, RIGHT * 6.3, color=C_DIM, stroke_width=3).move_to(DOWN * 0.3)
            events = [(1970, "Bloom filter", C_BLOOM, 1), (2001, "Cuckoo hashing", C_FILTER, -1),
                      (2013, "MemC3", C_DIM, 1), (2014, "Cuckoo filter", C_CUCKOO, -1),
                      (2018, "Morton", C_DIM, 1), (2019, "Vacuum", C_DIM, -1), (2020, "Xor", C_DIM, 1)]
            self.play(Create(line))
            marks = VGroup()
            for k, (yr, name, col, side) in enumerate(events):
                p = line.point_from_proportion((k + 0.5) / len(events))
                d = Dot(p, color=col, radius=0.09)
                lab = VGroup(Text(str(yr), font_size=20, color=col), Text(name, font_size=22, color=col))
                lab.arrange(DOWN if side > 0 else UP, buff=0.08)
                lab.next_to(d, UP if side > 0 else DOWN, buff=0.3)
                marks.add(VGroup(d, lab))
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in marks], lag_ratio=0.3, run_time=3))
            self.play(Indicate(marks[3], color=C_CUCKOO))
        self.clear_all()


# ======================================================================
class S03CuckooHashing(NarratedScene):
    KEYS = {"cat": (2, 5), "dog": (5, 0), "emu": (2, 6)}

    def key_card(self, k):
        h1, h2 = self.KEYS[k]
        return VGroup(pill(k, C_ITEM, font_size=28),
                      MathTex(rf"h_1 = {h1},\ h_2 = {h2}", font_size=34)).arrange(RIGHT, buff=0.3)

    def construct(self):
        self.section_title(2, "Cuckoo hashing")
        t = BucketTable(8, 1, cell_w=1.15, cell_h=0.7).move_to(DOWN * 0.6)
        legend = VGroup().to_corner(UR)

        with self.say("ck_1"):
            self.play(FadeIn(t))
            lbl = Text("8 slots", font_size=26, color=C_DIM).next_to(t, DOWN, buff=0.6)
            self.play(FadeIn(lbl))

        with self.say("ck_2"):
            card = self.key_card("cat").move_to(UP * 2.6)
            arrs = VGroup(*[Arrow(card[0].get_bottom(), t.frames[i].get_top(), buff=0.1, color=C_ITEM,
                                  stroke_width=3) for i in self.KEYS["cat"]])
            self.play(FadeOut(lbl), FadeIn(card))
            self.play(*[GrowArrow(a) for a in arrs])

        def insert_simple(k, cue):
            nonlocal card, arrs
            with self.say(cue):
                if k != "cat":
                    card2 = self.key_card(k).move_to(UP * 2.6)
                    arrs2 = VGroup(*[Arrow(card2[0].get_bottom(), t.frames[i].get_top(), buff=0.1, color=C_ITEM,
                                           stroke_width=3) for i in self.KEYS[k]])
                    self.play(FadeOut(card), FadeOut(arrs), FadeIn(card2), *[GrowArrow(a) for a in arrs2])
                    card, arrs = card2, arrs2
                c = chip(k, 26).move_to(card[0])
                self.add(c)
                self.play(FadeOut(arrs), t.move_anim(c, self.KEYS[k][0], 0), run_time=0.9)
                return c

        cat = insert_simple("cat", "ck_3")
        dog = insert_simple("dog", "ck_4")

        # ---- emu evicts cat, cat evicts dog, dog lands in slot 0
        with self.say("ck_5"):
            card2 = self.key_card("emu").move_to(UP * 2.6)
            arrs = VGroup(*[Arrow(card2[0].get_bottom(), t.frames[i].get_top(), buff=0.1, color=C_ITEM,
                                  stroke_width=3) for i in self.KEYS["emu"]])
            self.play(FadeOut(card), FadeIn(card2), *[GrowArrow(a) for a in arrs])
            card = card2
            self.play(Indicate(t.frames[2], color=C_FP))
            emu = fp_label("emu", C_CUCKOO, 26).move_to(card[0])
            self.add(emu)
            t.take(2, 0)
            self.play(FadeOut(arrs), t.move_anim(emu, 2, 0), cat.animate.shift(UP * 1.1).set_color(C_CUCKOO),
                      run_time=1.0)

        with self.say("ck_6"):
            hint = MathTex(r"\text{cat: } 2 \to 5", font_size=34, color=C_CUCKOO).move_to(UP * 2.6 + RIGHT * 3.5)
            a1 = hop_arrow(t, 2, 5)
            self.play(FadeIn(hint), Create(a1))
            t.take(5, 0)
            self.play(t.move_anim(cat, 5, 0, path_arc=-PI / 2.5), dog.animate.shift(UP * 1.1).set_color(C_CUCKOO),
                      run_time=1.0)

        with self.say("ck_7"):
            hint2 = MathTex(r"\text{dog: } 5 \to 0", font_size=34, color=C_CUCKOO).next_to(hint, DOWN, buff=0.2)
            a2 = hop_arrow(t, 5, 0)
            self.play(FadeIn(hint2), Create(a2))
            self.play(t.move_anim(dog, 0, 0, path_arc=PI / 2.5), run_time=1.0)
            done = check_mark(scale=0.9).next_to(t.frames[0], DOWN, buff=0.55)
            self.play(FadeIn(done), FadeOut(a1), FadeOut(a2))

        with self.say("ck_8"):
            self.play(FadeOut(VGroup(card, hint, hint2, done)), run_time=0.4)
            q = VGroup(pill("dog ?", C_MAYBE, font_size=28),
                       MathTex(r"h_1 = 5,\ h_2 = 0", font_size=34)).arrange(RIGHT, buff=0.3).move_to(UP * 2.6)
            arrs = VGroup(*[Arrow(q[0].get_bottom(), t.frames[i].get_top(), buff=0.1, color=C_MAYBE,
                                  stroke_width=3) for i in (5, 0)])
            self.play(FadeIn(q), *[GrowArrow(a) for a in arrs])
            self.play(t.highlight(5), t.highlight(0))
            self.play(Indicate(dog, color=C_NO), FadeIn(check_mark(scale=0.9).next_to(t.frames[0], DOWN, buff=0.55)))

        with self.say("ck_9"):
            self.clear_all(0.4)
            t3 = BucketTable(8, 1, cell_w=1.15, cell_h=0.7).move_to(DOWN * 0.6)
            names = ["ant", "bee", "cow", "elk", "fly", "gar", "hog", "ibis"]
            chips = [t3.place(fp_label(nm, GREY_B, 24), i) for i, nm in enumerate(names)]
            crowded = Text("a crowded table", font_size=28, color=C_DIM).move_to(UP * 2.6)
            self.play(FadeIn(t3), FadeIn(VGroup(*chips)), FadeIn(crowded))
            cyc = [1, 4, 6, 1, 4, 6]
            for a, b in zip(cyc, cyc[1:]):
                ar = hop_arrow(t3, a, b, C_FP)
                self.play(Create(ar), Indicate(t3.frames[b], color=C_FP), run_time=0.45)
                self.play(FadeOut(ar), run_time=0.15)
            give = pill("give up after MaxKicks", C_FP, font_size=30).move_to(UP * 1.6)
            self.play(FadeIn(give, scale=1.2))

        # ---- load factor by bucket size
        with self.say("ck_10"):
            self.clear_all(0.4)
            data = [(1, 50), (2, 84), (4, 95), (8, 98)]
            ax = Axes(x_range=[0, 4.5, 1], y_range=[0, 100, 25], x_length=8, y_length=4, tips=False,
                      axis_config={"color": C_DIM, "include_ticks": False}).move_to(DOWN * 0.1)
            yl = VGroup(*[Text(f"{v}%", font_size=20, color=C_DIM).next_to(ax.c2p(0, v), LEFT, buff=0.15)
                          for v in (0, 50, 100)])
            ttl = Text("How full before inserts fail?", font_size=32).next_to(ax, UP, buff=0.4)
            bars = VGroup()
            for k, (b, pct) in enumerate(data):
                x = k + 0.8
                bar = Rectangle(width=1.1, height=ax.c2p(0, pct)[1] - ax.c2p(0, 0)[1], stroke_width=0,
                                fill_color=C_FP if b == 1 else (C_NO if b == 4 else C_FILTER), fill_opacity=0.85)
                bar.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
                v = Text(f"{pct}%", font_size=26, weight=BOLD).next_to(bar, UP, buff=0.1)
                xl = Text(f"{b} per bucket", font_size=20, color=C_DIM).next_to(ax.c2p(x, 0), DOWN, buff=0.2)
                bars.add(VGroup(bar, v, xl))
            self.play(Create(ax), FadeIn(yl), FadeIn(ttl))
            self.play(GrowFromEdge(bars[0][0], DOWN), FadeIn(bars[0][1:]))

        with self.say("ck_11"):
            for g in bars[1:]:
                self.play(GrowFromEdge(g[0], DOWN), FadeIn(g[1:]), run_time=0.7)
            self.play(Circumscribe(bars[2], color=C_NO))
        self.clear_all()


# ======================================================================
class S04Fingerprints(NarratedScene):
    def construct(self):
        self.section_title(3, "From hash table to filter")

        with self.say("st_1"):
            key = pill("https://example.com/users/8f14e45f-ceea-467a/profile", C_ITEM, font_size=24).move_to(UP * 1.2)
            slot = Rectangle(width=1.05, height=0.56, stroke_color=C_DIM).move_to(DOWN * 0.8)
            sl = Text("one slot", font_size=22, color=C_DIM).next_to(slot, DOWN, buff=0.15)
            self.play(FadeIn(key), Create(slot), FadeIn(sl))
            arr = Arrow(key.get_bottom(), slot.get_top(), color=C_FP, buff=0.1)
            self.play(GrowArrow(arr))
            big = Text("far too big!", font_size=28, color=C_FP).next_to(arr, RIGHT, buff=0.3)
            self.play(FadeIn(big), FadeIn(cross_mark(scale=1.0).next_to(big, RIGHT, buff=0.2)), Wiggle(key))

        with self.say("st_2"):
            self.clear_all(0.4)
            item = pill("cat", C_ITEM, font_size=34).move_to(LEFT * 5 + UP * 0.8)
            hbox = labeled_box("hash", None, C_DIM, width=1.8, height=1.0).move_to(LEFT * 2.2 + UP * 0.8)
            digest = Text("A7 3F 91 0C 5B E2 …", font=MONO, font_size=34).move_to(RIGHT * 3.0 + UP * 0.8)
            a1 = Arrow(item.get_right(), hbox.get_left(), color=C_DIM)
            a2 = Arrow(hbox.get_right(), digest.get_left(), color=C_DIM)
            self.play(FadeIn(item), GrowArrow(a1), FadeIn(hbox))
            self.play(GrowArrow(a2), Write(digest))
            fpbox = SurroundingRectangle(digest[:2], color=C_CUCKOO, buff=0.08)
            fpl = Text("fingerprint", font_size=26, color=C_CUCKOO).next_to(fpbox, DOWN, buff=0.2)
            self.play(Create(fpbox), FadeIn(fpl), digest[2:].animate.set_opacity(0.35))

        with self.say("st_3"):
            bits = Text("1010 0111", font=MONO, font_size=40).move_to(DOWN * 1.2 + RIGHT * 0.2)
            eq = Text("A7  =", font=MONO, font_size=40, color=C_CUCKOO).next_to(bits, LEFT, buff=0.4)
            b8 = Text("8 bits", font_size=26, color=C_DIM).next_to(bits, RIGHT, buff=0.5)
            self.play(TransformFromCopy(digest[:2], eq), Write(bits))
            self.play(FadeIn(b8))

        with self.say("st_4"):
            self.clear_all(0.4)
            t = BucketTable(NB, 2).move_to(DOWN * 0.2)
            self.play(FadeIn(t))
            bb = Brace(t.frames[5], UP, color=C_FILTER)
            bl = Text("bucket", font_size=24, color=C_FILTER).next_to(bb, UP, buff=0.1)
            sal = Text("slot", font_size=24, color=C_MAYBE).move_to(t.slots[2][0].get_center() + UP * 1.3 + LEFT * 0.9)
            sa = Arrow(sal.get_bottom(), t.slots[2][0].get_center(), buff=0.08, color=C_MAYBE, stroke_width=3)
            sring = SurroundingRectangle(t.slots[2][0], color=C_MAYBE, buff=0, stroke_width=4)
            sa = VGroup(sa, sring)
            self.play(GrowFromCenter(bb), FadeIn(bl))
            self.play(GrowArrow(sa[0]), Create(sa[1]), FadeIn(sal))
            note = Text("2 slots per bucket here (4 is typical)", font_size=24, color=C_DIM).next_to(t, DOWN, buff=0.7)
            self.play(FadeIn(note))

        with self.say("st_5"):
            self.play(FadeOut(VGroup(bb, bl, sa, sal, note)), run_time=0.4)
            a7 = t.place(chip("A7"), 1, 0)
            self.play(FadeIn(a7, scale=1.3))
            t.take(1, 0)
            self.play(a7.animate.shift(UP * 1.2).set_color(C_CUCKOO))
            qs = Text("?", font_size=64, color=C_CUCKOO, weight=BOLD).next_to(a7, RIGHT, buff=0.3)
            self.play(FadeIn(qs, scale=1.5))

        with self.say("st_6"):
            gone = pill("cat", C_ITEM, font_size=28).move_to(LEFT * 4.8 + UP * 2.8)
            self.play(FadeIn(gone))
            strike = Line(gone.get_left(), gone.get_right(), color=C_FP, stroke_width=6)
            gl = Text("original item: gone", font_size=24, color=C_FP).next_to(gone, DOWN, buff=0.2)
            self.play(Create(strike), gone.animate.set_opacity(0.5), FadeIn(gl))
            only = Text("all we have: A7", font_size=28, color=C_CUCKOO).move_to(RIGHT * 3.6 + UP * 2.8)
            self.play(FadeIn(only))

        with self.say("st_7"):
            self.clear_all(0.4)
            ttl = Text("Partial-key cuckoo hashing", font_size=48, weight=BOLD, color=C_CUCKOO)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))

        with self.say("st_8"):
            f1 = MathTex(r"i_1", "=", r"\mathrm{hash}(x)", font_size=46)
            f2 = MathTex(r"i_2", "=", r"i_1", r"\oplus", r"\mathrm{hash}(f)", font_size=46)
            fs = VGroup(f1, f2).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(UP * 1.6)
            self.play(Write(f1))
            self.play(Write(f2))
            xl = Text("⊕ = XOR (bitwise exclusive or)", font_size=22, color=C_DIM).next_to(fs, RIGHT, buff=0.6)
            self.play(FadeIn(xl), f2[3].animate.set_color(C_CUCKOO))

        t = BucketTable(NB, 2).move_to(DOWN * 1.35)
        with self.say("st_9"):
            self.play(FadeOut(xl), fs.animate.scale(0.75).to_corner(UL, buff=0.35).shift(DOWN * 0.8), FadeIn(t))
            item = pill("cat", C_ITEM, font_size=30).move_to(LEFT * 1.0 + UP * 2.0)
            facts = VGroup(MathTex(r"i_1 = 1", font_size=38), MathTex(r"f = \mathtt{A7}", font_size=38),
                           MathTex(r"\mathrm{hash}(\mathtt{A7}) = 5", font_size=38)).arrange(RIGHT, buff=0.6)
            facts.next_to(item, RIGHT, buff=0.5)
            self.play(FadeIn(item))
            self.play(LaggedStart(*[FadeIn(f, shift=LEFT * 0.2) for f in facts], lag_ratio=0.4))
            self.play(t.highlight(1, C_ITEM))

        with self.say("st_10"):
            calc = VGroup(MathTex(r"001", r"\oplus", r"101", "=", r"100", font_size=40),
                          MathTex(r"1 \oplus 5 = 4", font_size=40)).arrange(RIGHT, buff=1.0).move_to(UP * 0.55)
            calc[0][4].set_color(C_CUCKOO)
            self.play(Write(calc[0]))
            self.play(FadeIn(calc[1]))
            fwd = hop_arrow(t, 1, 4, C_ITEM)
            self.play(Create(fwd), t.highlight(4, C_ITEM))
            a7 = t.place(chip("A7"), 1, 0)
            a7b = chip("A7").move_to(t.slot_center(4, 0)).set_opacity(0.35)
            self.play(FadeIn(a7), FadeIn(a7b))

        with self.say("st_11"):
            calc2 = VGroup(MathTex(r"100", r"\oplus", r"101", "=", r"001", font_size=40),
                           MathTex(r"4 \oplus 5 = 1", font_size=40)).arrange(RIGHT, buff=1.0).move_to(calc)
            calc2[0][4].set_color(C_CUCKOO)
            self.play(FadeOut(calc), FadeIn(calc2))
            back = hop_arrow(t, 4, 1, C_CUCKOO, below=True)
            self.play(Create(back))

        with self.say("st_12"):
            only = Text("needs only the fingerprint", font_size=28, color=C_CUCKOO).move_to(calc2)
            self.play(FadeOut(calc2), FadeIn(only), FadeOut(item), facts[0].animate.set_opacity(0.3))
            self.play(Indicate(a7, color=C_CUCKOO), Indicate(a7b, color=C_CUCKOO))

        with self.say("st_13"):
            self.clear_all(0.4)
            ok = VGroup(Text("8 buckets = 2³", font_size=32, color=C_NO),
                        MathTex(r"i \oplus h \in \{0,\dots,7\}", font_size=40)).arrange(DOWN, buff=0.3)
            bad = VGroup(Text("6 buckets", font_size=32, color=C_FP),
                         MathTex(r"5 \oplus 3 = 6", r"\ \text{(no bucket 6!)}", font_size=40)).arrange(DOWN, buff=0.3)
            bad[1][1].set_color(C_FP)
            VGroup(ok, bad).arrange(RIGHT, buff=1.8).move_to(UP * 0.4)
            self.play(FadeIn(ok, shift=UP * 0.2))
            self.play(FadeIn(bad, shift=UP * 0.2))
            self.play(FadeIn(check_mark(scale=1.2).next_to(ok, DOWN, buff=0.4)),
                      FadeIn(cross_mark(scale=1.2).next_to(bad, DOWN, buff=0.4)))
        self.clear_all()


# ======================================================================
class S05Operations(NarratedScene):
    def show_item(self, name, verb="insert", color=C_ITEM):
        """Item pill plus its fingerprint and bucket pair, shown above the table."""
        fp, i1, i2 = buckets(name)
        p = pill(f"{verb} “{name}”" if verb else name, color, font_size=28)
        info = MathTex(rf"f = \mathtt{{{fp}}}", r",\quad", rf"i_1 = {i1}", r",\quad",
                       rf"i_2 = {i1} \oplus {FP_HASH[fp]} = {i2}", font_size=34)
        g = VGroup(p, info).arrange(RIGHT, buff=0.5).move_to(UP * 2.55)
        return g

    def kick(self, t, new, i, s):
        """`new` takes slot (i, s); returns the evicted chip, lifted above the table."""
        victim = t.take(i, s)
        self.play(t.move_anim(new, i, s), victim.animate.move_to(t.frames[i].get_top() + UP * 0.45), run_time=0.9)
        self.play(victim[0].animate.set_stroke(C_CUCKOO, 4), run_time=0.3)
        return victim

    def relocate(self, t, victim, fp, frm):
        to = alt(frm, fp)
        calc = MathTex(rf"{frm} \oplus \mathrm{{hash}}(\mathtt{{{fp}}}) = {frm} \oplus {FP_HASH[fp]} = {to}",
                       font_size=32, color=C_CUCKOO).next_to(victim, UP, buff=0.15)
        if calc.get_right()[0] > 6.8:
            calc.shift(LEFT * (calc.get_right()[0] - 6.8))
        arr = hop_arrow(t, frm, to)
        self.play(FadeIn(calc), Create(arr))
        return to, calc, arr

    def construct(self):
        self.section_title(4, "Insert, lookup, delete")
        t = BucketTable(NB, 2).move_to(DOWN * 0.6)
        self.add(t)
        self.play(FadeIn(t))
        chips = {}

        # ---- insert cat
        with self.say("op_1"):
            hdr = self.show_item("cat")
            self.play(FadeIn(hdr))
            self.play(t.highlight(1, C_ITEM), t.highlight(4, C_ITEM))
            c = chip("A7").move_to(hdr[1][0])
            self.play(TransformFromCopy(hdr[1][0], c), run_time=0.5)
            self.play(t.move_anim(c, 1), run_time=0.8)
            chips["cat"] = c
            self.play(*t.unhighlight(1, 4))

        # ---- lookups
        with self.say("op_2"):
            self.play(FadeOut(hdr), run_time=0.3)
            steps = VGroup(Text("1. fingerprint f", font_size=28), Text("2. buckets i₁ and i₂", font_size=28),
                           Text("3. is f in either one?", font_size=28)).arrange(RIGHT, buff=0.7).move_to(UP * 2.55)
            self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.2) for s in steps], lag_ratio=0.4))

        with self.say("op_3"):
            self.play(FadeOut(steps), run_time=0.3)
            hdr = self.show_item("cat", "lookup", C_MAYBE)
            self.play(FadeIn(hdr))
            self.play(t.highlight(1), t.highlight(4))
            ring = SurroundingRectangle(chips["cat"], color=C_MAYBE, buff=0.05, stroke_width=5)
            ans = pill("probably yes", C_MAYBE, font_size=28).next_to(t, DOWN, buff=0.5)
            self.play(Create(ring), FadeIn(ans))

        with self.say("op_4"):
            self.play(FadeOut(VGroup(hdr, ring, ans)), *t.unhighlight(1, 4), run_time=0.4)
            hdr = self.show_item("rat", "lookup", C_MAYBE)
            self.play(FadeIn(hdr))
            self.play(t.highlight(3, C_NO), t.highlight(2, C_NO))
            ans = pill("definitely not", C_NO, font_size=28).next_to(t, DOWN, buff=0.5)
            self.play(FadeIn(ans))

        with self.say("op_5"):
            self.play(FadeOut(VGroup(hdr, ans)), *t.unhighlight(2, 3), run_time=0.4)
            cf = Text("cuckoo filter: 2 buckets", font_size=28, color=C_CUCKOO).move_to(UP * 2.55 + LEFT * 3.2)
            bf = Text("Bloom filter: k places", font_size=28, color=C_BLOOM).move_to(UP * 2.55 + RIGHT * 3.2)
            self.play(FadeIn(cf), t.highlight(1, C_CUCKOO), t.highlight(4, C_CUCKOO))
            dots = VGroup(*[Dot(radius=0.07, color=C_BLOOM) for _ in range(7)]).arrange(RIGHT, buff=0.35)
            dots.next_to(bf, DOWN, buff=0.35)
            self.play(FadeIn(bf), LaggedStartMap(FadeIn, dots, scale=2, lag_ratio=0.15))

        # ---- fill up
        with self.say("op_6"):
            self.play(FadeOut(VGroup(cf, bf, dots)), *t.unhighlight(1, 4), run_time=0.4)
            names = ["owl", "ape", "dog", "bat", "fox", "hen"]
            lst = Text("insert " + ", ".join(names), font_size=28).move_to(UP * 2.55)
            self.play(FadeIn(lst))
            anims = []
            for nm in names:
                fp, i = ITEM[nm]
                c = chip(fp)
                chips[nm] = c
                t.place(c, i)
                anims.append(FadeIn(c, shift=DOWN * 0.4))
            self.play(LaggedStart(*anims, lag_ratio=0.2), run_time=1.8)

        # ---- emu: one kick
        with self.say("op_7"):
            self.play(FadeOut(lst), run_time=0.3)
            hdr = self.show_item("emu")
            self.play(FadeIn(hdr))
            self.play(t.highlight(1, C_FP), t.highlight(4, C_FP))
            emu = chip("E0").move_to(t.frames[1].get_top() + UP * 0.7)
            self.play(FadeIn(emu, shift=DOWN * 0.2))

        with self.say("op_8"):
            owl = self.kick(t, emu, 1, 1)

        with self.say("op_9"):
            to, calc, arr = self.relocate(t, owl, "2F", 1)
            self.play(t.move_anim(owl, to, path_arc=-PI / 2.5), FadeOut(calc), run_time=0.9)
            self.play(FadeOut(arr), owl[0].animate.set_stroke(FP_COLOR["2F"], 2), *t.unhighlight(1, 4),
                      FadeIn(check_mark(scale=0.7).next_to(t.frames[2], DOWN, buff=0.45)))

        # ---- yak: two kicks
        with self.say("op_10"):
            keep = {t, *chips.values(), emu, owl}
            self.play(*[FadeOut(m) for m in self.mobjects if m not in keep], run_time=0.3)
            hdr = self.show_item("yak")
            self.play(FadeIn(hdr))
            self.play(t.highlight(2, C_FP), t.highlight(4, C_FP))
            yak = chip("47").move_to(t.frames[4].get_top() + UP * 0.7)
            self.play(FadeIn(yak, shift=DOWN * 0.2))

        with self.say("op_11"):
            bat = self.kick(t, yak, 4, 1)
            to, calc, arr = self.relocate(t, bat, "88", 4)
            self.play(t.highlight(6, C_FP))
            hen = t.take(6, 1)
            self.play(FadeOut(calc), FadeOut(arr), t.move_anim(bat, 6, 1, path_arc=-PI / 2.5),
                      hen.animate.move_to(t.frames[6].get_top() + UP * 0.45), run_time=1.0)
            self.play(hen[0].animate.set_stroke(C_CUCKOO, 4), bat[0].animate.set_stroke(FP_COLOR["88"], 2),
                      run_time=0.3)

        with self.say("op_12"):
            to, calc, arr = self.relocate(t, hen, "19", 6)
            self.play(t.move_anim(hen, to, path_arc=-PI / 2.5), FadeOut(calc), run_time=0.9)
            self.play(FadeOut(arr), hen[0].animate.set_stroke(FP_COLOR["19"], 2), *t.unhighlight(2, 4, 6),
                      FadeIn(check_mark(scale=0.7).next_to(t.frames[7], DOWN, buff=0.45)))
            n2 = Text("2 kicks", font_size=26, color=C_CUCKOO).next_to(t, DOWN, buff=0.9)
            self.play(FadeIn(n2))

        with self.say("op_13"):
            keep = {t, *chips.values(), emu, owl, yak}
            self.play(*[FadeOut(m) for m in self.mobjects if m not in keep], run_time=0.3)
            lim = VGroup(Text("kicks:", font_size=30), Integer(0, font_size=36, color=C_CUCKOO),
                         Text("/ 500", font_size=30, color=C_DIM)).arrange(RIGHT, buff=0.2).move_to(UP * 2.55)
            lim[2].add_updater(lambda m: m.next_to(lim[1], RIGHT, buff=0.2))
            self.play(FadeIn(lim))
            self.play(ChangeDecimalToValue(lim[1], 500), run_time=1.5, rate_func=rush_into)
            full = pill("insert failed: filter is full", C_FP, font_size=28).next_to(t, DOWN, buff=0.5)
            self.play(lim[1].animate.set_color(C_FP), FadeIn(full, scale=1.2))

        # ---- delete
        with self.say("op_14"):
            self.play(FadeOut(lim), FadeOut(full), run_time=0.3)
            hdr = self.show_item("cat", "delete", C_FP)
            self.play(FadeIn(hdr))
            self.play(t.highlight(1, C_FP), t.highlight(4, C_FP))
            cat = chips["cat"]
            self.play(Indicate(cat, color=C_FP))
            t.take(1, t.find(1, cat))
            self.play(FadeOut(cat, shift=UP * 0.5))

        with self.say("op_15"):
            rest = [m for row in t.entries for m in row if m is not None]
            self.play(*t.unhighlight(1, 4), LaggedStart(*[Indicate(m, color=C_NO, scale_factor=1.15) for m in rest],
                                                         lag_ratio=0.1))

        # ---- false positives and false deletes
        with self.say("op_16"):
            self.play(FadeOut(hdr), run_time=0.3)
            eq = MathTex(r"\text{same } f", r"\ \text{ and }\ ", r"\text{same bucket}", font_size=40).move_to(UP * 2.55)
            eq[0].set_color(C_MAYBE)
            eq[2].set_color(C_MAYBE)
            self.play(Write(eq))

        with self.say("op_17"):
            self.play(FadeOut(eq), run_time=0.3)
            hdr = self.show_item("gnu", "lookup", C_MAYBE)
            self.play(FadeIn(hdr))
            self.play(t.highlight(4), t.highlight(6))
            dogc = chips["dog"]
            ring = SurroundingRectangle(dogc, color=C_FP, buff=0.05, stroke_width=5)
            owner = Text("belongs to dog!", font_size=22, color=C_FP).next_to(t.frames[4], DOWN, buff=0.55)
            ans = pill("probably yes  (false positive)", C_FP, font_size=26).next_to(t, DOWN, buff=1.0)
            self.play(Create(ring), FadeIn(owner))
            self.play(FadeIn(ans))

        with self.say("op_18"):
            self.play(FadeOut(VGroup(hdr, ans)), run_time=0.3)
            hdr = self.show_item("gnu", "delete", C_FP)
            self.play(FadeIn(hdr))
            t.take(4, t.find(4, dogc))
            self.play(FadeOut(dogc, shift=UP * 0.5), FadeOut(ring))

        with self.say("op_19"):
            self.play(FadeOut(VGroup(hdr, owner)), *t.unhighlight(4, 6), run_time=0.3)
            hdr = self.show_item("dog", "lookup", C_MAYBE)
            self.play(FadeIn(hdr))
            self.play(t.highlight(4, C_FP), t.highlight(6, C_FP))
            ans = pill("definitely not  (wrong: a false negative!)", C_FP, font_size=26).next_to(t, DOWN, buff=0.6)
            self.play(FadeIn(ans, scale=1.2))
        self.clear_all()


# ======================================================================
def log2inv(x):
    """x = log10(1/eps)  ->  log2(1/eps)."""
    return x * math.log2(10)


def bloom_bits(x):
    return 1.44 * log2inv(x)


def cf_bits(x, extra=3):
    return (log2inv(x) + extra) / 0.955


class S06Math(NarratedScene):
    def construct(self):
        self.section_title(5, "How accurate? How small?")

        with self.say("m_1"):
            q = Text("How often is a lookup wrong?", font_size=44).move_to(UP * 0.5)
            self.play(Write(q))

        with self.say("m_2"):
            self.play(q.animate.scale(0.6).to_edge(UP, buff=0.35))
            t = BucketTable(2, 4, cell_w=1.0, cell_h=0.48, gap=1.2, index_size=1).move_to(LEFT * 3.2 + DOWN * 0.2)
            t.remove(t.idx)
            fps = ["1D", "C4", "7B", "90", "E3", "2A", "58", "F1"]
            chips = [t.place(fp_label(fp, GREY_B, 22), k // 4, k % 4) for k, fp in enumerate(fps)]
            lab = VGroup(Text("bucket i₁", font_size=22, color=C_DIM).next_to(t.frames[0], DOWN, buff=0.15),
                         Text("bucket i₂", font_size=22, color=C_DIM).next_to(t.frames[1], DOWN, buff=0.15))
            f = fp_label("A7", C_MAYBE, 26).next_to(t, UP, buff=0.4)
            self.play(FadeIn(t), FadeIn(VGroup(*chips)), FadeIn(lab), FadeIn(f))
            self.play(LaggedStart(*[Indicate(c, color=C_MAYBE) for c in chips], lag_ratio=0.1))
            n2b = MathTex(r"2b", r"\text{ comparisons}", font_size=40).move_to(RIGHT * 3 + UP * 1.4)
            n2b[0].set_color(C_MAYBE)
            self.play(Write(n2b))

        with self.say("m_3"):
            p = MathTex(r"P(\text{one matches}) = \frac{1}{2^{f}}", font_size=44).next_to(n2b, DOWN, buff=0.6)
            fnote = Text("f = fingerprint bits", font_size=22, color=C_DIM).next_to(p, DOWN, buff=0.2)
            self.play(Write(p), FadeIn(fnote))

        with self.say("m_4"):
            eps = MathTex(r"\varepsilon \;\lesssim\; \frac{2b}{2^{f}}", font_size=60, color=C_MAYBE)
            eps.next_to(fnote, DOWN, buff=0.5)
            self.play(Write(eps))
            self.play(Circumscribe(eps, color=C_MAYBE))

        with self.say("m_5"):
            self.play(FadeOut(VGroup(t, *chips, lab, f, n2b, p, fnote)), eps.animate.move_to(UP * 1.8), run_time=0.6)
            rows = VGroup(
                MathTex(r"b=4,\ f=8:", r"\quad \tfrac{8}{256}", r"\approx 3\%", font_size=44),
                MathTex(r"b=4,\ f=12:", r"\quad \tfrac{8}{4096}", r"\approx 0.2\%", font_size=44),
            ).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(DOWN * 0.4)
            for r in rows:
                r[2].set_color(C_MAYBE)
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(FadeIn(rows[1], shift=UP * 0.2))

        with self.say("m_6"):
            self.play(FadeOut(rows), run_time=0.4)
            need = MathTex(r"f", r"\;\ge\;", r"\log_2\tfrac{1}{\varepsilon}", "+", r"\log_2(2b)", font_size=50)
            need.move_to(DOWN * 0.2)
            b4 = MathTex(r"b = 4:\quad f \ge \log_2\tfrac{1}{\varepsilon} + 3", font_size=44, color=C_CUCKOO)
            b4.next_to(need, DOWN, buff=0.6)
            self.play(Write(need))
            self.play(FadeIn(b4, shift=UP * 0.2))

        with self.say("m_7"):
            self.play(FadeOut(VGroup(eps, need)), b4.animate.move_to(UP * 2.3), run_time=0.6)
            bar_bg = Rectangle(width=8, height=0.7, stroke_color=C_DIM).move_to(UP * 0.6)
            fill = Rectangle(width=8 * 0.955, height=0.7, stroke_width=0, fill_color=C_NO, fill_opacity=0.8)
            fill.align_to(bar_bg, LEFT).align_to(bar_bg, UP)
            al = MathTex(r"\alpha \approx 95\%", font_size=40, color=C_NO).next_to(bar_bg, DOWN, buff=0.25)
            self.play(Create(bar_bg))
            self.play(GrowFromEdge(fill, LEFT), FadeIn(al))

        with self.say("m_8"):
            cost = MathTex(r"\text{bits per item} = \frac{\log_2(1/\varepsilon) + 3}{\alpha}", font_size=46, color=C_CUCKOO)
            cost.move_to(DOWN * 1.5)
            self.play(Write(cost))

        with self.say("m_9"):
            bloom = MathTex(r"\text{Bloom: } 1.44\,\log_2(1/\varepsilon)", font_size=44, color=C_BLOOM)
            self.play(FadeOut(VGroup(bar_bg, fill, al, b4)), cost.animate.scale(0.8).move_to(UP * 2.0), run_time=0.6)
            bloom.next_to(cost, DOWN, buff=0.5)
            self.play(Write(bloom))

        # ---- the plot
        with self.say("m_10"):
            self.play(FadeOut(VGroup(q, cost, bloom)), run_time=0.4)
            ax = Axes(x_range=[1, 5, 1], y_range=[0, 25, 5], x_length=9, y_length=4.6, tips=False,
                      axis_config={"color": C_DIM}).move_to(DOWN * 0.1 + LEFT * 0.3)
            xl = VGroup(*[Text(s, font_size=20, color=C_DIM).next_to(ax.c2p(x, 0), DOWN, buff=0.15)
                          for x, s in zip(range(1, 6), ["10%", "1%", "0.1%", "0.01%", "0.001%"])])
            yl = VGroup(*[Text(str(v), font_size=20, color=C_DIM).next_to(ax.c2p(1, v), LEFT, buff=0.15)
                          for v in (0, 10, 20)])
            xt = Text("false positive rate ε  (lower is better →)", font_size=22, color=C_DIM).next_to(xl, DOWN, buff=0.15)
            yt = Text("bits per item", font_size=22, color=C_DIM).rotate(PI / 2).next_to(yl, LEFT, buff=0.2)
            cb = ax.plot(bloom_bits, x_range=[1, 5], color=C_BLOOM, stroke_width=5)
            cc = ax.plot(cf_bits, x_range=[1, 5], color=C_CUCKOO, stroke_width=5)
            lb = Text("Bloom", font_size=24, color=C_BLOOM).next_to(ax.c2p(5, bloom_bits(5)), RIGHT, buff=0.1)
            lc = Text("cuckoo", font_size=24, color=C_CUCKOO).next_to(ax.c2p(5, cf_bits(5)), RIGHT, buff=0.1)
            self.play(Create(ax), FadeIn(xl), FadeIn(yl), FadeIn(xt), FadeIn(yt))
            self.play(Create(cb), FadeIn(lb), run_time=1.2)
            self.play(Create(cc), FadeIn(lc), run_time=1.2)

        with self.say("m_11"):
            x0 = math.log10(1 / 0.0039)
            d0 = Dot(ax.c2p(x0, bloom_bits(x0)), color=WHITE, radius=0.08)
            t0 = Text("≈0.4%", font_size=22).next_to(d0, UL, buff=0.1)
            self.play(FadeIn(d0, scale=2), FadeIn(t0))
            cs = ax.plot(lambda x: cf_bits(x, 2), x_range=[1, 5], color=C_NO, stroke_width=4)
            cs = DashedVMobject(cs, num_dashes=40)
            ls = Text("semi-sorted", font_size=22, color=C_NO).next_to(ax.c2p(5, cf_bits(5, 2)), DR, buff=0.05)
            x1 = math.log10(1 / 0.025)
            d1 = Dot(ax.c2p(x1, bloom_bits(x1)), color=C_NO, radius=0.08)
            t1 = Text("≈2.5%", font_size=22, color=C_NO).next_to(d1, DR, buff=0.1)
            self.play(Create(cs), FadeIn(ls), run_time=1.2)
            self.play(FadeIn(d1, scale=2), FadeIn(t1))

        with self.say("m_12"):
            vl = DashedLine(ax.c2p(3, 0), ax.c2p(3, 16), color=C_DIM)
            dots = VGroup(*[Dot(ax.c2p(3, y), radius=0.06, color=c) for y, c in
                            ((bloom_bits(3), C_BLOOM), (cf_bits(3), C_CUCKOO), (cf_bits(3, 2), C_NO))])
            vals = VGroup(Text("at ε = 0.1%, bits per item:", font_size=22, color=C_DIM),
                          Text("Bloom         14.4", font_size=24, color=C_BLOOM),
                          Text("cuckoo        13.6", font_size=24, color=C_CUCKOO),
                          Text("semi-sorted  12.5", font_size=24, color=C_NO)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            vbg = SurroundingRectangle(vals, color=C_DIM, buff=0.2, fill_color=BG, fill_opacity=0.9)
            VGroup(vbg, vals).move_to(ax.c2p(4.35, 5.0))
            self.play(Create(vl), FadeIn(dots))
            self.play(FadeIn(vbg), LaggedStart(*[FadeIn(v) for v in vals], lag_ratio=0.3))

        with self.say("m_13"):
            box = VGroup(Text("lookup cost at 0.1%", font_size=24, color=C_DIM),
                         Text("Bloom: ~10 hash probes", font_size=26, color=C_BLOOM),
                         Text("cuckoo: 2 buckets", font_size=26, color=C_CUCKOO)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            bg = SurroundingRectangle(box, color=C_DIM, buff=0.2, fill_color=BG, fill_opacity=0.9)
            card = VGroup(bg, box).move_to(ax.c2p(2.25, 20.5))
            self.play(FadeIn(card, shift=DOWN * 0.2))
        self.clear_all()


# ======================================================================
class S07ProsCons(NarratedScene):
    def construct(self):
        self.section_title(6, "Pros and cons")
        pros = ["Deletes without counters", "Smaller at low error rates", "Two-bucket lookups",
                "Just one hash of the item"]
        cons = ["Inserts can fail", "Fixed capacity", "Delete only what you inserted",
                "Limited duplicates (2b)", "Cannot merge with OR"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, font_size=26) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        crow = VGroup(*[bullet_row(t, False, font_size=26) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        pcol.move_to(UP * 0.35).align_to(LEFT * 6.4, LEFT)
        ccol.move_to(UP * 0.35).align_to(RIGHT * 0.6, LEFT)
        pcol.align_to(ccol, UP)
        divider = Line(UP * 2.9, DOWN * 2.4, color=C_DIM, stroke_width=2).move_to(RIGHT * 0.2 + UP * 0.25)

        with self.say("pc_1"):
            self.play(FadeIn(ph, shift=DOWN * 0.2), FadeIn(ch, shift=DOWN * 0.2), Create(divider))

        for i in range(4):
            with self.say(f"pc_{i + 2}"):
                self.play(FadeIn(prow[i], shift=RIGHT * 0.3))
                self.play(Indicate(prow[i][1], color=C_NO, scale_factor=1.05))

        with self.say("pc_6"):
            self.play(Indicate(ch, color=C_FP))

        for i in range(5):
            with self.say(f"pc_{i + 7}"):
                self.play(FadeIn(crow[i], shift=RIGHT * 0.3))
                self.play(Indicate(crow[i][1], color=C_FP, scale_factor=1.05))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S08Uses(NarratedScene):
    def card(self, title, color, icon):
        box = RoundedRectangle(corner_radius=0.2, width=4.1, height=2.5, stroke_color=color,
                               fill_color=color, fill_opacity=0.1)
        ttl = Text(title, font_size=26, weight=BOLD, color=color).move_to(box.get_top() + DOWN * 0.35)
        icon.scale(1.25).move_to(box.get_center() + DOWN * 0.3)
        return VGroup(box, ttl, icon)

    def plus_minus(self, color):
        """Little 'items come and go' motif: + chip and − chip."""
        return VGroup(pill("+ add", C_NO, font_size=20), pill("− delete", C_FP, font_size=20)).arrange(RIGHT, buff=0.25)

    def construct(self):
        self.section_title(7, "Where cuckoo filters shine")

        with self.say("u_1"):
            t = BucketTable(6, 2, cell_w=0.9, cell_h=0.5).move_to(DOWN * 0.2)
            self.play(FadeIn(t))
            names = ["A7", "3C", "5E", "19", "C1", "88"]
            cs = [chip(n, 22) for n in names]
            for c, (i, s) in zip(cs, [(0, 0), (1, 0), (2, 1), (3, 0), (4, 0), (5, 1)]):
                t.place(c, i, s)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.4) for c in cs[:4]], lag_ratio=0.2))
            self.play(FadeOut(cs[1], shift=UP * 0.4), FadeIn(cs[4], shift=DOWN * 0.4))
            self.play(FadeOut(cs[3], shift=UP * 0.4), FadeIn(cs[5], shift=DOWN * 0.4))
            churn = Text("items come and go", font_size=30, color=C_CUCKOO).next_to(t, UP, buff=0.5)
            self.play(FadeIn(churn))

        cards = [
            self.card("Caches & CDNs", C_FILTER,
                      VGroup(database_icon(BLUE_D, None, 0.5), Arrow(LEFT * 0.4, RIGHT * 0.4, color=C_DIM),
                             filter_icon(C_CUCKOO, 0.6, None)).arrange(RIGHT, buff=0.15)),
            self.card("Databases", BLUE_C,
                      VGroup(filter_icon(C_CUCKOO, 0.6, None), Arrow(LEFT * 0.4, RIGHT * 0.4, color=C_DIM),
                             database_icon(BLUE_D, None, 0.5)).arrange(RIGHT, buff=0.15)),
            self.card("Networking", PURPLE_B,
                      VGroup(*[Text(ip, font=MONO, font_size=18) for ip in
                               ("+ 10.0.4.17", "− 192.168.1.9", "+ 172.16.0.3")]).arrange(DOWN, aligned_edge=LEFT, buff=0.08)),
            self.card("Revoked tokens", GOLD_C,
                      VGroup(pill("token 7f3a…", GOLD_C, font_size=20),
                             Text("expires → delete", font_size=18, color=C_DIM)).arrange(DOWN, buff=0.15)),
            self.card("Dedup & storage", GREEN_C,
                      VGroup(*[file_icon(GREEN_D, None, 0.45) for _ in range(4)]).arrange(RIGHT, buff=0.12)),
            self.card("Off the shelf", RED_C,
                      Text("CF.ADD  CF.EXISTS\nCF.DEL", font=MONO, font_size=20, line_spacing=1.2)),
        ]
        grid = VGroup(*cards).arrange_in_grid(rows=2, cols=3, buff=(0.35, 0.35)).move_to(UP * 0.25)

        for k, key in enumerate(["u_2", "u_3", "u_4", "u_5", "u_6"]):
            with self.say(key):
                if k == 0:
                    self.play(FadeOut(VGroup(t, churn, *[c for c in cs if c in self.mobjects])), run_time=0.4)
                self.play(FadeIn(cards[k], shift=UP * 0.2))
                self.play(Indicate(cards[k][2], color=cards[k][0].get_stroke_color(), scale_factor=1.1))

        with self.say("u_7"):
            self.play(FadeIn(cards[5], shift=UP * 0.2))
            self.play(FadeOut(grid), run_time=0.5)
            term = RoundedRectangle(corner_radius=0.15, width=8.4, height=3.9, stroke_color=C_DIM,
                                    fill_color="#05080f", fill_opacity=1).move_to(UP * 0.2)
            lines = [("> CF.ADD revoked 7f3a", "(integer) 1"), ("> CF.EXISTS revoked 7f3a", "(integer) 1"),
                     ("> CF.DEL revoked 7f3a", "(integer) 1"), ("> CF.EXISTS revoked 7f3a", "(integer) 0")]
            txt = VGroup()
            for cmd, res in lines:
                txt.add(Text(cmd, font=MONO, font_size=22, color=WHITE),
                        Text(res, font=MONO, font_size=22, color=C_NO if res.endswith("1") else C_FP))
            txt.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(term)
            self.play(FadeIn(term))
            for k in range(0, len(txt), 2):
                self.play(AddTextLetterByLetter(txt[k], run_time=0.6), FadeIn(txt[k + 1]))
        self.clear_all()


# ======================================================================
class S09NotUse(NarratedScene):
    def construct(self):
        self.section_title(8, "When not to use one")
        items = [
            ("Unbounded growth", "a full filter rejects inserts"),
            ("Untrusted deletes", "can cause false negatives"),
            ("Many duplicates", "only 2b copies fit"),
            ("Loose error rate, tight memory", "Bloom is smaller above ~2–3%"),
            ("Static sets", "xor / binary fuse filters"),
            ("Merging many filters", "Bloom merges with OR"),
        ]
        rows = VGroup(*[
            VGroup(cross_mark(scale=0.7), Text(a, font_size=28), Text("→ " + b, font_size=24, color=C_DIM))
            .arrange(RIGHT, buff=0.3) for a, b in items
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(DOWN * 0.1)
        col_x = max(r[1].get_right()[0] for r in rows) + 0.4
        for r in rows:
            r[2].move_to(r[1], coor_mask=[0, 1, 0]).align_to([col_x, 0, 0], LEFT)
        rows.move_to(DOWN * 0.1)

        with self.say("n_1"):
            q = Text("The wrong tool when…", font_size=40, color=C_FP).to_edge(UP, buff=0.45)
            self.play(Write(q))
        for i in range(6):
            with self.say(f"n_{i + 2}"):
                self.play(FadeIn(rows[i][:2], shift=RIGHT * 0.3))
                self.play(FadeIn(rows[i][2]))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S10Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_CUCKOO)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))

        t = BucketTable(NB, 2, cell_w=0.85, cell_h=0.46, gap=0.18).move_to(UP * 1.2)
        with self.say("s_2"):
            cs = [chip(fp, 20) for fp in ("E0", "2F", "C1", "47", "88", "5E", "19")]
            for c, (i, s) in zip(cs, [(1, 0), (2, 1), (2, 0), (4, 1), (6, 1), (6, 0), (7, 0)]):
                t.place(c, i, s)
            who = Text("Fan, Andersen, Kaminsky, Mitzenmacher · 2014", font_size=24, color=C_DIM).next_to(t, DOWN, buff=0.4)
            self.play(FadeIn(t), LaggedStart(*[FadeIn(c) for c in cs], lag_ratio=0.1), FadeIn(who))

        with self.say("s_3"):
            f = MathTex(r"i_2 = i_1 \oplus \mathrm{hash}(f)", font_size=44, color=C_CUCKOO).move_to(DOWN * 1.6)
            a = hop_arrow(t, 1, 4, C_CUCKOO)
            self.play(Write(f), Create(a))

        with self.say("s_4"):
            b = hop_arrow(t, 4, 6, C_CUCKOO)
            self.play(Create(b), Indicate(cs[3]), Indicate(cs[4]))
            self.play(t.highlight(1), t.highlight(4))

        rows = VGroup(bullet_row("deletes, compact at low error rates", True, 28),
                      bullet_row("fixed capacity, inserts can fail, careful deletes", False, 28))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(DOWN * 1.6)
        with self.say("s_5"):
            self.play(FadeOut(VGroup(f, a, b, who)), run_time=0.4)
            self.play(FadeIn(rows[0], shift=RIGHT * 0.3))

        with self.say("s_6"):
            self.play(FadeIn(rows[1], shift=RIGHT * 0.3))

        with self.say("s_7"):
            self.clear_all(0.4)
            l = VGroup(pill("set changes + accuracy matters", C_CUCKOO, font_size=30),
                       Text("→ cuckoo filter", font_size=34, color=C_CUCKOO)).arrange(RIGHT, buff=0.4)
            r = VGroup(pill("otherwise", C_BLOOM, font_size=30),
                       Text("→ Bloom filter may be fine", font_size=34, color=C_BLOOM)).arrange(RIGHT, buff=0.4)
            VGroup(l, r).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to(UP * 0.4)
            self.play(FadeIn(l, shift=UP * 0.2))
            self.play(FadeIn(r, shift=UP * 0.2))

        with self.say("s_8"):
            self.clear_all(0.4)
            thanks = Text("Thanks for watching!", font_size=56, weight=BOLD)
            self.play(Write(thanks))
        self.wait(1)
        self.clear_all()
