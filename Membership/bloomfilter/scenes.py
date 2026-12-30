"""Bloom filters: history, how they work, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import hashlib
import math
import random

from manim import *

from common import *

# Hash positions used throughout (m = 20, k = 3). "cat" follows the
# double-hashing example: h1 = 3, h2 = 6  ->  3, 9, 15.
M = 20
ITEMS = {"cat": [3, 9, 15], "dog": [9, 1, 14], "fox": [6, 15, 18],
         "owl": [3, 11, 18], "bee": [1, 6, 15]}
C_TEX_M, C_TEX_N, C_TEX_K = BLUE_B, GREEN_B, ORANGE
TEX_COLORS = {"m": C_TEX_M, "n": C_TEX_N, "k": C_TEX_K}


def tex(s, font_size=44, **kw):
    """MathTex; parts isolated as {{m}}, {{n}} or {{k}} get their standard colour."""
    t = MathTex(s, font_size=font_size, **kw)
    for part in t.submobjects:
        c = TEX_COLORS.get(part.tex_string.strip())
        if c:
            part.set_color(c)
    return t


def fp_rate(k, n, m):
    return (1 - math.exp(-k * n / m)) ** k


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Bloom Filters", font_size=80, weight=BOLD)
        sub = Text("How they work, and when to use them", font_size=32, color=C_DIM)
        sub.next_to(title, DOWN, buff=0.4)
        bits = BitArray(16, cell=0.45, font_size=20, show_index=False).next_to(sub, DOWN, buff=0.6)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(FadeIn(bits))
        self.play(*bits.set_anims([1, 4, 6, 9, 11, 14]), run_time=0.8)
        self.wait(1.5)
        self.play(FadeOut(VGroup(title, sub, bits)))

        with self.say("intro_1"):
            q = pill("x", C_ITEM, font_size=40).move_to(LEFT * 4.5 + UP * 0.3)
            f = filter_icon(scale=1.5).move_to(UP * 0.3)
            ask = Text("is x in the set?", font_size=30, color=C_MAYBE).next_to(f, UP, buff=0.5)
            a0 = Arrow(q.get_right(), f[0].get_left(), color=WHITE)
            self.play(FadeIn(q), FadeIn(f))
            self.play(GrowArrow(a0), Write(ask))

        with self.say("intro_2"):
            no = pill("definitely not", C_NO, font_size=30).move_to(RIGHT * 4.3 + UP * 1.4)
            may = pill("probably yes", C_MAYBE, font_size=30).move_to(RIGHT * 4.3 + DOWN * 0.8)
            a1 = Arrow(f[0].get_right(), no.get_left(), color=C_NO)
            a2 = Arrow(f[0].get_right(), may.get_left(), color=C_MAYBE)
            self.play(GrowArrow(a1), FadeIn(no, shift=RIGHT * 0.2))
            self.play(GrowArrow(a2), FadeIn(may, shift=RIGHT * 0.2))

        with self.say("intro_3"):
            self.clear_all(0.4)
            t = Text("The Bloom filter", font_size=64, weight=BOLD, color=C_FILTER).move_to(UP * 1.0)
            yr = Text("since 1970", font_size=30, color=C_DIM).next_to(t, DOWN, buff=0.3)
            bits = BitArray(16, cell=0.5, font_size=22, show_index=False).next_to(yr, DOWN, buff=0.6)
            self.play(Write(t), FadeIn(yr))
            self.play(FadeIn(bits))
            self.play(*bits.set_anims([0, 3, 5, 8, 12, 13]), run_time=0.8)

        with self.say("intro_4"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "The math of its errors",
                      "Pros, cons and variants", "Where to use it, and where not to"]
            rows = VGroup(*[
                VGroup(Text(f"{i + 1}", font_size=28, color=C_FILTER, weight=BOLD),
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
            year = Text("1970", font_size=96, weight=BOLD, color=C_FILTER).move_to(UP * 1.2)
            who = person_icon(C_DIM, scale=1.3).move_to(LEFT * 1.8 + DOWN * 1.0)
            name = Text("Burton Howard Bloom", font_size=36).next_to(who, RIGHT, buff=0.5)
            self.play(FadeIn(year, scale=1.3))
            self.play(FadeIn(who), Write(name))

        with self.say("hist_2"):
            self.play(FadeOut(who), FadeOut(name), year.animate.scale(0.5).to_corner(UL, buff=0.5), run_time=0.6)
            page = Rectangle(width=6.4, height=4.6, stroke_color=C_DIM, fill_color=WHITE, fill_opacity=0.06)
            page.move_to(DOWN * 0.1)
            ttl = Text("Space/Time Trade-offs in Hash Coding\nwith Allowable Errors", font_size=30,
                       weight=BOLD, line_spacing=1.1).move_to(page.get_top() + DOWN * 0.9)
            by = Text("Burton H. Bloom", font_size=22, color=C_DIM).next_to(ttl, DOWN, buff=0.3)
            jour = Text("Communications of the ACM · July 1970", font_size=20, color=C_DIM).next_to(by, DOWN, buff=0.12)
            lines = VGroup(*[Line(LEFT * 2.6, RIGHT * (2.6 - (i % 3) * 0.6), stroke_color=C_DIM, stroke_width=2)
                             for i in range(6)]).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
            lines.next_to(jour, DOWN, buff=0.35)
            self.play(FadeIn(page), Write(ttl), run_time=1.5)
            self.play(FadeIn(by), FadeIn(jour), Create(lines))

        with self.say("hist_3"):
            hl = ttl[-15:]  # "AllowableErrors" (spaces are not glyphs)
            box = SurroundingRectangle(hl, color=C_MAYBE, buff=0.08)
            self.play(Create(box), hl.animate.set_color(C_MAYBE))
            bold = Text("a program that may be wrong?!", font_size=28, color=C_MAYBE).next_to(page, RIGHT, buff=-1.2)
            bold.next_to(page, DOWN, buff=0.2)
            self.play(FadeIn(bold, shift=UP * 0.2))

        with self.say("hist_4"):
            self.play(FadeOut(VGroup(page, ttl, by, jour, lines, box, bold)), run_time=0.5)
            book = RoundedRectangle(corner_radius=0.1, width=2.2, height=2.8, stroke_color=C_ITEM,
                                    fill_color=C_ITEM, fill_opacity=0.2).move_to(LEFT * 4 + DOWN * 0.1)
            spine = Line(book.get_corner(UL) + RIGHT * 0.25, book.get_corner(DL) + RIGHT * 0.25, color=C_ITEM)
            bl = Text("500,000\nwords", font_size=26, line_spacing=1).move_to(book).shift(RIGHT * 0.12)
            self.play(FadeIn(VGroup(book, spine, bl)))
            ex = VGroup(*[Text(w, font=MONO, font_size=30) for w in
                          ("hy-phen-ate", "com-put-er", "fil-ter", "al-go-rithm")])
            ex.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(RIGHT * 1.5 + DOWN * 0.1)
            self.play(LaggedStartMap(FadeIn, ex, shift=RIGHT * 0.2, lag_ratio=0.3))

        with self.say("hist_5"):
            self.play(FadeOut(ex), run_time=0.4)
            bar_w = 8.0
            easy = Rectangle(width=bar_w * 0.9, height=0.8, stroke_width=0, fill_color=C_NO, fill_opacity=0.8)
            hard = Rectangle(width=bar_w * 0.1, height=0.8, stroke_width=0, fill_color=C_FP, fill_opacity=0.9)
            bar = VGroup(easy, hard).arrange(RIGHT, buff=0).move_to(RIGHT * 1.6 + UP * 1.0)
            el = Text("90%: simple rules", font_size=26, color=C_NO).next_to(easy, UP, buff=0.15)
            self.play(GrowFromEdge(easy, LEFT), FadeIn(el))

        with self.say("hist_6"):
            self.play(GrowFromEdge(hard, LEFT))
            hl = Text("10%: exceptions", font_size=26, color=C_FP).next_to(hard, DOWN, buff=0.2).align_to(hard, RIGHT)
            disk = database_icon(BLUE_D, "dictionary on disk", scale=0.9).move_to(RIGHT * 4.2 + DOWN * 1.9)
            a = Arrow(hl.get_bottom(), disk.get_left() + UP * 0.3, color=C_FP)
            slow = Text("slow", font_size=24, color=C_FP).next_to(a, LEFT, buff=0.1)
            self.play(FadeIn(hl))
            self.play(GrowArrow(a), FadeIn(disk), FadeIn(slow))

        with self.say("hist_7"):
            self.clear_all(0.4)
            ram = Rectangle(width=1.8, height=1.2, stroke_color=C_NO).move_to(LEFT * 3.5 + UP * 0.2)
            ram_l = Text("memory (1970)", font_size=24, color=C_NO).next_to(ram, DOWN, buff=1.7)
            lst = VGroup(*[Text(w, font=MONO, font_size=20) for w in
                           ("anomaly", "bivouac", "catastrophe", "democracy", "epitome", "…",
                            "photograph", "rhythm", "synonym", "xylophone")])
            lst.arrange(DOWN, aligned_edge=LEFT, buff=0.06)
            lst_box = SurroundingRectangle(lst, color=C_FP, buff=0.15)
            words = VGroup(lst_box, lst).move_to(RIGHT * 2.5 + UP * 0.1)
            wl = Text("50,000 exceptions", font_size=24, color=C_FP).next_to(lst_box, UP, buff=0.15)
            self.play(Create(ram), FadeIn(ram_l), FadeIn(words), FadeIn(wl))
            self.play(VGroup(words, wl).animate.shift(ram.get_center() - words.get_center()), run_time=1)
            self.play(Wiggle(words), FadeIn(cross_mark(scale=1.6).move_to(ram)))

        with self.say("hist_8"):
            self.clear_all(0.4)
            bits = BitArray(16, cell=0.5, font_size=22, show_index=False).move_to(UP * 0.4)
            box = SurroundingRectangle(bits, color=C_NO, buff=0.25)
            lbl = Text("memory: a few bits per exception", font_size=26, color=C_NO).next_to(box, UP, buff=0.15)
            self.play(FadeIn(bits), Create(box), FadeIn(lbl))
            self.play(*bits.set_anims([0, 2, 5, 7, 9, 12, 14]), run_time=1)

        with self.say("hist_9"):
            grp = VGroup(bits, box, lbl)
            self.play(grp.animate.scale(0.55).move_to(LEFT * 1.0 + UP * 0.2), run_time=0.6)
            src = Text("word", font_size=26).move_to(LEFT * 5.5 + UP * 0.2)
            rules = pill("use the rules", C_NO, font_size=26).move_to(RIGHT * 4.3 + UP * 1.8)
            disk = database_icon(BLUE_D, "disk", scale=0.7).move_to(RIGHT * 4.3 + DOWN * 1.4)
            a0 = Arrow(src.get_right(), box.get_left(), color=C_DIM)
            a1 = Arrow(box.get_right(), rules.get_left(), color=C_NO)
            a2 = Arrow(box.get_right(), disk[1].get_left(), color=C_MAYBE)
            l1 = Text("not an exception", font_size=20, color=C_NO).next_to(a1.get_center(), UL, buff=0.05)
            l2 = Text("maybe", font_size=20, color=C_MAYBE).next_to(a2.get_center(), DL, buff=0.05)
            self.play(FadeIn(src), GrowArrow(a0))
            self.play(GrowArrow(a1), FadeIn(rules), FadeIn(l1), GrowArrow(a2), FadeIn(disk), FadeIn(l2))
            dots = VGroup(*[Dot(radius=0.08, color=WHITE).move_to(src) for _ in range(10)])
            self.add(dots)
            anims = [travel(d, [src.get_center(), box.get_center(),
                                (disk[1].get_center() if i == 6 else rules.get_left() + LEFT * 0.35 + DOWN * 0.05 * (i % 3))],
                            C_MAYBE if i == 6 else C_NO, run_time=1.2) for i, d in enumerate(dots)]
            self.play(LaggedStart(*anims, lag_ratio=0.2))

        # ---- timeline
        with self.say("hist_10"):
            self.clear_all(0.4)
            line = NumberLine(x_range=[1970, 2020, 10], length=11.5, include_numbers=False, color=C_DIM)
            line.move_to(DOWN * 0.3)
            yrs = VGroup(*[Text(str(y), font_size=22, color=C_DIM).next_to(line.n2p(y), DOWN, buff=0.2)
                           for y in range(1970, 2021, 10)])
            self.play(Create(line), FadeIn(yrs))

            def event(year, text, up=True, color=C_FILTER):
                d = Dot(line.n2p(year), color=color, radius=0.1)
                t = Text(text, font_size=21, color=color, line_spacing=1)
                t.next_to(d, UP if up else DOWN, buff=0.75 if up else 0.8)
                start = d.get_center() + (ORIGIN if up else DOWN * 0.5)  # skip the year labels
                c = Line(start, t.get_bottom() if up else t.get_top(), color=color, stroke_width=2)
                return VGroup(d, c, t)

            e1 = event(1970, "Bloom's paper")
            e2 = event(1980, "spell checkers", up=False, color=C_ITEM)
            e3 = event(1990, "databases", color=C_ITEM)
            for e in (e1, e2, e3):
                self.play(FadeIn(e, shift=UP * 0.1), run_time=0.7)

        with self.say("hist_11"):
            e4 = event(2000, "web caches", up=False, color=C_MAYBE)
            e5 = event(2002, "Broder &\nMitzenmacher\nsurvey", color=C_MAYBE)
            e6 = event(2008, "Bigtable,\nChrome", up=False, color=C_MAYBE)
            e7 = event(2013, "Bitcoin,\nbig data", color=C_MAYBE)
            web = Text("the internet era", font_size=26, color=C_MAYBE).move_to(RIGHT * 3.3 + UP * 2.9)
            self.play(FadeIn(web))
            for e in (e4, e5, e6, e7):
                self.play(FadeIn(e, shift=UP * 0.1), run_time=0.6)
            self.play(Indicate(e5[2], color=C_MAYBE))

        # ---- the Bloom filter principle
        with self.say("hist_12"):
            self.clear_all(0.4)
            ttl = Text("The Bloom filter principle", font_size=44, weight=BOLD, color=C_FILTER).move_to(UP * 2.2)
            self.play(Write(ttl))

        with self.say("hist_13"):
            q1 = Text("“Wherever a list or set is used,\nand space is at a premium,\nconsider using a Bloom filter", font_size=34,
                      line_spacing=1.2, t2c={"space is at a premium": C_NO}).next_to(ttl, DOWN, buff=0.5)
            self.play(Write(q1), run_time=3)

        with self.say("hist_14"):
            q2 = Text("if the effect of false positives can be mitigated.”", font_size=34,
                      t2c={"false positives": C_FP}).next_to(q1, DOWN, buff=0.3)
            cite = Text("— Broder & Mitzenmacher, 2002", font_size=24, color=C_DIM).next_to(q2, DOWN, buff=0.4)
            cite.align_to(q2, RIGHT)
            self.play(Write(q2), run_time=1.5)
            self.play(FadeIn(cite))
        self.clear_all()


# ======================================================================
class S03Structure(NarratedScene):
    WORD_Y = 2.75
    BOX_Y = 1.45
    BOX_X = (-3.0, 0.0, 3.0)

    def hash_item(self, name, color, positions):
        """Show `name` flowing through h1..h3, producing positions. Returns mobjects to clean up."""
        word = pill(name, color, font_size=30).move_to(UP * self.WORD_Y)
        feed = VGroup(*[Arrow(word.get_bottom(), b.get_top(), buff=0.08, color=color, stroke_width=3,
                              max_tip_length_to_length_ratio=0.15) for b in self.hboxes])
        outs = VGroup(*[Text(str(p), font_size=28, color=color, weight=BOLD).next_to(b, RIGHT, buff=0.15)
                        for p, b in zip(positions, self.hboxes)])
        self.play(FadeIn(word, shift=DOWN * 0.2), run_time=0.4)
        self.play(LaggedStart(*[GrowArrow(a_) for a_ in feed], lag_ratio=0.15), run_time=0.6)
        self.play(LaggedStartMap(FadeIn, outs, scale=1.5, lag_ratio=0.2), run_time=0.6)
        return word, feed, outs

    def to_bits(self, positions, color):
        return VGroup(*[Arrow(b.get_bottom(), self.bits[p].get_top(), buff=0.06, color=color, stroke_width=3,
                              max_tip_length_to_length_ratio=0.08) for p, b in zip(positions, self.hboxes)])

    def insert(self, name):
        pos = ITEMS[name]
        word, feed, outs = self.hash_item(name, C_ITEM, pos)
        arrows = self.to_bits(pos, C_ITEM)
        self.play(LaggedStart(*[GrowArrow(a_) for a_ in arrows], lag_ratio=0.15), run_time=0.7)
        self.play(*self.bits.set_anims(pos), run_time=0.6)
        tag = Text(name, font_size=24, color=C_ITEM).next_to(self.inserted, RIGHT, buff=0.3)
        self.play(FadeOut(VGroup(feed, outs, arrows)), ReplacementTransform(word, tag), run_time=0.6)
        self.inserted.add(tag)

    def query(self, name):
        pos = ITEMS[name]
        word, feed, outs = self.hash_item(name + " ?", C_MAYBE, pos)
        arrows = self.to_bits(pos, C_MAYBE)
        self.play(LaggedStart(*[GrowArrow(a_) for a_ in arrows], lag_ratio=0.15), run_time=0.7)
        boxes = VGroup(*[SurroundingRectangle(self.bits[p], buff=0.02, stroke_width=6,
                                              color=C_MAYBE if self.bits.values[p] else C_NO) for p in pos])
        self.play(Create(boxes), run_time=0.5)
        return VGroup(word, feed, outs, arrows, boxes)

    def construct(self):
        self.section_title(2, "How it works")
        hdr = self.header("Building a Bloom filter")

        with self.say("bf_1"):
            ing = VGroup(pill("m bits", C_ITEM, font_size=34), Text("+", font_size=40),
                         pill("k hash functions", C_FILTER, font_size=34)).arrange(RIGHT, buff=0.4)
            self.play(FadeIn(hdr), LaggedStartMap(FadeIn, ing, lag_ratio=0.3))

        with self.say("bf_2"):
            self.play(FadeOut(ing), run_time=0.4)
            self.bits = BitArray(M, cell=0.6, font_size=26).move_to(DOWN * 0.5)
            brace = Brace(self.bits.cells, DOWN, color=C_DIM, buff=0.35)
            bl = Text("m = 20 bits", font_size=26, color=C_ITEM).next_to(brace, DOWN, buff=0.1)
            self.play(LaggedStartMap(FadeIn, self.bits.cells, lag_ratio=0.04), FadeIn(self.bits.idx), run_time=1.2)
            self.play(GrowFromCenter(brace), FadeIn(bl))

        with self.say("bf_3"):
            self.play(FadeOut(brace), FadeOut(bl), run_time=0.3)
            self.hboxes = VGroup(*[labeled_box(f"h{i + 1}", None, C_FILTER, width=1.2, height=0.7, font_size=28)
                                   .move_to([x, self.BOX_Y, 0]) for i, x in enumerate(self.BOX_X)])
            kl = Text("k = 3", font_size=28, color=C_FILTER).next_to(self.hboxes, RIGHT, buff=1.2)
            self.play(LaggedStartMap(FadeIn, self.hboxes, shift=DOWN * 0.2, lag_ratio=0.2), FadeIn(kl))

        with self.say("bf_4"):
            word, feed, outs = self.hash_item("any item", C_DIM, [12, 4, 17])
            rng = Text("0 … m−1", font_size=26, color=C_DIM).move_to(RIGHT * 4.6 + UP * self.WORD_Y)
            arrows = self.to_bits([12, 4, 17], C_DIM)
            self.play(LaggedStart(*[GrowArrow(a_) for a_ in arrows], lag_ratio=0.15), FadeIn(rng))
            self.play(*[Indicate(self.bits[p], color=C_FILTER) for p in (12, 4, 17)])
            self.play(FadeOut(VGroup(word, feed, outs, arrows, rng)), run_time=0.4)

        with self.say("bf_5"):
            g1 = self.hash_item("cat", C_ITEM, ITEMS["cat"])
            self.play(FadeOut(VGroup(*g1)), run_time=0.4)
            g2 = self.hash_item("cat", C_ITEM, ITEMS["cat"])
            same = Text("same item → same positions, every time", font_size=24, color=C_FILTER)
            same.move_to(RIGHT * 4.3 + UP * self.WORD_Y).scale_to_fit_width(4.2)
            self.play(FadeIn(same))
            self.play(FadeOut(VGroup(*g2, same)), run_time=0.4)

        self.inserted = VGroup(Text("inserted:", font_size=24, color=C_DIM)).move_to(LEFT * 5.2 + DOWN * 2.05)
        with self.say("bf_6"):
            self.play(FadeIn(self.inserted), run_time=0.3)
            self.insert("cat")

        with self.say("bf_7"):
            self.insert("dog")
            self.play(Indicate(self.bits[9], color=C_MAYBE, scale_factor=1.3))

        with self.say("bf_8"):
            self.insert("fox")

        with self.say("bf_9"):
            only = Text("stored: just these 20 bits", font_size=26, color=C_FILTER).move_to(RIGHT * 2.5 + DOWN * 2.05)
            self.play(Circumscribe(self.bits.cells, color=C_FILTER, run_time=1.5), FadeIn(only))
            self.play(self.inserted[1:].animate.set_opacity(0.4))

        res_pos = RIGHT * 4.6 + UP * self.WORD_Y

        with self.say("bf_10"):
            self.play(FadeOut(only), run_time=0.3)
            note = Text("query: same hashes → are all k bits 1?", font_size=26, color=C_MAYBE)
            note.move_to(RIGHT * 2.5 + DOWN * 2.05)
            self.play(Write(note))

        with self.say("bf_11"):
            g = self.query("dog")
            res = pill("probably yes", C_MAYBE, font_size=26).move_to(res_pos)
            self.play(FadeIn(res, shift=LEFT * 0.2))
            self.wait(0.6)
            self.play(FadeOut(VGroup(g, res)), run_time=0.4)

        with self.say("bf_12"):
            g = self.query("owl")
            self.play(Indicate(self.bits[11], color=C_NO, scale_factor=1.4))

        with self.say("bf_13"):
            res = pill("definitely not", C_NO, font_size=26).move_to(res_pos)
            self.play(FadeIn(res, shift=LEFT * 0.2))
            self.wait(0.6)
            self.play(FadeOut(VGroup(g, res)), run_time=0.4)

        with self.say("bf_14"):
            g = self.query("bee")
            res = pill("probably yes", C_MAYBE, font_size=26).move_to(res_pos)
            self.play(FadeIn(res, shift=LEFT * 0.2))

        with self.say("bf_15"):
            self.play(FadeOut(note), run_time=0.3)
            owners = VGroup(*[Text(t, font_size=20, color=C_ITEM).next_to(self.bits.idx[p], DOWN, buff=0.1)
                              for t, p in (("dog", 1), ("fox", 6), ("cat+fox", 15))])
            self.play(LaggedStartMap(FadeIn, owners, shift=UP * 0.2, lag_ratio=0.3))
            stamp = Text("FALSE POSITIVE", font_size=36, color=C_FP, weight=BOLD).rotate(0.1)
            stamp.move_to(RIGHT * 3.8 + DOWN * 2.1)
            self.play(FadeIn(stamp, scale=1.8))
            self.wait(0.8)

        with self.say("bf_16"):
            self.clear_all(0.5)
            ins = VGroup(Text("insert(x):", font=MONO, font_size=30, color=C_ITEM),
                         Text("set bits h1(x) … hk(x) to 1", font_size=30)).arrange(RIGHT, buff=0.4)
            qry = VGroup(Text("query(x): ", font=MONO, font_size=30, color=C_MAYBE),
                         Text("are bits h1(x) … hk(x) all 1?", font_size=30)).arrange(RIGHT, buff=0.4)
            algo = VGroup(ins, qry).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(UP * 0.8)
            self.play(FadeIn(ins, shift=RIGHT * 0.2))
            self.play(FadeIn(qry, shift=RIGHT * 0.2))

        with self.say("bf_17"):
            cost = pill("k steps each — independent of how many items", C_NO, font_size=30)
            cost.next_to(algo, DOWN, buff=0.7)
            self.play(FadeIn(cost, scale=1.2))
        self.clear_all()


# ======================================================================
class S04Hashing(NarratedScene):
    def construct(self):
        self.section_title(3, "Choosing hash functions")

        with self.say("hash_1"):
            word = pill("cat", C_ITEM, font_size=32).move_to(LEFT * 4.5 + UP * 0.3)
            hs = VGroup(*[labeled_box(f"h{i + 1}", None, C_FILTER, width=1.3, height=0.75, font_size=28)
                          for i in range(3)]).arrange(DOWN, buff=0.35).move_to(UP * 0.3)
            ks = VGroup(*[Arrow(word.get_right(), h.get_left(), color=C_DIM, buff=0.1) for h in hs])
            qm = Text("?", font_size=90, color=C_MAYBE).next_to(hs, RIGHT, buff=0.8)
            self.play(FadeIn(word), LaggedStartMap(FadeIn, hs, lag_ratio=0.2))
            self.play(LaggedStart(*[GrowArrow(a_) for a_ in ks], lag_ratio=0.2), FadeIn(qm, scale=1.5))

        with self.say("hash_2"):
            self.clear_all(0.4)
            # A real histogram: 2,000 strings hashed into 20 buckets.
            counts = [0] * M
            for i in range(2000):
                counts[int(hashlib.md5(f"item{i}".encode()).hexdigest(), 16) % M] += 1
            ax = Axes(x_range=[0, M, 1], y_range=[0, 150, 50], x_length=9, y_length=3.2, tips=False,
                      axis_config={"include_numbers": False, "color": C_DIM, "include_ticks": False})
            ax.move_to(DOWN * 0.4)
            bars = VGroup(*[Rectangle(width=9 / M * 0.8, height=ax.y_length * c / 150, stroke_width=0,
                                      fill_color=C_FILTER, fill_opacity=0.8)
                            .move_to(ax.c2p(i + 0.5, 0), aligned_edge=DOWN) for i, c in enumerate(counts)])
            avg = DashedLine(ax.c2p(0, 100), ax.c2p(M, 100), color=C_MAYBE)
            xl = Text("position", font_size=22, color=C_DIM).next_to(ax, DOWN, buff=0.15)
            t = VGroup(pill("fast", C_NO, font_size=30), pill("evenly spread", C_NO, font_size=30))
            t.arrange(RIGHT, buff=0.6).move_to(UP * 2.3)
            self.play(FadeIn(t[0], shift=DOWN * 0.2))
            self.play(Create(ax), FadeIn(xl), FadeIn(t[1], shift=DOWN * 0.2))
            self.play(LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.05), run_time=1.5)
            self.play(Create(avg))

        with self.say("hash_3"):
            self.clear_all(0.4)
            good = VGroup(*[pill(n, C_NO, font_size=32) for n in ("MurmurHash", "xxHash", "FNV", "CityHash")])
            good.arrange(RIGHT, buff=0.4).move_to(UP * 0.8)
            gl = Text("fast, non-cryptographic: the usual choice", font_size=26, color=C_NO).next_to(good, UP, buff=0.35)
            slow = pill("SHA-256", C_DIM, font_size=28).move_to(DOWN * 1.2)
            sl = Text("cryptographic: works, but slower than needed", font_size=24, color=C_DIM).next_to(slow, DOWN, buff=0.2)
            self.play(FadeIn(gl), LaggedStartMap(FadeIn, good, lag_ratio=0.2))
            self.play(FadeIn(slow), FadeIn(sl))

        with self.say("hash_4"):
            self.clear_all(0.4)
            who = Text("Kirsch & Mitzenmacher, 2006", font_size=30, color=C_DIM).move_to(UP * 2.4)
            big = Text("Two hash functions are enough", font_size=44, weight=BOLD, color=C_FILTER).move_to(UP * 1.4)
            self.play(FadeIn(who), Write(big))

        with self.say("hash_5"):
            f = tex(r"g_i(x) \;=\; h_1(x) \;+\; i \cdot h_2(x) \pmod{m}", font_size=52).move_to(UP * 0.1)
            self.play(Write(f), run_time=1.5)
            ex = tex(r"h_1(\text{cat}) = 3, \quad h_2(\text{cat}) = 6, \quad m = 20", font_size=38, color=C_DIM)
            ex.next_to(f, DOWN, buff=0.5)
            self.play(FadeIn(ex))

        with self.say("hash_6"):
            rows = VGroup(*[tex(rf"g_{i} = 3 + {i}\cdot 6 = \mathbf{{{3 + 6 * i}}}", font_size=40)
                            for i in range(3)]).arrange(RIGHT, buff=0.8).next_to(ex, DOWN, buff=0.6)
            for r in rows:
                self.play(FadeIn(r, shift=UP * 0.2), run_time=0.6)
            same = Text("positions 3, 9, 15: exactly what “cat” used", font_size=26, color=C_ITEM)
            same.next_to(rows, DOWN, buff=0.4)
            self.play(FadeIn(same))
        self.clear_all()


# ======================================================================
class S05Math(NarratedScene):
    def construct(self):
        self.section_title(4, "The math of false positives")

        with self.say("math_1"):
            q = Text("How often is it wrong?", font_size=48, weight=BOLD)
            self.play(Write(q))

        with self.say("math_2"):
            self.play(q.animate.scale(0.6).to_edge(UP, buff=0.4))
            bits = BitArray(M, cell=0.5, font_size=20, show_index=False).move_to(UP * 1.4)
            target = SurroundingRectangle(bits[7], color=C_MAYBE, buff=0.02, stroke_width=6)
            self.play(FadeIn(bits), Create(target))
            rng = random.Random(4)
            for p in (2, 15, 11):
                d = Dot(color=C_ITEM, radius=0.1).move_to(UP * 3 + RIGHT * rng.uniform(-3, 3))
                self.play(d.animate.move_to(bits[p]), run_time=0.35)
                self.play(FadeOut(d), Indicate(bits[p], color=C_ITEM), run_time=0.3)
            f1 = tex(r"P(\text{miss}) = 1 - \frac{1}{ {{m}} }")
            f1.move_to(DOWN * 0.3)
            self.play(Write(f1))

        with self.say("math_3"):
            f2 = tex(r"P(\text{bit still } 0) = \left(1 - \frac{1}{ {{m}} }\right)^{ {{k}} {{n}} }")
            f2.move_to(DOWN * 0.3)
            hint = Text("n items × k hashes each", font_size=24, color=C_DIM).next_to(f2, DOWN, buff=0.35)
            self.play(TransformMatchingTex(f1, f2), FadeIn(hint))

        with self.say("math_4"):
            f3 = tex(r"P(\text{bit still } 0) \approx e^{- {{k}} {{n}} / {{m}} }")
            f3.move_to(DOWN * 0.3)
            self.play(FadeOut(hint), TransformMatchingTex(f2, f3))

        with self.say("math_5"):
            self.play(FadeOut(target), f3.animate.scale(0.8).move_to(DOWN * 2.1 + LEFT * 3.5), run_time=0.6)
            self.play(*bits.set_anims([0, 2, 4, 5, 7, 11, 12, 15, 17, 19]), run_time=0.8)
            probe = [4, 11, 17]
            boxes = VGroup(*[SurroundingRectangle(bits[p], color=C_FP, buff=0.02, stroke_width=6) for p in probe])
            absent = pill("absent item", C_FP, font_size=26).next_to(bits, DOWN, buff=0.4)
            arr = VGroup(*[Arrow(absent.get_top(), bits[p].get_bottom(), buff=0.05, color=C_FP, stroke_width=3)
                           for p in probe])
            self.play(FadeIn(absent), LaggedStart(*[GrowArrow(a_) for a_ in arr], lag_ratio=0.2), Create(boxes))
            all1 = Text("all k bits happen to be 1", font_size=24, color=C_FP).next_to(absent, DOWN, buff=0.2)
            self.play(FadeIn(all1))

        with self.say("math_6"):
            self.play(FadeOut(VGroup(bits, boxes, absent, arr, all1)), run_time=0.4)
            fp = tex(r"p \;\approx\; \left(1 - e^{- {{k}} {{n}} / {{m}} }\right)^{ {{k}} }", font_size=64)
            fp.move_to(UP * 0.6)
            self.play(TransformMatchingTex(f3, fp), run_time=1.2)
            frame = SurroundingRectangle(fp, color=C_FILTER, buff=0.25)
            self.play(Create(frame))

        with self.say("math_7"):
            legend = VGroup(
                VGroup(tex("m", 40, color=C_TEX_M), Text("bits in the array", font_size=26)),
                VGroup(tex("n", 40, color=C_TEX_N), Text("items inserted", font_size=26)),
                VGroup(tex("k", 40, color=C_TEX_K), Text("hash functions", font_size=26)))
            for g in legend:
                g.arrange(RIGHT, buff=0.3)
            legend.arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(frame, DOWN, buff=0.5)
            self.play(LaggedStartMap(FadeIn, legend, shift=UP * 0.2, lag_ratio=0.3))

        # ---- filling up: a live filter + curve
        with self.say("math_8"):
            self.clear_all(0.4)
            cols, rows_, K, MM = 20, 10, 3, 200
            grid = VGroup(*[Square(0.26, stroke_color=C_DIM, stroke_width=1, fill_color=C_ITEM, fill_opacity=0)
                            for _ in range(MM)]).arrange_in_grid(rows=rows_, cols=cols, buff=0.03)
            grid.move_to(LEFT * 3.6 + UP * 0.4)
            gl = Text("m = 200 bits, k = 3", font_size=22, color=C_DIM).next_to(grid, UP, buff=0.2)
            rng = random.Random(11)
            order = [[rng.randrange(MM) for _ in range(K)] for _ in range(80)]
            ax = Axes(x_range=[0, 80, 20], y_range=[0, 0.4, 0.1], x_length=5.2, y_length=3.4, tips=False,
                      axis_config={"color": C_DIM, "include_numbers": False})
            ax.move_to(RIGHT * 3.3 + UP * 0.3)
            xt = VGroup(*[Text(str(v), font_size=18, color=C_DIM).next_to(ax.c2p(v, 0), DOWN, buff=0.12)
                          for v in range(0, 81, 20)])
            yt = VGroup(*[Text(f"{int(v * 100)}%", font_size=18, color=C_DIM).next_to(ax.c2p(0, v), LEFT, buff=0.12)
                          for v in (0.1, 0.2, 0.3, 0.4)])
            xl = Text("items inserted (n)", font_size=22).next_to(xt, DOWN, buff=0.12)
            yl = Text("false positive rate", font_size=22).next_to(ax, UP, buff=0.15)
            self.play(FadeIn(grid), FadeIn(gl), Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), FadeIn(yl))

        with self.say("math_9"):
            n = ValueTracker(0)

            def grid_update(g):
                on = set()
                for ps in order[:int(n.get_value())]:
                    on.update(ps)
                for i, sq in enumerate(g):
                    sq.set_fill(C_ITEM, 0.8 if i in on else 0)

            grid.add_updater(grid_update)
            curve = always_redraw(lambda: ax.plot(lambda x: fp_rate(K, x, MM), x_range=[0, max(n.get_value(), 0.01)],
                                                  color=C_FP, stroke_width=5))
            dot = always_redraw(lambda: Dot(ax.c2p(n.get_value(), fp_rate(K, n.get_value(), MM)), color=C_FP))
            readout = always_redraw(lambda: Text(
                f"n = {int(n.get_value()):>2}    p ≈ {fp_rate(K, n.get_value(), MM) * 100:.1f}%",
                font=MONO, font_size=24, color=C_FP).next_to(grid, DOWN, buff=0.35))
            self.add(curve, dot, readout)
            self.play(n.animate.set_value(80), run_time=6, rate_func=linear)
            grid.clear_updaters()

        # ---- choosing k
        with self.say("math_10"):
            for mob in (curve, dot, readout):
                mob.clear_updaters()
            self.clear_all(0.4)
            ax = Axes(x_range=[0, 20, 2], y_range=[-2.5, -0.5, 0.5], x_length=9, y_length=4, tips=False,
                      axis_config={"color": C_DIM, "include_numbers": False})
            ax.move_to(RIGHT * 0.6 + DOWN * 0.1)
            xt = VGroup(*[Text(str(v), font_size=20, color=C_DIM).next_to(ax.c2p(v, -2.5), DOWN, buff=0.12)
                          for v in range(0, 21, 2)])
            yt = VGroup(*[Text(s, font_size=20, color=C_DIM).next_to(ax.c2p(0, v), LEFT, buff=0.12)
                          for s, v in (("0.3%", math.log10(0.003)), ("1%", -2), ("3%", math.log10(0.03)), ("10%", -1))])
            xl = Text("number of hash functions (k)", font_size=24).next_to(xt, DOWN, buff=0.12)
            yl = Text("false positive rate (10 bits per item)", font_size=24).next_to(ax, UP, buff=0.2)
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), FadeIn(yl))
            pk = lambda k: math.log10(fp_rate(k, 1, 10))
            curve = ax.plot(pk, x_range=[0.8, 20], color=C_FILTER, stroke_width=5)
            dots = VGroup(*[Dot(ax.c2p(k, pk(k)), radius=0.06, color=C_FILTER) for k in range(1, 21)])
            self.play(Create(curve), FadeIn(dots), run_time=1.5)

        with self.say("math_11"):
            left = Rectangle(width=ax.c2p(3.5, 0)[0] - ax.c2p(0.5, 0)[0], height=4, stroke_width=0,
                             fill_color=C_FP, fill_opacity=0.15).move_to(ax.c2p(2, -1.5))
            ll = Text("too few:\neasy to fool", font_size=22, color=C_FP, line_spacing=1).move_to(ax.c2p(2.3, -2.1))
            self.play(FadeIn(left), FadeIn(ll))

        with self.say("math_12"):
            right = Rectangle(width=ax.c2p(20, 0)[0] - ax.c2p(13, 0)[0], height=4, stroke_width=0,
                              fill_color=C_FP, fill_opacity=0.15).move_to(ax.c2p(16.5, -1.5))
            rl = Text("too many:\narray fills with 1s", font_size=22, color=C_FP, line_spacing=1).move_to(ax.c2p(16.5, -0.85))
            self.play(FadeIn(right), FadeIn(rl))

        with self.say("math_13"):
            kopt = 10 * math.log(2)
            best = Dot(ax.c2p(kopt, pk(kopt)), radius=0.14, color=C_NO)
            v = DashedLine(ax.c2p(kopt, -2.5), ax.c2p(kopt, pk(kopt)), color=C_NO)
            f = tex(r"k_{\text{opt}} = \frac{ {{m}} }{ {{n}} }\,\ln 2 \approx 6.9", font_size=40)
            f.move_to(ax.c2p(8.5, -1.05))
            self.play(Create(v), FadeIn(best, scale=2))
            self.play(Write(f))

        with self.say("math_14"):
            self.clear_all(0.4)
            half = BitArray(M, cell=0.5, font_size=20, show_index=False).move_to(UP * 0.6)
            self.play(FadeIn(half))
            self.play(*half.set_anims([0, 1, 4, 6, 7, 10, 13, 14, 16, 19]), run_time=1)
            lbl = Text("≈ 50% of bits are 1 at the optimal k", font_size=30, color=C_NO).next_to(half, DOWN, buff=0.5)
            sub = Text("maximum information per bit", font_size=24, color=C_DIM).next_to(lbl, DOWN, buff=0.2)
            self.play(Write(lbl))
            self.play(FadeIn(sub))
        self.clear_all()


# ======================================================================
class S06Sizing(NarratedScene):
    def construct(self):
        self.section_title(5, "Sizing a Bloom filter")
        hdr = self.header("Sizing recipe")

        with self.say("size_1"):
            n_in = VGroup(tex("n", 52, color=C_TEX_N), Text("items you expect", font_size=28)).arrange(RIGHT, buff=0.3)
            p_in = VGroup(tex("p", 52, color=C_FP), Text("error rate you accept", font_size=28)).arrange(RIGHT, buff=0.3)
            ins = VGroup(n_in, p_in).arrange(RIGHT, buff=1.2).move_to(UP * 1.8)
            self.play(FadeIn(hdr), FadeIn(n_in, shift=DOWN * 0.2))
            self.play(FadeIn(p_in, shift=DOWN * 0.2))

        with self.say("size_2"):
            f1 = tex(r"\frac{ {{m}} }{ {{n}} } = 1.44 \, \log_2 \frac{1}{p}", 48)
            f2 = tex(r"{{k}} = 0.69 \, \frac{ {{m}} }{ {{n}} }", 48)
            fs = VGroup(f1, f2).arrange(RIGHT, buff=1.5).move_to(UP * 0.2)
            l1 = Text("bits per item", font_size=22, color=C_DIM).next_to(f1, DOWN, buff=0.2)
            l2 = Text("hash functions", font_size=22, color=C_DIM).next_to(f2, DOWN, buff=0.2)
            self.play(Write(f1), FadeIn(l1))
            self.play(Write(f2), FadeIn(l2))

        with self.say("size_3"):
            self.play(FadeOut(VGroup(ins, l1, l2)), VGroup(f1, f2).animate.scale(0.7).move_to(UP * 2.5), run_time=0.6)
            cols = ["target p", "bits / item", "total size", "k"]
            head = VGroup(*[Text(c, font_size=26, color=C_DIM) for c in cols])
            xs = [-4.2, -1.4, 1.6, 4.2]
            for h, x in zip(head, xs):
                h.move_to([x, 1.2, 0])
            rule = Line(LEFT * 5.6, RIGHT * 5.6, color=C_DIM).next_to(head, DOWN, buff=0.2)
            ex = Text("n = 1,000,000 items", font_size=30, color=C_TEX_N).move_to(UP * 1.9)
            ex.move_to(DOWN * 2.1)
            self.play(FadeIn(head), Create(rule), FadeIn(ex))
            r1 = [Text("1%", font_size=34, color=C_FP)]
            r1[0].move_to([xs[0], 0.35, 0])
            self.play(FadeIn(r1[0], scale=1.3))

        def cells(vals, y, color=WHITE):
            return VGroup(*[Text(v, font_size=34, color=color).move_to([x, y, 0]) for v, x in zip(vals, xs[1:])])

        with self.say("size_4"):
            c1 = cells(["9.6", "1.2 MB", "7"], 0.35)
            for c in c1:
                self.play(FadeIn(c, shift=UP * 0.2), run_time=0.6)
            self.play(Circumscribe(c1[1], color=C_NO))

        with self.say("size_5"):
            p2 = Text("0.1%", font_size=34, color=C_FP).move_to([xs[0], -0.55, 0])
            c2 = cells(["14.4", "1.8 MB", "10"], -0.55)
            self.play(FadeIn(p2, scale=1.3))
            self.play(LaggedStartMap(FadeIn, c2, shift=UP * 0.2, lag_ratio=0.3))
            exact = Text("vs. storing 1M URLs exactly: ≈ 60 MB", font_size=24, color=C_DIM).next_to(ex, UP, buff=0.3)
            self.play(FadeIn(exact))

        with self.say("size_6"):
            self.clear_all(0.4)
            small = pill("“cat”", C_ITEM, font_size=32).move_to(LEFT * 4 + UP * 1.3)
            doc = VGroup(file_icon(BLUE_D, scale=1.6), Text("a 4 GB video file", font_size=24))
            doc[1].next_to(doc[0], DOWN, buff=0.15)
            doc.move_to(LEFT * 4 + DOWN * 1.2)
            same = pill("≈ 10 bits each", C_FILTER, font_size=34).move_to(RIGHT * 3 + UP * 0.1)
            a1 = Arrow(small.get_right(), same.get_left(), color=C_DIM)
            a2 = Arrow(doc.get_right(), same.get_left(), color=C_DIM)
            self.play(FadeIn(small), FadeIn(doc))
            self.play(GrowArrow(a1), GrowArrow(a2), FadeIn(same))

        with self.say("size_7"):
            self.clear_all(0.4)
            ax = Axes(x_range=[0, 2.2, 0.5], y_range=[0, 0.2, 0.05], x_length=8.5, y_length=4, tips=False,
                      axis_config={"color": C_DIM, "include_numbers": False})
            ax.move_to(RIGHT * 0.5 + DOWN * 0.1)
            xt = VGroup(*[Text(s, font_size=20, color=C_DIM).next_to(ax.c2p(v, 0), DOWN, buff=0.12)
                          for s, v in (("0", 0), ("½ n", 0.5), ("n (planned)", 1), ("1½ n", 1.5), ("2 n", 2))])
            yt = VGroup(*[Text(f"{int(v * 100)}%", font_size=20, color=C_DIM).next_to(ax.c2p(0, v), LEFT, buff=0.12)
                          for v in (0.05, 0.1, 0.15, 0.2)])
            xl = Text("items actually inserted", font_size=24).next_to(xt, DOWN, buff=0.15)
            yl = Text("false positive rate (filter built for 1%)", font_size=24).next_to(ax, UP, buff=0.2)
            curve = ax.plot(lambda x: fp_rate(7, x, 9.585), x_range=[0, 2.1], color=C_FP, stroke_width=5)
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), FadeIn(yl))
            self.play(Create(curve), run_time=2)
            d1 = Dot(ax.c2p(1, fp_rate(7, 1, 9.585)), color=C_NO, radius=0.12)
            t1 = Text("1%", font_size=28, color=C_NO).next_to(d1, UP, buff=0.2)
            d2 = Dot(ax.c2p(2, fp_rate(7, 2, 9.585)), color=C_FP, radius=0.12)
            t2 = Text("≈ 16%", font_size=32, color=C_FP, weight=BOLD).next_to(d2, LEFT, buff=0.25)
            self.play(FadeIn(d1, scale=2), FadeIn(t1))
            self.play(FadeIn(d2, scale=2), FadeIn(t2))
        self.clear_all()


# ======================================================================
class S07ProsCons(NarratedScene):
    def construct(self):
        self.section_title(6, "Pros and cons")
        pros = ["Compact: ~10 bits per item", "Fast: k steps", "No false negatives",
                "Simple to implement", "Mergeable with OR"]
        cons = ["False positives", "No deletions", "Fixed size",
                "Scattered memory access", "~44% above the minimum"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, font_size=26) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        crow = VGroup(*[bullet_row(t, False, font_size=26) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        pcol.move_to(LEFT * 3.4 + UP * 0.4).align_to(LEFT * 6.4, LEFT)
        ccol.move_to(RIGHT * 3.4 + UP * 0.4).align_to(RIGHT * 0.6, LEFT)
        divider = Line(UP * 2.7, DOWN * 2.2, color=C_DIM, stroke_width=2).move_to(RIGHT * 0.2 + UP * 0.25)

        with self.say("pc_1"):
            self.play(FadeIn(ph, shift=DOWN * 0.2), FadeIn(ch, shift=DOWN * 0.2), Create(divider))

        for i in range(4):
            with self.say(f"pc_{i + 2}"):
                self.play(FadeIn(prow[i], shift=RIGHT * 0.3))
                self.play(Indicate(prow[i][1], color=C_NO, scale_factor=1.05))

        with self.say("pc_6"):
            self.play(FadeIn(prow[4], shift=RIGHT * 0.3))
            a = BitArray(8, cell=0.32, font_size=15, show_index=False, values=[1, 0, 0, 1, 0, 0, 1, 0])
            b = BitArray(8, cell=0.32, font_size=15, show_index=False, values=[0, 1, 0, 1, 0, 0, 0, 1])
            c = BitArray(8, cell=0.32, font_size=15, show_index=False, values=[1, 1, 0, 1, 0, 0, 1, 1])
            orl = Text("OR", font_size=18, color=C_DIM)
            demo = VGroup(a, b, orl, c).arrange(DOWN, buff=0.08).next_to(prow[4], DOWN, buff=0.3).align_to(prow, LEFT)
            self.play(FadeIn(a), FadeIn(b), FadeIn(orl))
            self.play(TransformFromCopy(VGroup(a, b), c))

        with self.say("pc_7"):
            self.play(FadeOut(demo), run_time=0.3)
            self.play(FadeIn(crow[0], shift=RIGHT * 0.3))
            self.play(Indicate(crow[0][1], color=C_FP, scale_factor=1.05))

        with self.say("pc_8"):
            self.play(FadeIn(crow[1], shift=RIGHT * 0.3))
            self.play(Indicate(crow[1][1], color=C_FP, scale_factor=1.05))
            lists = VGroup(ph, ch, prow, crow[:2], divider)
            self.play(FadeOut(lists), run_time=0.5)

        # ---- the deletion problem
        bits = BitArray(M, cell=0.6, font_size=26).move_to(DOWN * 0.2)
        for w in ("cat", "dog", "fox"):
            bits.instant_set(ITEMS[w])
        ins = Text("inserted: cat, dog, fox", font_size=26, color=C_ITEM).move_to(UP * 2.6)

        with self.say("pc_9"):
            self.play(FadeIn(bits), FadeIn(ins))
            owners = VGroup(*[Text(t, font_size=18, color=C_ITEM).next_to(bits.idx[p], DOWN, buff=0.1)
                              for t, p in (("cat", 3), ("cat+dog", 9), ("cat+fox", 15))])
            rm = pill("delete “cat”", C_FP, font_size=28).move_to(UP * 1.5)
            arr = VGroup(*[Arrow(rm.get_bottom(), bits[p].get_top(), buff=0.08, color=C_FP, stroke_width=3)
                           for p in ITEMS["cat"]])
            self.play(FadeIn(rm), LaggedStart(*[GrowArrow(a_) for a_ in arr], lag_ratio=0.2), FadeIn(owners))
            self.play(*bits.set_anims(ITEMS["cat"], 0), run_time=0.8)
            self.play(FadeOut(arr), FadeOut(rm), run_time=0.4)

        with self.say("pc_10"):
            q = pill("dog ?", C_MAYBE, font_size=28).move_to(UP * 1.5)
            arr = VGroup(*[Arrow(q.get_bottom(), bits[p].get_top(), buff=0.08, color=C_MAYBE, stroke_width=3)
                           for p in ITEMS["dog"]])
            self.play(FadeIn(q), LaggedStart(*[GrowArrow(a_) for a_ in arr], lag_ratio=0.2))
            boxes = VGroup(*[SurroundingRectangle(bits[p], buff=0.02, stroke_width=6,
                                                  color=C_MAYBE if bits.values[p] else C_FP) for p in ITEMS["dog"]])
            self.play(Create(boxes))
            self.play(Indicate(bits[9], color=C_FP, scale_factor=1.4))
            res = pill("definitely not", C_NO, font_size=26).move_to(RIGHT * 4 + UP * 1.5)
            self.play(FadeIn(res, shift=LEFT * 0.2))
            wrong = Text("but dog IS in the set!", font_size=28, color=C_FP).next_to(res, DOWN, buff=0.25)
            self.play(FadeIn(wrong, scale=1.2))

        with self.say("pc_11"):
            stamp = Text("FALSE NEGATIVE", font_size=48, color=C_FP, weight=BOLD).rotate(0.08).move_to(DOWN * 2.2)
            self.play(FadeIn(stamp, scale=1.8))
            self.wait(1)
            self.clear_all(0.5)
            self.play(FadeIn(lists))

        for i, key in ((2, "pc_12"), (3, "pc_13"), (4, "pc_14")):
            with self.say(key):
                self.play(FadeIn(crow[i], shift=RIGHT * 0.3))
                self.play(Indicate(crow[i][1], color=C_FP, scale_factor=1.05))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S08Variants(NarratedScene):
    def construct(self):
        self.section_title(7, "Variants")

        with self.say("var_1"):
            t = Text("Fixing the weaknesses", font_size=48, weight=BOLD)
            self.play(Write(t))

        with self.say("var_2"):
            self.play(FadeOut(t), run_time=0.4)
            hdr = self.header("Counting Bloom filter")
            cnt = BitArray(M, cell=0.6, font_size=26).move_to(DOWN * 0.2)
            self.play(FadeIn(hdr), FadeIn(cnt))
            lbl = Text("each cell: a small counter, not a bit", font_size=26, color=C_ITEM).move_to(UP * 2.4)
            self.play(FadeIn(lbl))

        with self.say("var_3"):
            self.play(FadeOut(lbl), run_time=0.3)
            for w in ("cat", "dog", "fox"):
                tag = pill(f"+ {w}", C_ITEM, font_size=24).move_to(UP * 1.6)
                self.play(FadeIn(tag), run_time=0.3)
                self.play(*cnt.add_anims(ITEMS[w], +1), run_time=0.5)
                self.play(FadeOut(tag), run_time=0.2)
            rm = pill("− cat", C_FP, font_size=24).move_to(UP * 1.6)
            self.play(FadeIn(rm), run_time=0.3)
            self.play(*cnt.add_anims(ITEMS["cat"], -1), run_time=0.7)
            ok = VGroup(*[SurroundingRectangle(cnt[p], color=C_NO, buff=0.02, stroke_width=6) for p in ITEMS["dog"]])
            okl = Text("dog's counters are all still above 0", font_size=24, color=C_NO).move_to(UP * 2.5)
            self.play(Create(ok), FadeIn(okl))

        with self.say("var_4"):
            x0 = -2.0
            l1 = Text("Bloom", font_size=24).move_to([x0 - 0.3, -1.6, 0], aligned_edge=RIGHT)
            l2 = Text("Counting", font_size=24).move_to([x0 - 0.3, -2.2, 0], aligned_edge=RIGHT)
            b1 = Rectangle(width=1.0, height=0.4, fill_color=C_NO, fill_opacity=0.8, stroke_width=0)
            b1.move_to([x0, -1.6, 0], aligned_edge=LEFT)
            b2 = Rectangle(width=4.0, height=0.4, fill_color=C_MAYBE, fill_opacity=0.8, stroke_width=0)
            b2.move_to([x0, -2.2, 0], aligned_edge=LEFT)
            x4 = Text("≈ 4× memory", font_size=28, color=C_MAYBE).next_to(b2, RIGHT, buff=0.3)
            self.play(FadeIn(l1), GrowFromEdge(b1, LEFT), FadeIn(l2))
            self.play(GrowFromEdge(b2, LEFT), run_time=1)
            self.play(FadeIn(x4))

        cards_spec = [("Scalable Bloom", "grows by adding\nnew, larger filters"),
                      ("Blocked Bloom", "all k bits in one\ncache line: faster"),
                      ("Cuckoo, Xor, Ribbon", "other trade-offs:\ncoming in later videos")]
        cards = VGroup(*[labeled_box(n, s, C_FILTER, width=4.1, height=2.4, font_size=26) for n, s in cards_spec])
        cards.arrange(RIGHT, buff=0.3).move_to(DOWN * 0.8)

        with self.say("var_5"):
            self.clear_all(0.4)
            f1 = Rectangle(width=1.2, height=0.5, stroke_color=C_ITEM, fill_color=C_ITEM, fill_opacity=0.4)
            f2 = Rectangle(width=2.0, height=0.5, stroke_color=C_ITEM, fill_color=C_ITEM, fill_opacity=0.4)
            f3 = Rectangle(width=3.4, height=0.5, stroke_color=C_ITEM, fill_color=C_ITEM, fill_opacity=0.4)
            chain = VGroup(f1, f2, f3).arrange(RIGHT, buff=0.25).move_to(UP * 2.0)
            self.play(FadeIn(cards[0]))
            for f in chain:
                self.play(GrowFromEdge(f, LEFT), run_time=0.5)

        with self.say("var_6"):
            line = VGroup(*[Square(0.3, stroke_color=C_DIM, stroke_width=1.5) for _ in range(24)]).arrange(RIGHT, buff=0)
            blocks = VGroup(*[SurroundingRectangle(line[i * 8:(i + 1) * 8], buff=0.03, color=C_FILTER) for i in range(3)])
            bl = VGroup(line, blocks).move_to(UP * 2.0)
            self.play(FadeOut(chain), FadeIn(cards[1]), FadeIn(bl))
            self.play(*[line[i].animate.set_fill(C_ITEM, 0.8) for i in (9, 12, 14)], Indicate(blocks[1], color=C_FILTER))

        with self.say("var_7"):
            self.play(FadeOut(bl), FadeIn(cards[2]))
            self.play(Indicate(cards[2], color=C_MAYBE))
        self.clear_all()


# ======================================================================
class S09Uses(NarratedScene):
    def construct(self):
        self.section_title(8, "Bloom filters in the wild")

        with self.say("use_1"):
            areas = ["Databases", "Browsers", "Blockchains", "Web caches", "Recommendations", "Crawlers"]
            tags = VGroup(*[pill(a, C_FILTER, font_size=30) for a in areas])
            tags.arrange_in_grid(rows=2, cols=3, buff=(0.6, 0.6)).move_to(UP * 0.3)
            self.play(LaggedStartMap(FadeIn, tags, scale=0.7, lag_ratio=0.15, run_time=2))

        # ---- LSM-tree databases
        with self.say("use_2"):
            self.play(FadeOut(tags), run_time=0.4)
            hdr = self.header("Databases: Bigtable, Cassandra, RocksDB…")
            files = VGroup(*[file_icon(BLUE_C, f"file {i + 1}", scale=1.0) for i in range(6)])
            files.arrange(RIGHT, buff=0.9).move_to(DOWN * 1.3)
            disk = SurroundingRectangle(files, color=BLUE_D, buff=0.25)
            dl = Text("disk", font_size=22, color=BLUE_C).next_to(disk, UP, buff=0.05).align_to(disk, LEFT)
            self.play(FadeIn(hdr), Create(disk), FadeIn(dl))
            self.play(LaggedStartMap(FadeIn, files, shift=UP * 0.2, lag_ratio=0.12))

        with self.say("use_3"):
            fb = VGroup(*[BitArray(6, cell=0.2, font_size=10, show_index=False,
                                   values=[random.Random(i).randint(0, 1) for _ in range(6)])
                          .move_to([f.get_x(), 0.7, 0]) for i, f in enumerate(files)])
            mem = SurroundingRectangle(fb, color=C_NO, buff=0.25)
            ml = Text("memory: one Bloom filter per file", font_size=22, color=C_NO).next_to(mem, UP, buff=0.05).align_to(mem, LEFT)
            self.play(Create(mem), FadeIn(ml), LaggedStartMap(FadeIn, fb, lag_ratio=0.1))
            q = pill("get(“user:9001”)", C_MAYBE, font_size=24).move_to(RIGHT * 4.2 + UP * 2.4)
            self.play(FadeIn(q, shift=LEFT * 0.2))
            for i, f in enumerate(fb):
                lbl = Text("no", font_size=20, color=C_NO).next_to(f, DOWN, buff=0.1)
                self.play(Indicate(f, color=C_NO), FadeIn(lbl), run_time=0.35)

        with self.say("use_4"):
            skips = VGroup(*[cross_mark(C_NO, scale=0.8).move_to(f) for f in files])
            self.play(LaggedStartMap(FadeIn, skips, lag_ratio=0.1))
            res = pill("key not found: 0 disk reads", C_NO, font_size=28).move_to(LEFT * 3.0 + UP * 2.4)
            self.play(FadeIn(res, scale=1.2))

        # ---- Chrome safe browsing
        with self.say("use_5"):
            self.clear_all(0.4)
            hdr = self.header("Web browser: dangerous-site check")
            win = RoundedRectangle(corner_radius=0.15, width=6.2, height=3.8, stroke_color=C_DIM)
            bar = Rectangle(width=6.2, height=0.6, stroke_color=C_DIM, fill_color=C_DIM, fill_opacity=0.15).align_to(win, UP)
            dots = VGroup(*[Dot(radius=0.06, color=c) for c in (RED_C, YELLOW_C, GREEN_C)]).arrange(RIGHT, buff=0.1)
            dots.move_to(bar).align_to(bar, LEFT).shift(RIGHT * 0.2)
            browser = VGroup(win, bar, dots).move_to(LEFT * 2.9 + DOWN * 0.1)
            bf = BitArray(10, cell=0.3, font_size=14, show_index=False, values=[1, 0, 1, 1, 0, 0, 1, 0, 1, 0])
            bf.move_to(win.get_center() + DOWN * 1.1 + RIGHT * 1.2)
            bfl = Text("Bloom filter of bad sites", font_size=18, color=C_FILTER).next_to(bf, UP, buff=0.1)
            server = database_icon(BLUE_D, "full list on server", scale=1.0).move_to(RIGHT * 4.6 + DOWN * 0.1)
            self.play(FadeIn(hdr), Create(browser))
            self.play(FadeIn(bf), FadeIn(bfl), FadeIn(server))

        with self.say("use_6"):
            url = Text("news.example.com", font=MONO, font_size=20).move_to(bar).shift(RIGHT * 0.3)
            self.play(FadeIn(url))
            chk = VGroup(check_mark(scale=0.7), Text("safe", font_size=24, color=C_NO)).arrange(RIGHT, buff=0.15)
            chk.move_to(win.get_center() + LEFT * 1.5 + UP * 0.3)
            self.play(Indicate(bf[4], color=C_NO), FadeIn(chk))
            url2 = Text("fr33-prizes.example", font=MONO, font_size=20).move_to(url)
            self.play(FadeOut(chk), Transform(url, url2))
            mb = Text("maybe", font_size=22, color=C_MAYBE).next_to(bf, LEFT, buff=0.2)
            self.play(*[Indicate(bf[i], color=C_MAYBE) for i in (0, 3, 8)], FadeIn(mb))
            ask = Arrow(bf.get_right(), server[1].get_left(), color=C_MAYBE)
            self.play(GrowArrow(ask))
            warn = pill("dangerous site!", C_FP, font_size=26).move_to(win.get_center() + LEFT * 1.3 + UP * 0.3)
            self.play(FadeIn(warn, scale=1.3))

        # ---- Bitcoin
        with self.say("use_7"):
            self.clear_all(0.4)
            hdr = self.header("Bitcoin light wallets (BIP 37)")
            phone = RoundedRectangle(corner_radius=0.2, width=1.6, height=2.8, stroke_color=C_DIM).move_to(LEFT * 5 + DOWN * 0.2)
            pl = Text("wallet", font_size=22, color=C_DIM).next_to(phone, DOWN, buff=0.15)
            node = database_icon(ORANGE, "full node", scale=1.1).move_to(RIGHT * 4.6 + DOWN * 0.2)
            bf = BitArray(8, cell=0.3, font_size=14, show_index=False, values=[0, 1, 1, 0, 1, 0, 0, 1])
            bf.move_to(phone)
            self.play(FadeIn(hdr), Create(phone), FadeIn(pl), FadeIn(node), FadeIn(bf))
            self.play(bf.animate.move_to(RIGHT * 2.3 + UP * 1.0), run_time=1.2)
            txs = VGroup(*[Square(0.3, stroke_width=0, fill_color=ORANGE, fill_opacity=0.8) for _ in range(8)])
            for i, t in enumerate(txs):
                t.move_to(node[1].get_center() + UP * 0.2 * (i % 3 - 1))
            self.add(txs)
            anims = []
            for i, t in enumerate(txs):
                if i in (2, 6):
                    anims.append(travel(t, [node[1].get_center(), bf.get_center(), phone.get_center()], C_NO, run_time=1.6))
                else:
                    anims.append(travel(t, [node[1].get_center(), bf.get_center(), bf.get_center() + DOWN * 2.2],
                                        C_DIM, run_time=1.6))
            self.play(LaggedStart(*anims, lag_ratio=0.15))
            self.play(FadeOut(VGroup(*[txs[i] for i in range(8) if i not in (2, 6)])), run_time=0.3)

        with self.say("use_8"):
            spy = person_icon(C_FP, scale=1.0).move_to(RIGHT * 4.6 + UP * 2.2)
            eye = Text("which addresses\nare yours?", font_size=22, color=C_FP, line_spacing=1).next_to(spy, LEFT, buff=0.3)
            self.play(FadeIn(spy), FadeIn(eye))
            self.play(Indicate(bf, color=C_FP))
            leak = pill("the filter leaked private information", C_FP, font_size=26).move_to(DOWN * 2.2)
            self.play(FadeIn(leak, scale=1.2))

        # ---- Web caches
        with self.say("use_9"):
            self.clear_all(0.4)
            hdr = self.header("Web caches sharing summaries")
            pos = [LEFT * 4.5 + DOWN * 0.3, UP * 1.2, RIGHT * 4.5 + DOWN * 0.3]
            caches = VGroup(*[labeled_box(f"cache {c}", None, BLUE_C, width=2.4, height=1.1, font_size=24).move_to(p)
                              for c, p in zip("ABC", pos)])
            self.play(FadeIn(hdr), LaggedStartMap(FadeIn, caches, lag_ratio=0.2))
            sums = []
            for i, c in enumerate(caches):
                b = BitArray(6, cell=0.22, font_size=10, show_index=False,
                             values=[random.Random(i + 7).randint(0, 1) for _ in range(6)]).next_to(c, DOWN, buff=0.15)
                sums.append(b)
            self.play(*[FadeIn(b) for b in sums])
            self.play(*[TransformFromCopy(sums[i], sums[i].copy().move_to(sums[0].get_center() + DOWN * 0.45 * j))
                        for j, i in enumerate((1, 2), start=1)], run_time=1.2)
            ask = Text("page X?  → cache C: maybe", font_size=26, color=C_MAYBE).move_to(DOWN * 2.3)
            self.play(FadeIn(ask), Indicate(caches[2], color=C_MAYBE))

        # ---- Recommendations
        with self.say("use_10"):
            self.clear_all(0.4)
            hdr = self.header("Recommendations: skip what you've read")
            feed = VGroup(*[RoundedRectangle(corner_radius=0.1, width=4.2, height=0.7, stroke_color=C_DIM)
                            for _ in range(4)]).arrange(DOWN, buff=0.2).move_to(LEFT * 3 + DOWN * 0.2)
            titles = ["Article 812", "Article 77", "Article 1204", "Article 350"]
            tt = VGroup(*[Text(t, font_size=22).move_to(f) for t, f in zip(titles, feed)])
            f = filter_icon(scale=1.0, label="already read?").move_to(RIGHT * 2.6 + DOWN * 0.2)
            self.play(FadeIn(hdr), FadeIn(feed), FadeIn(tt), FadeIn(f))
            for i in (1, 3):
                self.play(feed[i].animate.set_stroke(C_FP), tt[i].animate.set_opacity(0.3),
                          Indicate(f[0], color=C_MAYBE), run_time=0.6)
            skip = Text("skipped", font_size=22, color=C_FP).next_to(feed[1], RIGHT, buff=0.15)
            skip2 = skip.copy().next_to(feed[3], RIGHT, buff=0.15)
            self.play(FadeIn(skip), FadeIn(skip2))

        with self.say("use_11"):
            h = pill("false positive = one article not shown. Harmless.", C_NO, font_size=26).move_to(DOWN * 2.4)
            self.play(FadeIn(h, scale=1.1))

        # ---- Crawlers and distributed joins
        with self.say("use_12"):
            self.clear_all(0.4)
            hdr = self.header("Web crawlers: seen this URL?")
            rng = random.Random(5)
            nodes = VGroup(*[Dot(radius=0.12, color=C_ITEM).move_to([rng.uniform(-5.5, 5.5), rng.uniform(-1.8, 2.0), 0])
                             for _ in range(12)])
            edges = VGroup(*[Line(nodes[a].get_center(), nodes[b].get_center(), stroke_width=1.5, color=C_DIM)
                             for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (1, 4), (4, 5), (5, 2), (6, 7), (7, 8),
                                          (8, 4), (9, 10), (10, 11), (11, 6), (9, 3), (5, 10))])
            self.play(FadeIn(hdr), Create(edges), FadeIn(nodes))
            for i in (0, 1, 4, 5, 2):
                self.play(nodes[i].animate.set_color(C_NO).scale(1.3), run_time=0.25)
            self.play(Indicate(nodes[1], color=C_MAYBE), run_time=0.6)
            seen = Text("seen → skip", font_size=24, color=C_MAYBE).next_to(nodes[1], UP, buff=0.2)
            self.play(FadeIn(seen))

        with self.say("use_13"):
            self.clear_all(0.4)
            hdr = self.header("Distributed joins")

            def machine(title, x):
                box = RoundedRectangle(corner_radius=0.2, width=3.0, height=2.6, stroke_color=BLUE_C,
                                       fill_color=BLUE_C, fill_opacity=0.12).move_to([x, -0.6, 0])
                t = Text(title, font_size=24, color=BLUE_C).next_to(box, DOWN, buff=0.15)
                return VGroup(box, t)

            a = machine("machine A: orders", -4.3)
            b = machine("machine B: customers", 4.3)
            self.play(FadeIn(hdr), FadeIn(a), FadeIn(b))
            bf = BitArray(8, cell=0.3, font_size=14, show_index=False, values=[1, 0, 1, 1, 0, 1, 0, 0]).move_to(b[0])
            self.play(FadeIn(bf))
            self.play(bf.animate.move_to(UP * 1.5), run_time=1)
            bfl = Text("Bloom filter of B's join keys", font_size=22, color=C_FILTER).next_to(bf, UP, buff=0.15)
            self.play(FadeIn(bfl))
            rows = VGroup(*[Rectangle(width=1.4, height=0.18, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.8)
                            for _ in range(8)]).arrange(DOWN, buff=0.08).move_to(a[0])
            self.play(FadeIn(rows))
            keep = (1, 5)
            self.play(*[rows[i].animate.set_fill(C_NO if i in keep else C_DIM, 0.8 if i in keep else 0.3)
                        for i in range(8)])
            self.play(*[rows[i].animate.move_to(b[0].get_center() + UP * (0.15 - 0.3 * j))
                        for j, i in enumerate(keep)], run_time=1.2)
            sent = Text("2 rows sent instead of 8", font_size=26, color=C_NO).move_to(DOWN * 0.6)
            self.play(FadeIn(sent))

        with self.say("use_14"):
            self.clear_all(0.4)
            parts = VGroup(pill("big set", C_ITEM, font_size=28), Text("+", font_size=40),
                           pill("mostly “no”", C_NO, font_size=28), Text("+", font_size=40),
                           pill("cheap recovery from “maybe”", C_MAYBE, font_size=28))
            parts.arrange(RIGHT, buff=0.25).move_to(UP * 0.8)
            eq = Text("=", font_size=44).next_to(parts, DOWN, buff=0.4)
            fit = pill("Bloom filter", C_FILTER, font_size=36).next_to(eq, DOWN, buff=0.4)
            self.play(LaggedStartMap(FadeIn, parts, lag_ratio=0.3, run_time=2))
            self.play(FadeIn(eq), FadeIn(fit, scale=1.3))
        self.clear_all()


# ======================================================================
class S10NotUse(NarratedScene):
    def construct(self):
        self.section_title(9, "When not to use one")
        spec = [("Frequent deletions", "counting Bloom · cuckoo"),
                ("Unknown, growing size", "scalable Bloom · resize"),
                ("False positives are costly", "exact set"),
                ("Most queried items are present", "go straight to the data"),
                ("Need the items or their data", "hash map / database"),
                ("Small set", "plain hash set"),
                ("Attacker-chosen queries", "secret, keyed hashes")]
        rows = VGroup()
        for bad, alt in spec:
            left = VGroup(cross_mark(scale=0.6), Text(bad, font_size=26)).arrange(RIGHT, buff=0.25)
            right = Text("→ " + alt, font_size=24, color=C_NO)
            rows.add(VGroup(left, right))
        for r in rows:
            r[0].move_to(LEFT * 6.3, aligned_edge=LEFT)
            r[1].move_to(RIGHT * 1.2, aligned_edge=LEFT)
        rows.arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to(DOWN * 0.15)
        for r in rows:
            r[1].align_to(RIGHT * 1.2, LEFT)
        hdr = VGroup(Text("Wrong tool when…", font_size=28, color=C_FP), Text("Use instead", font_size=28, color=C_NO))
        hdr[0].next_to(rows, UP, buff=0.4).align_to(rows, LEFT)
        hdr[1].move_to([0, hdr[0].get_y(), 0]).align_to(RIGHT * 1.2, LEFT)

        with self.say("bad_1"):
            self.play(FadeIn(hdr))

        for i in range(7):
            with self.say(f"bad_{i + 2}"):
                self.play(FadeIn(rows[i][0], shift=RIGHT * 0.2))
                self.play(FadeIn(rows[i][1], shift=LEFT * 0.2))
                self.play(Indicate(rows[i][0][1], color=C_FP, scale_factor=1.04))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S11Summary(NarratedScene):
    def construct(self):
        self.section_title(10, "Recap")

        with self.say("sum_1"):
            t = Text("Bloom filters in one minute", font_size=44, weight=BOLD)
            self.play(Write(t))

        with self.say("sum_2"):
            self.play(t.animate.scale(0.6).to_edge(UP, buff=0.4))
            bits = BitArray(M, cell=0.5, font_size=20, show_index=False).move_to(UP * 1.0)
            hs = VGroup(*[labeled_box(f"h{i + 1}", None, C_FILTER, width=1.0, height=0.6, font_size=24)
                          for i in range(3)]).arrange(RIGHT, buff=0.4).next_to(bits, DOWN, buff=0.5)
            yr = Text("Burton Bloom, 1970", font_size=24, color=C_DIM).next_to(hs, DOWN, buff=0.3)
            self.play(FadeIn(bits), FadeIn(hs), FadeIn(yr))

        with self.say("sum_3"):
            for w in ("cat", "dog", "fox"):
                self.play(*bits.set_anims(ITEMS[w], flash=False), run_time=0.5)
            note = Text("insert: set k bits   ·   query: check k bits", font_size=28).next_to(yr, DOWN, buff=0.4)
            self.play(FadeIn(note))

        with self.say("sum_4"):
            self.clear_all(0.4)
            no = Text("“No” is always right.", font_size=52, color=C_NO, weight=BOLD)
            yes = Text("“Yes” is usually right.", font_size=52, color=C_MAYBE, weight=BOLD)
            VGroup(no, yes).arrange(DOWN, buff=0.5).move_to(UP * 0.3)
            self.play(Write(no), run_time=1)
            self.play(Write(yes), run_time=1)

        with self.say("sum_5"):
            self.clear_all(0.4)
            rule = VGroup(pill("10 bits / item → 1%", C_ITEM, font_size=34),
                          pill("+5 bits → ÷10 errors", C_NO, font_size=34)).arrange(DOWN, buff=0.5)
            self.play(LaggedStartMap(FadeIn, rule, shift=UP * 0.2, lag_ratio=0.4))

        with self.say("sum_6"):
            self.clear_all(0.4)
            src = Text("queries", font_size=24).move_to(LEFT * 5.5)
            f = filter_icon(scale=1.3, label="Bloom filter").move_to(LEFT * 1.5)
            db = database_icon(BLUE_D, "slow, exact data", scale=1.1).move_to(RIGHT * 4)
            a1 = Arrow(src.get_right(), f[0].get_left(), color=C_DIM)
            a2 = Arrow(f[0].get_right(), db[1].get_left(), color=C_MAYBE)
            no = Text("mostly “no”: done", font_size=24, color=C_NO).next_to(f, UP, buff=0.4)
            self.play(FadeIn(src), FadeIn(f), FadeIn(db), GrowArrow(a1))
            self.play(GrowArrow(a2), FadeIn(no))

        with self.say("sum_7"):
            self.clear_all(0.4)
            nxt = Text("Next: the Cuckoo filter", font_size=52, weight=BOLD).move_to(UP * 1.2)
            sub = Text("supports deletes · often more compact", font_size=30, color=C_DIM).next_to(nxt, DOWN, buff=0.4)
            self.play(Write(nxt))
            self.play(FadeIn(sub))

        with self.say("sum_8"):
            self.clear_all(0.4)
            thanks = Text("Thanks for watching!", font_size=60, weight=BOLD)
            self.play(Write(thanks))
        self.play(FadeOut(thanks), run_time=1)
        self.wait(0.5)


SCENES = [S01Intro, S02History, S03Structure, S04Hashing, S05Math, S06Sizing,
          S07ProsCons, S08Variants, S09Uses, S10NotUse, S11Summary]
