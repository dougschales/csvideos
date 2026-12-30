"""Introduction to membership estimation algorithms.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import random

from manim import *

from common import *

MONO = "Noto Sans Mono"


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Is it in the set?", font_size=72, weight=BOLD)
        sub = Text("An introduction to membership estimation algorithms",
                   font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.wait(2)
        self.play(FadeOut(title), FadeOut(sub))

        with self.say("intro_1"):
            dots = VGroup(*[Dot(radius=0.05, color=C_ITEM) for _ in range(18 * 34)])
            dots.arrange_in_grid(rows=18, cols=34, buff=0.12).move_to(LEFT * 2.2 + UP * 0.2)
            label = Text("1,000,000,000 items", font_size=30).next_to(dots, UP, buff=0.3)
            self.play(LaggedStartMap(FadeIn, dots, lag_ratio=0.002, run_time=2.5), Write(label))

        with self.say("intro_2"):
            item = pill("x", C_MAYBE, font_size=40).move_to(RIGHT * 5.2 + UP * 0.2)
            self.play(FadeIn(item, shift=LEFT))

        with self.say("intro_3"):
            q = Text("Is x in the list?", font_size=36, color=C_MAYBE).next_to(item, UP, buff=0.5)
            q.align_to(item, RIGHT)
            arrow = Arrow(item.get_left(), dots.get_right() + LEFT * 0.1, color=C_MAYBE)
            self.play(Write(q), GrowArrow(arrow))
            self.play(Indicate(item, color=C_MAYBE))

        with self.say("intro_4"):
            self.play(*[FadeOut(m) for m in (dots, label, item, q, arrow)], run_time=0.6)
            speed = labeled_box("Millions", "of queries per second", C_MAYBE, width=5.2, height=2.4, font_size=48)
            mem = labeled_box("Tiny", "amount of memory", C_NO, width=5.2, height=2.4, font_size=48)
            VGroup(speed, mem).arrange(RIGHT, buff=1.0).move_to(UP * 0.3)
            self.play(FadeIn(speed, shift=UP), run_time=0.8)
            self.play(FadeIn(mem, shift=UP), run_time=0.8)

        with self.say("intro_5"):
            self.play(FadeOut(speed), FadeOut(mem), run_time=0.5)
            t = Text("The membership problem", font_size=56, weight=BOLD).move_to(UP * 1.2)
            q = Text("x ∈ S ?", font_size=64, color=C_MAYBE).next_to(t, DOWN, buff=0.6)
            self.play(Write(t), FadeIn(q, scale=1.3))

        with self.say("intro_6"):
            name = Text("Membership estimation algorithms", font_size=44, color=C_FILTER, weight=BOLD)
            aka = Text("a.k.a. approximate membership filters", font_size=30, color=C_DIM)
            grp = VGroup(name, aka).arrange(DOWN, buff=0.3).move_to(DOWN * 0.3)
            self.play(t.animate.scale(0.6).to_edge(UP, buff=0.5), FadeOut(q))
            self.play(Write(name), FadeIn(aka, shift=UP * 0.2))

        with self.say("intro_7"):
            topics = ["What they are", "When to use them", "Pros and cons",
                      "Where they shine", "Where they don't work"]
            rows = VGroup(*[
                VGroup(Text(f"{i + 1}", font_size=28, color=C_FILTER, weight=BOLD),
                       Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                for i, s in enumerate(topics)
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(DOWN * 0.2)
            self.play(FadeOut(grp), FadeOut(t), run_time=0.5)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02Problem(NarratedScene):
    def construct(self):
        self.section_title(1, "The membership problem")
        hdr = self.header("Exact membership")
        fruits = ["apple", "kiwi", "plum", "fig", "lime", "pear", "date", "mango"]

        with self.say("prob_1"):
            words = VGroup(*[Text(f, font_size=28) for f in fruits])
            words.arrange_in_grid(rows=2, cols=4, buff=(0.5, 0.45))
            blob = Ellipse(width=words.width + 1.4, height=words.height + 1.4,
                           stroke_color=C_ITEM, fill_color=C_ITEM, fill_opacity=0.12)
            s = VGroup(blob, words).move_to(LEFT * 2.3)
            s_lbl = Text("S", font_size=48, color=C_ITEM, weight=BOLD).next_to(blob, UL, buff=-0.2)
            self.play(FadeIn(hdr), DrawBorderThenFill(blob), run_time=1)
            self.play(LaggedStartMap(FadeIn, words, lag_ratio=0.1), FadeIn(s_lbl))

        with self.say("prob_2"):
            x = pill("x = fig", C_MAYBE, font_size=30).move_to(RIGHT * 4 + UP * 1)
            q = Text("x ∈ S ?", font_size=40, color=C_MAYBE).next_to(x, DOWN, buff=0.4)
            yes = pill("yes", C_NO, font_size=28)
            no = pill("no", C_FP, font_size=28)
            yn = VGroup(yes, no).arrange(RIGHT, buff=0.4).next_to(q, DOWN, buff=0.5)
            self.play(FadeIn(x, shift=LEFT))
            self.play(Write(q))
            self.play(FadeIn(yn, shift=UP * 0.2))
            self.play(Indicate(words[3], color=C_MAYBE), Indicate(yes))

        with self.say("prob_3"):
            self.play(FadeOut(VGroup(blob, s_lbl, x, q, yn)), run_time=0.5)
            cells = VGroup(*[Square(1.4, stroke_color=C_ITEM) for _ in fruits]).arrange(RIGHT, buff=0)
            cells.move_to(UP * 1.4)
            self.play(Create(cells), *[words[i].animate.move_to(cells[i]) for i in range(8)])
            query = pill("lemon ?", C_MAYBE, font_size=28).next_to(cells, UP, buff=0.35).align_to(cells, LEFT)
            ptr = Arrow(UP * 0.6, ORIGIN, color=C_MAYBE, buff=0).next_to(cells[0], DOWN, buff=0.1)
            self.play(FadeIn(query), FadeIn(ptr), run_time=0.5)
            for i in range(8):
                self.play(ptr.animate.next_to(cells[i], DOWN, buff=0.1),
                          cells[i].animate.set_fill(C_FP, 0.25), run_time=0.3)
            nope = pill("no", C_FP, font_size=28).next_to(cells, RIGHT, buff=0.3)
            self.play(FadeIn(nope))

        with self.say("prob_4"):
            ax = Axes(x_range=[0, 10], y_range=[0, 10], x_length=4.5, y_length=2.2, tips=True,
                      axis_config={"include_numbers": False, "color": C_DIM})
            ax.move_to(DOWN * 1.1)
            xl = Text("list size", font_size=22, color=C_DIM).next_to(ax.x_axis, DOWN, buff=0.1)
            yl = Text("time", font_size=22, color=C_DIM).next_to(ax.y_axis, LEFT, buff=0.1)
            line = ax.plot(lambda v: v * 0.95, x_range=[0, 10], color=C_FP)
            self.play(Create(ax), FadeIn(xl), FadeIn(yl))
            self.play(Create(line), run_time=1.5)

        with self.say("prob_5"):
            self.play(*[FadeOut(m) for m in (cells, words, query, ptr, nope, ax, xl, yl, line)], run_time=0.5)
            # Bucket assignment chosen by hand to look like a hash table.
            slots = {0: "kiwi", 2: "plum", 3: "fig", 4: "apple", 5: "mango", 6: "lime", 7: "date", 1: "pear"}
            buckets = VGroup(*[Rectangle(width=2.6, height=0.5, stroke_color=C_ITEM) for _ in range(8)])
            buckets.arrange(DOWN, buff=0).move_to(RIGHT * 3 + UP * 0.1)
            idx = VGroup(*[Text(str(i), font_size=20, color=C_DIM).next_to(buckets[i], LEFT, buff=0.15)
                           for i in range(8)])
            stored = VGroup(*[Text(slots[i], font_size=24).move_to(buckets[i]) for i in range(8)])
            self.play(Create(buckets), FadeIn(idx), FadeIn(stored))
            qf = pill("fig", C_MAYBE, font_size=30).move_to(LEFT * 5 + UP * 0.1)
            hbox = labeled_box("hash( )", None, C_FILTER, width=1.8, height=0.9, font_size=28).move_to(LEFT * 2.2 + UP * 0.1)
            a1 = Arrow(qf.get_right(), hbox.get_left(), color=C_MAYBE)
            a2 = Arrow(hbox.get_right(), buckets[3].get_left() + LEFT * 0.35, color=C_MAYBE)
            three = Text("3", font_size=26, color=C_MAYBE).next_to(a2, UP, buff=0.05)
            self.play(FadeIn(qf), GrowArrow(a1), FadeIn(hbox))
            self.play(GrowArrow(a2), FadeIn(three))
            self.play(buckets[3].animate.set_fill(C_NO, 0.35), Indicate(stored[3], color=C_NO))

        with self.say("prob_6"):
            box = SurroundingRectangle(stored, color=C_FP, buff=0.12)
            note = Text("stores every item in full", font_size=26, color=C_FP).next_to(buckets, DOWN, buff=0.3)
            self.play(Create(box), Write(note))

        with self.say("prob_7"):
            self.clear_all(0.5)
            url = Text("https://www.example.com/articles/2024/how-filters-work",
                       font=MONO, font_size=26).move_to(UP * 2)
            brace = Brace(url, DOWN, color=C_DIM)
            b_lbl = Text("≈ 60 bytes", font_size=26, color=C_DIM).next_to(brace, DOWN, buff=0.1)
            times = Text("× 1,000,000,000", font_size=34).next_to(b_lbl, DOWN, buff=0.4)
            total = Text("≈ 60 GB", font_size=60, color=C_FP, weight=BOLD).next_to(times, DOWN, buff=0.35)
            self.play(Write(url), run_time=1.2)
            self.play(GrowFromCenter(brace), FadeIn(b_lbl))
            self.play(FadeIn(times, shift=UP * 0.2))
            self.play(FadeIn(total, scale=1.4))

        with self.say("prob_8"):
            self.play(*[FadeOut(m) for m in (url, brace, b_lbl, times)], run_time=0.4)
            ram = Rectangle(width=2.2, height=1.4, stroke_color=C_NO).move_to(LEFT * 4 + UP * 0.3)
            ram_l = Text("memory", font_size=24, color=C_NO).next_to(ram, UP, buff=0.15)
            block = Rectangle(width=4, height=2.6, stroke_color=C_FP, fill_color=C_FP, fill_opacity=0.25)
            block.move_to(LEFT * 1 + UP * 0.3)
            self.play(Create(ram), FadeIn(ram_l), total.animate.scale(0.6).move_to(block),
                      FadeIn(block))
            self.play(VGroup(block, total).animate.move_to(ram), run_time=0.8)
            x_mark = cross_mark(scale=1.8).move_to(ram)
            self.play(Wiggle(VGroup(block, total)), FadeIn(x_mark))
            disk = database_icon(BLUE_D, "disk / another machine", scale=1.2).move_to(RIGHT * 4 + UP * 0.3)
            self.play(FadeIn(disk), FadeOut(x_mark),
                      VGroup(block, total).animate.scale(0.45).move_to(disk[1]), run_time=1)

        with self.say("prob_9"):
            self.clear_all(0.4)
            data = [("memory", 2.0, "~0.1 µs", C_NO),
                    ("SSD", 5.0, "~100 µs", C_MAYBE),
                    ("network", 5.7, "~500 µs", C_FP)]
            bars = VGroup()
            for name, w, lat, col in data:
                lbl = Text(name, font_size=28)
                bar = Rectangle(width=w * 1.25, height=0.6, stroke_width=0, fill_color=col, fill_opacity=0.8)
                val = Text(lat, font_size=24)
                bars.add(VGroup(lbl, bar, val))
            for row in bars:
                row[0].move_to(LEFT * 5).align_to(LEFT * 6, LEFT)
                row[1].next_to(LEFT * 3.8, RIGHT, buff=0)
                row[2].next_to(row[1], RIGHT, buff=0.2)
            bars.arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to(UP * 0.4)
            for row in bars:
                row[1].align_to(bars[0][1], LEFT)
                row[2].next_to(row[1], RIGHT, buff=0.2)
            ttl = Text("time per lookup (log scale)", font_size=26, color=C_DIM).next_to(bars, UP, buff=0.5)
            self.play(FadeIn(ttl))
            for row in bars:
                self.play(FadeIn(row[0]), GrowFromEdge(row[1], LEFT), FadeIn(row[2]), run_time=0.8)
            k = Text("1,000× slower or worse", font_size=32, color=C_FP).next_to(bars, DOWN, buff=0.45)
            self.play(Write(k))

        with self.say("prob_10"):
            self.clear_all(0.4)
            q = Text("What if we could answer most questions\nwithout touching the full data?",
                     font_size=40, line_spacing=1.2, t2c={"without": C_FILTER})
            self.play(Write(q), run_time=2)
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The key idea")

        with self.say("idea_1"):
            give = VGroup(Text("give up", font_size=30, color=C_DIM),
                          pill("a little certainty", C_FP, font_size=30)).arrange(DOWN, buff=0.3)
            save = VGroup(Text("to save", font_size=30, color=C_DIM),
                          pill("a LOT of space", C_NO, font_size=48)).arrange(DOWN, buff=0.3)
            VGroup(give, save).arrange(RIGHT, buff=2.2).move_to(UP * 0.3)
            arr = Arrow(give.get_right(), save.get_left(), color=WHITE)
            self.play(FadeIn(give, shift=RIGHT))
            self.play(GrowArrow(arr), FadeIn(save, scale=0.6))

        with self.say("idea_2"):
            self.clear_all(0.4)
            rng = random.Random(3)
            names = ["apple", "kiwi", "fig", "lime", "pear", "plum", "date", "mango", "yuzu",
                     "lemon", "grape", "melon", "peach", "guava", "olive", "cherry"]
            words = VGroup(*[Text(n, font_size=22) for n in names]).arrange_in_grid(rows=4, cols=4, buff=(0.35, 0.35))
            blob = Ellipse(width=words.width + 1.2, height=words.height + 1.2,
                           stroke_color=C_ITEM, fill_color=C_ITEM, fill_opacity=0.12)
            big = VGroup(blob, words).move_to(LEFT * 3.6 + UP * 0.2)
            s_lbl = Text("the set", font_size=26, color=C_ITEM).next_to(blob, UP, buff=0.15)
            filt = labeled_box("filter", None, C_FILTER, width=2.8, height=2.4).move_to(RIGHT * 3.8 + UP * 0.2)
            filt[1].next_to(filt[0], UP, buff=0.15)  # title above the box
            arr = Arrow(blob.get_right(), filt[0].get_left(), color=WHITE)
            self.play(FadeIn(big), FadeIn(s_lbl))
            self.play(GrowArrow(arr), Create(filt[0]), Write(filt[1]))

        with self.say("idea_3"):
            picks = [0, 5, 9, 13]
            fps = VGroup(*[Text(format(rng.getrandbits(8), "08b"), font=MONO, font_size=24, color=C_FILTER)
                           for _ in picks]).arrange(DOWN, buff=0.22).move_to(filt[0])
            anims = [ReplacementTransform(words[i].copy(), fps[j]) for j, i in enumerate(picks)]
            self.play(LaggedStart(*anims, lag_ratio=0.3, run_time=2.5))
            note = Text("small fingerprints, not the items", font_size=24, color=C_DIM)
            note.next_to(filt[0], DOWN, buff=0.3)
            self.play(FadeIn(note))

        with self.say("idea_4"):
            self.clear_all(0.4)
            q = pill("x", C_ITEM, font_size=40).move_to(LEFT * 5.2 + UP * 0.3)
            f = filter_icon(scale=1.5).move_to(LEFT * 1.8 + UP * 0.3)
            a0 = Arrow(q.get_right(), f[0].get_left(), color=WHITE)
            up_end = RIGHT * 1.6 + UP * 1.6
            dn_end = RIGHT * 1.6 + DOWN * 1.0
            a_up = Arrow(f[0].get_right(), up_end, color=C_NO)
            a_dn = Arrow(f[0].get_right(), dn_end, color=C_MAYBE)
            self.play(FadeIn(q), FadeIn(f))
            self.play(GrowArrow(a0))
            self.play(GrowArrow(a_up), GrowArrow(a_dn))

        with self.say("idea_5"):
            no = pill("Definitely NOT in the set", C_NO, font_size=30).next_to(up_end, RIGHT, buff=0.15)
            no_sub = VGroup(check_mark(scale=0.6), Text("always correct", font_size=24, color=C_NO))
            no_sub.arrange(RIGHT, buff=0.2).next_to(no, DOWN, buff=0.15)
            self.play(FadeIn(no, shift=RIGHT * 0.3))
            self.play(FadeIn(no_sub))

        with self.say("idea_6"):
            may = pill("Probably in the set", C_MAYBE, font_size=30).next_to(dn_end, RIGHT, buff=0.15)
            may_sub = Text("usually correct, not always", font_size=24, color=C_MAYBE).next_to(may, DOWN, buff=0.15)
            self.play(FadeIn(may, shift=RIGHT * 0.3))
            self.play(FadeIn(may_sub))

        with self.say("idea_7"):
            self.clear_all(0.4)
            cw, ch = 3.6, 1.3
            grid = VGroup(*[Rectangle(width=cw, height=ch, stroke_color=C_DIM) for _ in range(4)])
            grid.arrange_in_grid(rows=2, cols=2, buff=0).move_to(RIGHT * 1.3 + DOWN * 0.3)
            col_h = VGroup(Text("actually in S", font_size=24), Text("actually NOT in S", font_size=24))
            for i, t in enumerate(col_h):
                t.next_to(grid[i], UP, buff=0.2)
            row_h = VGroup(Text("filter says\n“probably”", font_size=24, color=C_MAYBE, line_spacing=1),
                           Text("filter says\n“definitely not”", font_size=24, color=C_NO, line_spacing=1))
            for i, t in enumerate(row_h):
                t.next_to(grid[i * 2], LEFT, buff=0.3)
            ok1 = Text("correct", font_size=28, color=C_NO).move_to(grid[0])
            fp = VGroup(Text("FALSE POSITIVE", font_size=28, color=C_FP, weight=BOLD),
                        Text("(rare)", font_size=22, color=C_FP)).arrange(DOWN, buff=0.1).move_to(grid[1])
            ok2 = Text("correct", font_size=28, color=C_NO).move_to(grid[3])
            self.play(Create(grid), FadeIn(col_h), FadeIn(row_h))
            self.play(FadeIn(ok1), FadeIn(ok2))
            self.play(grid[1].animate.set_fill(C_FP, 0.2), FadeIn(fp, scale=1.2))

        with self.say("idea_8"):
            fn = Text("false negative", font_size=28, color=C_DIM).move_to(grid[2]).shift(UP * 0.22)
            strike = Line(fn.get_left(), fn.get_right(), color=C_FP, stroke_width=5)
            never = Text("NEVER", font_size=28, color=C_NO, weight=BOLD).next_to(fn, DOWN, buff=0.1)
            self.play(FadeIn(fn))
            self.play(Create(strike), FadeIn(never, scale=1.4))

        with self.say("idea_9"):
            self.play(Circumscribe(VGroup(grid[0], row_h[0], col_h[0]), color=C_MAYBE, run_time=1.5))
            self.play(Indicate(ok1, color=C_MAYBE))

        with self.say("idea_10"):
            self.clear_all(0.4)
            src = VGroup(*[Dot(radius=0.09, color=WHITE) for _ in range(5)]).arrange(DOWN, buff=0.15)
            src_l = Text("queries", font_size=24).next_to(src, DOWN, buff=0.2)
            source = VGroup(src, src_l).move_to(LEFT * 5.6 + DOWN * 0.3)
            f = filter_icon(scale=1.4, label="filter\nfast, in memory").move_to(LEFT * 1.8 + DOWN * 0.3)
            db = database_icon(BLUE_D, "full data\nslow, exact", scale=1.1).move_to(RIGHT * 4.2 + DOWN * 0.3)
            inst = Text("answered instantly: “no”", font_size=24, color=C_NO).move_to(LEFT * 1.8 + UP * 2.6)
            a1 = Arrow(source.get_right(), f[0].get_left(), color=C_DIM)
            a2 = Arrow(f[0].get_right(), db[1].get_left(), color=C_MAYBE)
            a2_l = Text("maybe", font_size=24, color=C_MAYBE).next_to(a2, UP, buff=0.1)
            a3 = Arrow(f[0].get_top(), inst.get_bottom(), color=C_NO)
            self.play(FadeIn(source), FadeIn(f), FadeIn(db))
            self.play(GrowArrow(a1), GrowArrow(a2), FadeIn(a2_l))
            self.play(GrowArrow(a3), FadeIn(inst))

        with self.say("idea_11"):
            n, maybes = 12, {3, 8}
            flow = VGroup(*[Dot(radius=0.1, color=WHITE).move_to(source[0]) for _ in range(n)])
            self.add(flow)
            fc = f[0].get_center()
            anims = []
            for i, d in enumerate(flow):
                if i in maybes:
                    end = db[1].get_center() + UP * 0.25 * (1 if i == 3 else -1)
                    anims.append(travel(d, [source[0].get_center(), fc, end], C_MAYBE))
                else:
                    end = inst.get_bottom() + DOWN * 0.45 + RIGHT * (i - 5.5) * 0.28
                    anims.append(travel(d, [source[0].get_center(), fc, end], C_NO))
            self.play(LaggedStart(*anims, lag_ratio=0.25))

        with self.say("idea_12"):
            count = VGroup(Text("slow checks:", font_size=30), Text("12", font_size=36, color=C_FP),
                           Text("→", font_size=36), Text("2", font_size=36, color=C_NO, weight=BOLD))
            count.arrange(RIGHT, buff=0.3).move_to(RIGHT * 3.8 + UP * 2.4)
            self.play(FadeIn(count[:3]))
            self.play(FadeIn(count[3], scale=1.6))
        self.clear_all()


# ======================================================================
class S04How(NarratedScene):
    N = 16
    ITEMS = {"cat": [1, 6, 11], "dog": [3, 6, 13], "fox": [8, 11, 15],
             "owl": [3, 8, 10], "bee": [1, 13, 15]}

    def make_bits(self):
        cells = VGroup()
        for i in range(self.N):
            sq = Square(0.62, stroke_color=C_DIM, fill_color=C_ITEM, fill_opacity=0)
            tx = Text("0", font=MONO, font_size=28, color=C_DIM).move_to(sq)
            cells.add(VGroup(sq, tx))
        cells.arrange(RIGHT, buff=0).move_to(DOWN * 0.4)
        idx = VGroup(*[Text(str(i), font_size=16, color=C_DIM).next_to(cells[i], DOWN, buff=0.1)
                       for i in range(self.N)])
        return cells, idx

    def word_arrows(self, word, positions, color):
        return VGroup(*[Arrow(word.get_bottom(), self.cells[p].get_top(), buff=0.12,
                              color=color, stroke_width=4, max_tip_length_to_length_ratio=0.08)
                        for p in positions])

    def set_bits(self, positions):
        anims = []
        for p in positions:
            sq, tx = self.cells[p]
            if self.bits[p] == 0:
                self.bits[p] = 1
                anims += [sq.animate.set_fill(C_ITEM, 0.55).set_stroke(C_ITEM),
                          Transform(tx, Text("1", font=MONO, font_size=28, color=WHITE).move_to(tx))]
            else:
                anims.append(Indicate(sq, color=C_ITEM))
        return anims

    def add_item(self, name, slot, run_time=1.0):
        word = pill(name, C_ITEM, font_size=30).move_to(UP * 2.2)
        arrows = self.word_arrows(word, self.ITEMS[name], C_ITEM)
        self.play(FadeIn(word, shift=DOWN * 0.3), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=run_time)
        self.play(*self.set_bits(self.ITEMS[name]), run_time=0.7)
        small = Text(name, font_size=24, color=C_ITEM).move_to(slot)
        self.play(FadeOut(arrows), ReplacementTransform(word, small), run_time=0.6)
        return small

    def query(self, name):
        word = pill(name + " ?", C_MAYBE, font_size=30).move_to(UP * 2.2)
        arrows = self.word_arrows(word, self.ITEMS[name], C_MAYBE)
        self.play(FadeIn(word, shift=DOWN * 0.3), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=0.9)
        boxes = VGroup(*[SurroundingRectangle(self.cells[p], buff=0.03,
                                              color=C_MAYBE if self.bits[p] else C_NO, stroke_width=6)
                         for p in self.ITEMS[name]])
        self.play(Create(boxes), run_time=0.6)
        return word, arrows, boxes

    def construct(self):
        self.section_title(3, "How can this work?")
        self.bits = [0] * self.N

        with self.say("how_1"):
            hdr = self.header("A toy filter")
            big = Text("big set", font_size=40, color=C_ITEM)
            tiny = Text("tiny summary", font_size=28, color=C_FILTER)
            qm = Text("?", font_size=72, color=C_MAYBE)
            intro = VGroup(big, Arrow(LEFT, RIGHT), tiny, qm).arrange(RIGHT, buff=0.4).move_to(UP * 0.3)
            self.play(FadeIn(hdr), FadeIn(big))
            self.play(GrowArrow(intro[1]), FadeIn(tiny, scale=0.5))
            self.play(FadeIn(qm, scale=1.5))

        with self.say("how_2"):
            self.cells, idx = self.make_bits()
            self.play(FadeOut(intro), run_time=0.4)
            self.play(LaggedStartMap(FadeIn, self.cells, lag_ratio=0.05), FadeIn(idx), run_time=1.5)

        with self.say("how_3"):
            demo = pill("any item", C_ITEM, font_size=28).move_to(LEFT * 4.5 + UP * 2.2)
            hb = labeled_box("hash", None, C_FILTER, width=1.6, height=0.8, font_size=26).move_to(LEFT * 1.5 + UP * 2.2)
            pos = Text("position 9", font_size=26, color=C_FILTER).move_to(RIGHT * 1.6 + UP * 2.2)
            a1 = Arrow(demo.get_right(), hb.get_left(), buff=0.1)
            a2 = Arrow(hb.get_right(), pos.get_left(), buff=0.1)
            a3 = Arrow(pos.get_bottom(), self.cells[9].get_top(), buff=0.1, color=C_FILTER)
            self.play(FadeIn(demo), GrowArrow(a1), FadeIn(hb))
            self.play(GrowArrow(a2), FadeIn(pos))
            self.play(GrowArrow(a3), Indicate(self.cells[9], color=C_FILTER))
            self.play(FadeOut(VGroup(demo, hb, pos, a1, a2, a3)), run_time=0.5)

        added_lbl = Text("added:", font_size=24, color=C_DIM).move_to(LEFT * 5.8 + UP * 2.6)
        slots = [added_lbl.get_center() + DOWN * (0.45 * (k + 1)) for k in range(3)]
        with self.say("how_4"):
            self.play(FadeIn(added_lbl), run_time=0.3)
            self.add_item("cat", slots[0], run_time=1.5)

        with self.say("how_5"):
            self.add_item("dog", slots[1], run_time=0.6)
            self.add_item("fox", slots[2], run_time=0.6)

        result_pos = RIGHT * 4.3 + UP * 2.2

        with self.say("how_6"):
            note = Text("query: hash the same way, check the bits", font_size=26, color=C_MAYBE)
            note.move_to(UP * 1.2)
            self.play(Write(note))

        with self.say("how_7"):
            self.play(FadeOut(note), run_time=0.3)
            w, a, b = self.query("dog")
            res = pill("probably yes", C_MAYBE, font_size=28).move_to(result_pos)
            self.play(FadeIn(res, shift=LEFT * 0.2))
            self.wait(0.8)
            self.play(FadeOut(VGroup(w, a, b, res)), run_time=0.5)

        with self.say("how_8"):
            w, a, b = self.query("owl")
            self.play(Indicate(self.cells[10], color=C_NO, scale_factor=1.3))
            res = pill("definitely not", C_NO, font_size=28).move_to(result_pos)
            self.play(FadeIn(res, shift=LEFT * 0.2))
            self.wait(0.8)
            self.play(FadeOut(VGroup(w, a, b, res)), run_time=0.5)

        with self.say("how_9"):
            w, a, b = self.query("bee")
            owners = VGroup(*[Text(n, font_size=20, color=C_ITEM).next_to(idx[p], DOWN, buff=0.12)
                              for n, p in (("cat", 1), ("dog", 13), ("fox", 15))])
            self.play(LaggedStartMap(FadeIn, owners, shift=UP * 0.2, lag_ratio=0.3))

        with self.say("how_10"):
            res = pill("probably yes", C_MAYBE, font_size=28).move_to(result_pos)
            self.play(FadeIn(res, shift=LEFT * 0.2))
            stamp = Text("FALSE POSITIVE", font_size=40, color=C_FP, weight=BOLD).rotate(0.12)
            stamp.next_to(res, DOWN, buff=0.35)
            self.play(FadeIn(stamp, scale=1.8))
            self.wait(1)
            self.play(FadeOut(VGroup(w, a, b, res, stamp, owners)), run_time=0.5)

        with self.say("how_11"):
            rule = VGroup(Text("0", font=MONO, font_size=34, color=C_DIM), Text("→", font_size=34),
                          Text("1", font=MONO, font_size=34, color=C_ITEM),
                          Text("  never back to 0", font_size=28, color=C_DIM)).arrange(RIGHT, buff=0.2)
            rule.move_to(UP * 2.0)
            self.play(FadeIn(rule, shift=DOWN * 0.2))
            safe = Text("added items can't be missed → no false negatives", font_size=26, color=C_NO)
            safe.next_to(self.cells, DOWN, buff=0.8)
            self.play(Write(safe))

        with self.say("how_12"):
            self.play(FadeOut(safe), run_time=0.3)
            shared = VGroup(*[SurroundingRectangle(self.cells[p], buff=0.03, color=C_FP, stroke_width=6)
                              for p in (6, 11)])
            lbls = VGroup(Text("cat + dog", font_size=20, color=C_FP).next_to(idx[6], DOWN, buff=0.12),
                          Text("cat + fox", font_size=20, color=C_FP).next_to(idx[11], DOWN, buff=0.12))
            self.play(Create(shared), FadeIn(lbls))
            ov = Text("shared bits → false positives", font_size=28, color=C_FP).next_to(lbls, DOWN, buff=0.35)
            self.play(Write(ov))

        with self.say("how_13"):
            self.clear_all(0.5)
            t = Text("Real filters: smarter layouts,\nsame principle.", font_size=44, line_spacing=1.2,
                     t2c={"same principle.": C_FILTER})
            self.play(Write(t))
        self.clear_all()


# ======================================================================
class S05Tradeoff(NarratedScene):
    def construct(self):
        self.section_title(4, "Memory vs. accuracy")
        hdr = self.header("You choose the trade-off")

        with self.say("trade_1"):
            more = pill("more memory", C_ITEM, font_size=34)
            fewer = pill("fewer false positives", C_NO, font_size=34)
            VGroup(more, fewer).arrange(RIGHT, buff=1.8).move_to(UP * 0.3)
            arr = Arrow(more.get_right(), fewer.get_left())
            self.play(FadeIn(hdr), FadeIn(more))
            self.play(GrowArrow(arr), FadeIn(fewer))

        with self.say("trade_2"):
            self.play(FadeOut(VGroup(more, fewer, arr)), run_time=0.4)
            ax = Axes(x_range=[0, 24, 4], y_range=[-5, 0, 1], x_length=8.5, y_length=4.2, tips=False,
                      axis_config={"include_numbers": False, "color": C_DIM})
            ax.move_to(RIGHT * 0.6 + UP * 0.1)
            xt = VGroup(*[Text(str(v), font_size=20, color=C_DIM).next_to(ax.c2p(v, -5), DOWN, buff=0.15)
                          for v in range(0, 25, 4)])
            ylabels = ["100%", "10%", "1%", "0.1%", "0.01%", "0.001%"]
            yt = VGroup(*[Text(s, font_size=20, color=C_DIM).next_to(ax.c2p(0, -k), LEFT, buff=0.15)
                          for k, s in enumerate(ylabels)])
            xl = Text("bits per item", font_size=26).next_to(xt, DOWN, buff=0.15)
            yl = Text("false positive rate", font_size=26).rotate(PI / 2).next_to(yt, LEFT, buff=0.2)
            self.play(Create(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), FadeIn(yl))
            # Ideal Bloom filter: bits/item = 1.44 * log2(1/p)  =>  log10(p) = -b / 4.785
            curve = ax.plot(lambda b: -b / 4.785, x_range=[0, 23.9], color=C_FILTER, stroke_width=5)
            self.play(Create(curve), run_time=2)

        def mark(bits, label, dir=DL):
            p = ax.c2p(bits, -bits / 4.785)
            dot = Dot(p, color=C_MAYBE, radius=0.1)
            h = DashedLine(ax.c2p(0, -bits / 4.785), p, color=C_MAYBE, stroke_width=2)
            v = DashedLine(ax.c2p(bits, -5), p, color=C_MAYBE, stroke_width=2)
            t = Text(label, font_size=24, color=C_MAYBE).next_to(dot, dir, buff=0.08)
            return VGroup(h, v, dot, t)

        with self.say("trade_3"):
            m10 = mark(9.57, "≈10 bits → 1 in 100")
            self.play(Create(m10[:2]), FadeIn(m10[2], scale=2))
            self.play(Write(m10[3]))

        with self.say("trade_4"):
            p1, p2 = ax.c2p(9.57, -2), ax.c2p(14.36, -3)
            step_h = Arrow(p1 + DOWN * 0.05, [p2[0], p1[1], 0] + DOWN * 0.05, buff=0, color=C_ITEM)
            step_v = Arrow([p2[0], p1[1], 0], p2, buff=0, color=C_NO)
            s1 = Text("+5 bits", font_size=22, color=C_ITEM).next_to(step_h, DOWN, buff=0.1)
            s2 = Text("÷10", font_size=24, color=C_NO).next_to(step_v, RIGHT, buff=0.1)
            self.play(GrowArrow(step_h), FadeIn(s1))
            self.play(GrowArrow(step_v), FadeIn(s2))

        with self.say("trade_5"):
            self.play(FadeOut(VGroup(step_h, step_v, s1, s2)), run_time=0.3)
            m15 = mark(14.36, "15 bits → 1 in 1,000")
            m20 = mark(19.14, "20 bits → 1 in 10,000")
            self.play(Create(m15[:2]), FadeIn(m15[2:]))
            self.play(Create(m20[:2]), FadeIn(m20[2:]))

        with self.say("trade_6"):
            self.clear_all(0.4)
            hdr = self.header("1 billion web addresses")
            base = DOWN * 2.1
            b1 = Rectangle(width=2.2, height=4.2, stroke_width=0, fill_color=C_FP, fill_opacity=0.75)
            b1.move_to(base + LEFT * 2.5, aligned_edge=DOWN)
            l1 = Text("exact set", font_size=26).next_to(b1, DOWN, buff=0.15)
            v1 = Text("≈ 60 GB", font_size=32, weight=BOLD).move_to(b1)
            self.play(FadeIn(hdr), FadeIn(l1))
            self.play(GrowFromEdge(b1, DOWN), run_time=1.2)
            self.play(FadeIn(v1))

        with self.say("trade_7"):
            b2 = Rectangle(width=2.2, height=4.2 * 1.2 / 60, stroke_width=0, fill_color=C_NO, fill_opacity=0.9)
            b2.move_to(base + RIGHT * 2.5, aligned_edge=DOWN)
            l2 = Text("filter (1% FP)", font_size=26).next_to(b2, DOWN, buff=0.15)
            v2 = Text("≈ 1.2 GB", font_size=32, weight=BOLD, color=C_NO).next_to(b2, UP, buff=0.2)
            self.play(FadeIn(l2), GrowFromEdge(b2, DOWN))
            self.play(FadeIn(v2, shift=UP * 0.2))

        with self.say("trade_8"):
            x50 = Text("≈ 50× smaller", font_size=44, color=C_NO, weight=BOLD).move_to(RIGHT * 2.5 + UP * 1.2)
            ram = SurroundingRectangle(VGroup(b2, v2, l2), color=C_NO, buff=0.2)
            ram_l = Text("fits in memory", font_size=22, color=C_NO).next_to(ram, RIGHT, buff=0.15)
            self.play(FadeIn(x50, scale=1.3))
            self.play(Create(ram), FadeIn(ram_l))

        with self.say("trade_9"):
            self.clear_all(0.4)
            small = pill("cat", C_ITEM, font_size=32).move_to(LEFT * 4 + UP * 1.4)
            doc = VGroup(file_icon(BLUE_D, scale=1.6), Text("a 5 MB document", font_size=24))
            doc[1].next_to(doc[0], DOWN, buff=0.15)
            doc.move_to(LEFT * 4 + DOWN * 1.2)
            same = pill("≈ 10 bits each", C_FILTER, font_size=34).move_to(RIGHT * 3 + UP * 0.1)
            a1 = Arrow(small.get_right(), same.get_left(), color=C_DIM)
            a2 = Arrow(doc.get_right(), same.get_left(), color=C_DIM)
            self.play(FadeIn(small), FadeIn(doc))
            self.play(GrowArrow(a1), GrowArrow(a2), FadeIn(same))
        self.clear_all()


# ======================================================================
class S06Family(NarratedScene):
    def construct(self):
        self.section_title(5, "A family of filters")
        specs = [("Bloom", "1970 · the classic"),
                 ("Counting Bloom", "supports deletes"),
                 ("Cuckoo", "deletes · fast lookups"),
                 ("Quotient", "resizable · mergeable"),
                 ("Xor", "static · compact"),
                 ("Ribbon", "static · very compact"),
                 ("Binary Fuse", "static · very compact")]
        cards = VGroup(*[labeled_box(n, s, C_FILTER, width=3.2, height=1.5, font_size=28) for n, s in specs])
        top = VGroup(*cards[:4]).arrange(RIGHT, buff=0.25)
        bot = VGroup(*cards[4:]).arrange(RIGHT, buff=0.25)
        VGroup(top, bot).arrange(DOWN, buff=0.5).move_to(UP * 0.2)

        def focus(ids, color=C_MAYBE):
            anims = []
            for i, c in enumerate(cards):
                on = i in ids
                anims.append(c[0].animate.set_stroke(color if on else C_DIM, width=6 if on else 2)
                             .set_fill(color if on else C_FILTER, 0.25 if on else 0.05))
                anims.append(c[1].animate.set_opacity(1 if on else 0.35))
            return anims

        with self.say("fam_1"):
            self.play(LaggedStartMap(FadeIn, cards, shift=UP * 0.3, lag_ratio=0.15, run_time=2.5))

        with self.say("fam_2"):
            self.play(*focus({0}))

        with self.say("fam_3"):
            self.play(*focus({1, 2}))

        with self.say("fam_4"):
            self.play(*focus({3}))

        with self.say("fam_5"):
            self.play(*focus({4, 5, 6}))

        with self.say("fam_6"):
            center = pill("x ∈ S ?", C_MAYBE, font_size=48).move_to(DOWN * 0.1)
            self.play(top.animate.shift(UP * 0.9), bot.animate.shift(DOWN * 0.9), run_time=0.8)
            anims = []
            for c in cards:
                anims.append(c[0].animate.set_stroke(C_FILTER, width=3).set_fill(C_FILTER, 0.15))
                anims.append(c[1].animate.set_opacity(1))
            self.play(*anims, run_time=0.6)
            self.play(FadeIn(center, scale=1.5))
            lines = VGroup(*[Line(center.get_center(), c[0].get_center(), color=C_DIM, stroke_width=2)
                             for c in cards])
            for ln, c in zip(lines, cards):
                ln.put_start_and_end_on(
                    ln.get_start() + (ln.get_end() - ln.get_start()) * 0.25,
                    ln.get_end() - (ln.get_end() - ln.get_start()) * 0.4)
            self.play(Create(lines))

        with self.say("fam_7"):
            self.clear_all(0.5)
            nxt = Text("Coming up in this series", font_size=40, weight=BOLD).move_to(UP * 1.8)
            series = VGroup(*[Text(f"• {n} filter", font_size=30) for n in
                              ("Bloom", "Cuckoo", "Quotient", "Xor & Binary Fuse", "Ribbon")])
            series.arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(nxt, DOWN, buff=0.5)
            self.play(Write(nxt))
            self.play(LaggedStartMap(FadeIn, series, shift=RIGHT * 0.2, lag_ratio=0.2))
        self.clear_all()


# ======================================================================
class S07ProsCons(NarratedScene):
    def construct(self):
        self.section_title(6, "Pros and cons")
        pros = ["Tiny memory: 8–20 bits per item", "Very fast queries", "No false negatives",
                "Tunable accuracy", "Small and easy to share"]
        cons = ["False positives", "Can't list the items", "No values attached",
                "Limited deletes and growth", "Size must be planned"]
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

        for i in range(5):
            with self.say(f"pc_{i + 2}"):
                self.play(FadeIn(prow[i], shift=RIGHT * 0.3))
                self.play(Indicate(prow[i][1], color=C_NO, scale_factor=1.05))

        for i in range(5):
            with self.say(f"pc_{i + 7}"):
                self.play(FadeIn(crow[i], shift=RIGHT * 0.3))
                self.play(Indicate(crow[i][1], color=C_FP, scale_factor=1.05))
        self.wait(1)
        self.clear_all()


# ======================================================================
class S08Uses(NarratedScene):
    def construct(self):
        self.section_title(7, "Where filters shine")

        with self.say("use_1"):
            areas = ["Databases", "CDNs", "Web browsers", "Networking", "Security", "Big data"]
            tags = VGroup(*[pill(a, C_FILTER, font_size=30) for a in areas])
            tags.arrange_in_grid(rows=2, cols=3, buff=(0.6, 0.6)).move_to(UP * 0.3)
            self.play(LaggedStartMap(FadeIn, tags, scale=0.7, lag_ratio=0.15, run_time=2))

        # ---- Databases (LSM trees)
        with self.say("use_2"):
            self.play(FadeOut(tags), run_time=0.4)
            hdr = self.header("Databases: Cassandra, RocksDB, HBase…")
            mem_band = Rectangle(width=12.5, height=1.8, stroke_color=C_NO, fill_color=C_NO, fill_opacity=0.06)
            mem_band.move_to(UP * 1.2)
            disk_band = Rectangle(width=12.5, height=2.1, stroke_color=BLUE_D, fill_color=BLUE_D, fill_opacity=0.06)
            disk_band.move_to(DOWN * 1.35)
            mem_l = Text("memory", font_size=22, color=C_NO).next_to(mem_band, UP, buff=0.05).align_to(mem_band, RIGHT)
            disk_l = Text("disk", font_size=22, color=BLUE_C).next_to(disk_band, UP, buff=0.05).align_to(disk_band, RIGHT)
            xs = [-3.6, -1.2, 1.2, 3.6, 6.0]
            files = VGroup(*[file_icon(BLUE_C, f"file {i + 1}", scale=1.1).move_to([x - 1.2, -1.35, 0])
                             for i, x in enumerate(xs)])
            self.play(FadeIn(hdr), Create(disk_band), FadeIn(disk_l))
            self.play(LaggedStartMap(FadeIn, files, shift=UP * 0.2, lag_ratio=0.15))

        with self.say("use_3"):
            filts = VGroup(*[filter_icon(scale=0.75, label=None).move_to([f.get_x(), 1.2, 0]) for f in files])
            links = VGroup(*[DashedLine(filts[i].get_bottom(), files[i].get_top(), color=C_DIM, stroke_width=2)
                             for i in range(5)])
            self.play(Create(mem_band), FadeIn(mem_l))
            self.play(LaggedStartMap(FadeIn, filts, lag_ratio=0.15), Create(links))

        with self.say("use_4"):
            q = pill("find key 42", C_MAYBE, font_size=26).move_to(LEFT * 4.6 + UP * 2.6)
            self.play(FadeIn(q, shift=RIGHT * 0.3), hdr.animate.set_opacity(0))
            answers = []
            for i, f in enumerate(filts):
                maybe = i == 2
                col = C_MAYBE if maybe else C_NO
                lbl = Text("maybe" if maybe else "no", font_size=22, color=col).next_to(f, UP, buff=0.12)
                answers.append(lbl)
                self.play(f[0].animate.set_fill(col, 0.7).set_stroke(col), FadeIn(lbl), run_time=0.45)
            read = Arrow(filts[2].get_bottom(), files[2].get_top(), color=C_MAYBE, buff=0.05, stroke_width=6)
            self.play(GrowArrow(read))
            self.play(files[2][0].animate.set_fill(C_MAYBE, 0.5), Indicate(files[2], color=C_MAYBE))

        with self.say("use_5"):
            res = pill("5 files → 1 disk read", C_NO, font_size=30).move_to(RIGHT * 1.5 + UP * 2.6)
            self.play(FadeIn(res, scale=1.2))
            skipped = VGroup(*[cross_mark(C_NO, scale=0.9).move_to(files[i]) for i in (0, 1, 3, 4)])
            self.play(LaggedStartMap(FadeIn, skipped, lag_ratio=0.15))

        # ---- CDN one-hit wonders
        with self.say("use_6"):
            self.clear_all(0.4)
            hdr = self.header("Content delivery networks")
            users = VGroup(*[person_icon(scale=0.9) for _ in range(3)]).arrange(DOWN, buff=0.35)
            users.move_to(LEFT * 5.5 + DOWN * 0.1)
            edge = labeled_box("edge server", None, C_FILTER, width=3.2, height=3.0, font_size=24)
            edge.move_to(LEFT * 0.8 + DOWN * 0.1)
            edge[1].next_to(edge[0], UP, buff=0.12)
            cache_box = Rectangle(width=2.6, height=1.3, stroke_color=C_NO).move_to(edge[0].get_center() + DOWN * 0.55)
            cache_l = Text("cache", font_size=20, color=C_NO).next_to(cache_box, UP, buff=0.06)
            origin = database_icon(BLUE_D, "origin", scale=1.0).move_to(RIGHT * 4.8 + DOWN * 0.1)
            l1 = Arrow(users.get_right(), edge[0].get_left(), color=C_DIM)
            l2 = Arrow(edge[0].get_right(), origin[1].get_left(), color=C_DIM)
            self.play(FadeIn(hdr), FadeIn(users), FadeIn(edge), FadeIn(origin))
            self.play(GrowArrow(l1), GrowArrow(l2), Create(cache_box), FadeIn(cache_l))

        with self.say("use_7"):
            objs = VGroup(*[Square(0.28, stroke_width=0, fill_color=C_FP, fill_opacity=0.8) for _ in range(12)])
            objs.arrange_in_grid(rows=3, cols=4, buff=0.1).move_to(cache_box)
            once = Text("most objects: requested only once", font_size=26, color=C_FP).move_to(UP * 2.2 + RIGHT * 1)
            self.play(FadeIn(once))
            self.play(LaggedStartMap(FadeIn, objs, lag_ratio=0.08), run_time=1.5)
            waste = Text("wasted space", font_size=22, color=C_FP).next_to(edge[0], DOWN, buff=0.15)
            self.play(Wiggle(cache_box), FadeIn(waste))

        with self.say("use_8"):
            self.play(FadeOut(objs), FadeOut(waste), FadeOut(once), run_time=0.4)
            f = filter_icon(scale=1.0, label="seen before?").move_to(LEFT * 3.4 + UP * 1.9)
            self.play(FadeIn(f))
            a1 = pill("A", C_ITEM, font_size=24).move_to(users[0])
            self.play(a1.animate.move_to(f[0]), run_time=0.8)
            t1 = Text("1st request: \u201cno\u201d → remember it, don't cache", font_size=24, color=C_NO).move_to(UP * 2.6 + RIGHT * 2.6)
            self.play(f[0].animate.set_fill(C_NO, 0.7), FadeIn(t1), FadeOut(a1))
            a2 = pill("A", C_ITEM, font_size=24).move_to(users[1])
            self.play(a2.animate.move_to(f[0]), run_time=0.8)
            t2 = Text("2nd request: \u201cseen\u201d → cache it", font_size=24, color=C_MAYBE).next_to(t1, DOWN, buff=0.15).align_to(t1, LEFT)
            self.play(f[0].animate.set_fill(C_MAYBE, 0.7), FadeIn(t2))
            self.play(a2.animate.move_to(cache_box), run_time=0.7)

        # ---- Browser safe browsing
        with self.say("use_9"):
            self.clear_all(0.4)
            hdr = self.header("Web browsers: malicious site warnings")
            win = RoundedRectangle(corner_radius=0.15, width=6.4, height=3.8, stroke_color=C_DIM)
            bar = Rectangle(width=6.4, height=0.6, stroke_color=C_DIM, fill_color=C_DIM, fill_opacity=0.15)
            bar.align_to(win, UP)
            dots = VGroup(*[Dot(radius=0.06, color=c) for c in (RED_C, YELLOW_C, GREEN_C)]).arrange(RIGHT, buff=0.1)
            dots.move_to(bar).align_to(bar, LEFT).shift(RIGHT * 0.2)
            browser = VGroup(win, bar, dots).move_to(LEFT * 2.8 + DOWN * 0.1)
            dev = Text("your device", font_size=22, color=C_DIM).next_to(win, DOWN, buff=0.1)
            f = filter_icon(scale=0.9, label="known bad sites").move_to(win.get_center() + DOWN * 0.35 + RIGHT * 1.5)
            server = database_icon(BLUE_D, "server: full list", scale=1.0).move_to(RIGHT * 4.7 + DOWN * 0.1)
            self.play(FadeIn(hdr), Create(browser), FadeIn(dev))
            self.play(FadeIn(f), FadeIn(server))

        with self.say("use_10"):
            url1 = Text("news.example.com", font=MONO, font_size=20).move_to(bar).shift(RIGHT * 0.3)
            self.play(FadeIn(url1))
            chk = VGroup(check_mark(scale=0.7), Text("safe, instantly", font_size=22, color=C_NO)).arrange(RIGHT, buff=0.15)
            chk.move_to(win.get_center() + LEFT * 1.4 + DOWN * 0.3)
            self.play(Indicate(f[0], color=C_NO), FadeIn(chk))
            self.wait(0.4)
            url2 = Text("fr33-prizes.example", font=MONO, font_size=20).move_to(url1)
            self.play(FadeOut(chk), Transform(url1, url2))
            mb = Text("maybe", font_size=22, color=C_MAYBE).next_to(f[0], UP, buff=0.1)
            self.play(f[0].animate.set_fill(C_MAYBE, 0.7), FadeIn(mb))
            ask = Arrow(f[0].get_right(), server[1].get_left(), color=C_MAYBE)
            self.play(GrowArrow(ask))
            warn = pill("dangerous site!", C_FP, font_size=26).move_to(win.get_center() + LEFT * 1.4 + DOWN * 0.3)
            self.play(FadeIn(warn, scale=1.3))

        # ---- More examples
        more = [("Username taken?", "skip a database lookup"),
                ("Leaked passwords", "check against huge breach lists"),
                ("Distributed joins", "don't ship rows that can't match"),
                ("Web crawlers", "skip already-visited pages"),
                ("Routers & security", "repeated packets, known threats")]
        cards = VGroup(*[labeled_box(t, s, C_FILTER, width=4.0, height=1.55, font_size=28) for t, s in more])
        row1 = VGroup(*cards[:3]).arrange(RIGHT, buff=0.3)
        row2 = VGroup(*cards[3:]).arrange(RIGHT, buff=0.3)
        VGroup(row1, row2).arrange(DOWN, buff=0.45).move_to(UP * 0.1)

        with self.say("use_11"):
            self.clear_all(0.4)
            self.play(FadeIn(cards[0], shift=UP * 0.2))
            self.play(FadeIn(cards[1], shift=UP * 0.2))

        for k, key in ((2, "use_12"), (3, "use_13"), (4, "use_14")):
            with self.say(key):
                self.play(FadeIn(cards[k], shift=UP * 0.2))

        with self.say("use_15"):
            self.play(FadeOut(cards), run_time=0.4)
            parts = VGroup(pill("large set", C_ITEM, font_size=28), Text("+", font_size=40),
                           pill("many queries", C_ITEM, font_size=28), Text("+", font_size=40),
                           pill("cheap “maybe” check", C_MAYBE, font_size=28))
            parts.arrange(RIGHT, buff=0.25).move_to(UP * 0.8)
            eq = Text("=", font_size=44).next_to(parts, DOWN, buff=0.4)
            fit = pill("great fit for a filter", C_NO, font_size=34).next_to(eq, DOWN, buff=0.4)
            self.play(LaggedStartMap(FadeIn, parts, lag_ratio=0.3, run_time=2))
            self.play(FadeIn(eq), FadeIn(fit, scale=1.3))
        self.clear_all()


# ======================================================================
class S09NotUse(NarratedScene):
    def construct(self):
        self.section_title(8, "Where filters don't work")

        with self.say("bad_1"):
            q = Text("When is a filter the wrong tool?", font_size=44, weight=BOLD)
            self.play(Write(q))

        with self.say("bad_2"):
            self.play(q.animate.scale(0.7).to_edge(UP, buff=0.4))
            c1 = VGroup(cross_mark(scale=0.9), Text("false positives are unacceptable", font_size=30))
            c2 = VGroup(cross_mark(scale=0.9), Text("no exact check behind the filter", font_size=30))
            for c in (c1, c2):
                c.arrange(RIGHT, buff=0.3)
            VGroup(c1, c2).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.3)
            self.play(FadeIn(c1, shift=RIGHT * 0.2))
            self.play(FadeIn(c2, shift=RIGHT * 0.2))

        with self.say("bad_3"):
            self.play(FadeOut(VGroup(c1, c2)), run_time=0.4)
            who = person_icon(C_FP, scale=1.3).move_to(LEFT * 5 + DOWN * 0.2)
            who_l = Text("intruder", font_size=22, color=C_FP).next_to(who, DOWN, buff=0.15)
            f = filter_icon(scale=1.2, label="on the allow list?").move_to(LEFT * 1 + DOWN * 0.1)
            frame = Rectangle(width=1.4, height=2.6, stroke_color=C_DIM).move_to(RIGHT * 3.5 + DOWN * 0.1)
            door = Rectangle(width=1.4, height=2.6, stroke_width=0, fill_color=BLUE_E, fill_opacity=1).move_to(frame)
            door_l = Text("door", font_size=22, color=C_DIM).next_to(frame, DOWN, buff=0.15)
            a = Arrow(who.get_right(), f[0].get_left(), color=C_DIM)
            self.play(FadeIn(who), FadeIn(who_l), FadeIn(f), FadeIn(frame), FadeIn(door), FadeIn(door_l))
            self.play(GrowArrow(a))
            prob = pill("probably", C_MAYBE, font_size=26).next_to(f[0], UP, buff=0.25)
            self.play(f[0].animate.set_fill(C_MAYBE, 0.7), FadeIn(prob))

        with self.say("bad_4"):
            self.play(door.animate.stretch(0.1, 0).align_to(frame, LEFT), run_time=0.8)
            self.play(VGroup(who, who_l).animate.move_to(frame.get_center() + RIGHT * 0.2), run_time=1.2)
            fp = Text("false positive = security hole", font_size=28, color=C_FP).move_to(UP * 2.5 + RIGHT * 3.0)
            self.play(FadeIn(fp))
            fix = pill("use an exact set", C_NO, font_size=28).next_to(fp, DOWN, buff=0.25)
            self.play(FadeIn(fix, scale=1.2))

        with self.say("bad_5"):
            self.clear_all(0.4)
            needs = ["list the items", "count them exactly", "look up attached data"]
            rows = VGroup(*[bullet_row(n, False, font_size=32) for n in needs])
            rows.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.3)
            ttl = Text("You need to…", font_size=32, color=C_DIM).next_to(rows, UP, buff=0.5).align_to(rows, LEFT)
            self.play(FadeIn(ttl))
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.2, lag_ratio=0.4, run_time=2))

        with self.say("bad_6"):
            self.clear_all(0.4)
            q = pill("alice", C_ITEM, font_size=28).move_to(LEFT * 5 + UP * 1.3)
            f = filter_icon(scale=0.9).move_to(LEFT * 1.8 + UP * 1.3)
            r = pill("probably exists", C_MAYBE, font_size=26).move_to(RIGHT * 2.3 + UP * 1.3)
            email = Text("email?  ?", font_size=30, color=C_FP).next_to(r, RIGHT, buff=0.3)
            email = Text("email: ???", font_size=28, color=C_FP).next_to(r, DOWN, buff=0.2)
            self.play(FadeIn(q), FadeIn(f), GrowArrow(Arrow(q.get_right(), f[0].get_left(), color=C_DIM)))
            self.play(FadeIn(r, shift=RIGHT * 0.2))
            self.play(FadeIn(email))
            m = VGroup(Text("hash map:", font_size=26, color=C_DIM),
                       Text("alice → alice@example.com", font=MONO, font_size=24, color=C_NO))
            m.arrange(RIGHT, buff=0.3).move_to(DOWN * 1.2)
            self.play(FadeIn(m, shift=UP * 0.2))

        with self.say("bad_7"):
            self.clear_all(0.4)
            src = Dot(radius=0.12, color=WHITE).move_to(LEFT * 5.6 + DOWN * 0.3)
            src_l = Text("queries", font_size=22).next_to(src, DOWN, buff=0.25)
            f = filter_icon(scale=1.3).move_to(LEFT * 1.8 + DOWN * 0.3)
            db = database_icon(BLUE_D, "slow check", scale=1.1).move_to(RIGHT * 4.2 + DOWN * 0.3)
            self.play(FadeIn(src), FadeIn(src_l), FadeIn(f), FadeIn(db))
            present = Text("most queried items ARE in the set", font_size=26, color=C_MAYBE).move_to(UP * 2.4)
            self.play(FadeIn(present))

        with self.say("bad_8"):
            n, nos = 12, {6}
            flow = VGroup(*[Dot(radius=0.1, color=WHITE).move_to(src) for _ in range(n)])
            self.add(flow)
            anims = []
            for i, d in enumerate(flow):
                if i in nos:
                    anims.append(travel(d, [src.get_center(), f[0].get_center(), f[0].get_center() + UP * 1.7], C_NO))
                else:
                    end = db[1].get_center() + np.array([(i % 4 - 1.5) * 0.22, (i // 4 - 1) * 0.3, 0])
                    anims.append(travel(d, [src.get_center(), f[0].get_center(), end], C_MAYBE))
            self.play(LaggedStart(*anims, lag_ratio=0.15))
            res = Text("slow checks: 12 → 11   (almost no savings)", font_size=28, color=C_FP).move_to(UP * 2.5 + RIGHT * 1.5)
            self.play(FadeOut(present), FadeIn(res))

        with self.say("bad_9"):
            self.clear_all(0.4)
            items = VGroup(*[Text(w, font_size=26) for w in ("red", "green", "blue", "cyan", "pink")])
            items.arrange(RIGHT, buff=0.4)
            hs = SurroundingRectangle(items, buff=0.3, color=C_NO, corner_radius=0.15)
            hs_l = Text("small set → just use a hash set", font_size=32, color=C_NO).next_to(hs, UP, buff=0.4)
            props = Text("exact · fits in memory · simple", font_size=26, color=C_DIM).next_to(hs, DOWN, buff=0.4)
            self.play(FadeIn(items), Create(hs))
            self.play(Write(hs_l))
            self.play(FadeIn(props))

        with self.say("bad_10"):
            self.clear_all(0.4)
            atk = person_icon(C_FP, scale=1.2).move_to(LEFT * 5.6 + DOWN * 0.3)
            atk_l = Text("attacker", font_size=22, color=C_FP).next_to(atk, DOWN, buff=0.15)
            f = filter_icon(scale=1.3).move_to(LEFT * 1.8 + DOWN * 0.3)
            db = database_icon(BLUE_D, "slow system", scale=1.1).move_to(RIGHT * 4.2 + DOWN * 0.3)
            self.play(FadeIn(atk), FadeIn(atk_l), FadeIn(f), FadeIn(db))
            crafted = Text("crafted inputs that all look like “maybe”", font_size=26, color=C_FP).move_to(UP * 2.4)
            self.play(FadeIn(crafted))
            flow = VGroup(*[Dot(radius=0.1, color=C_FP).move_to(atk) for _ in range(14)])
            self.add(flow)
            anims = [travel(d, [atk.get_center(), f[0].get_center(),
                                db[1].get_center() + np.array([(i % 5 - 2) * 0.2, (i // 5 - 1) * 0.3, 0])],
                            C_MAYBE, run_time=1.2)
                     for i, d in enumerate(flow)]
            self.play(LaggedStart(*anims, lag_ratio=0.1))
            self.play(db[1].animate.set_fill(C_FP, 0.8), db[4].animate.set_fill(C_FP, 0.9),
                      Wiggle(db), run_time=1)

        with self.say("bad_11"):
            self.play(FadeOut(flow), FadeOut(crafted), run_time=0.4)
            shield = pill("secret, keyed hashing", C_NO, font_size=30).next_to(f, UP, buff=0.5)
            self.play(FadeIn(shield, shift=DOWN * 0.3))
            self.play(f[0].animate.set_stroke(C_NO, width=6))
        self.clear_all()


# ======================================================================
class S10Summary(NarratedScene):
    def construct(self):
        self.section_title(9, "Should you use a filter?")
        qs = ["Large set? Memory or speed matters?",
              "Many queries for items NOT in the set?",
              "Occasional false positive is OK, or cheap to verify?",
              "Only need yes / no answers?"]
        rows = VGroup()
        for s in qs:
            box = Square(0.5, stroke_color=C_DIM)
            rows.add(VGroup(box, Text(s, font_size=30)).arrange(RIGHT, buff=0.35))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(UP * 0.5)

        with self.say("sum_1"):
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.2, lag_ratio=0.2, run_time=2))

        for i in range(4):
            with self.say(f"sum_{i + 2}"):
                self.play(Indicate(rows[i][1], color=C_MAYBE, scale_factor=1.04))
                self.play(Create(check_mark(scale=0.9).move_to(rows[i][0])), rows[i][0].animate.set_stroke(C_NO))

        with self.say("sum_6"):
            fit = pill("→ a membership filter is a great fit", C_NO, font_size=34)
            fit.next_to(rows, DOWN, buff=0.55)
            self.play(FadeIn(fit, scale=1.2))

        with self.say("sum_7"):
            self.clear_all(0.4)
            l = pill("small, controllable error", C_MAYBE, font_size=30)
            r = pill("huge savings in memory & time", C_NO, font_size=30)
            VGroup(l, r).arrange(RIGHT, buff=1.4).move_to(UP * 0.3)
            a = Arrow(l.get_right(), r.get_left())
            self.play(FadeIn(l))
            self.play(GrowArrow(a), FadeIn(r))

        with self.say("sum_8"):
            self.clear_all(0.4)
            no = Text("“No” means no.", font_size=64, color=C_NO, weight=BOLD)
            yes = Text("“Yes” means maybe.", font_size=64, color=C_MAYBE, weight=BOLD)
            VGroup(no, yes).arrange(DOWN, buff=0.5).move_to(UP * 0.3)
            self.play(Write(no), run_time=1)
            self.play(Write(yes), run_time=1)

        with self.say("sum_9"):
            self.clear_all(0.4)
            nxt = Text("Next: the Bloom filter", font_size=52, weight=BOLD).move_to(UP * 1.4)
            bits = VGroup(*[Square(0.5, stroke_color=C_DIM) for _ in range(16)]).arrange(RIGHT, buff=0)
            bits.move_to(DOWN * 0.4)
            self.play(Write(nxt))
            self.play(LaggedStartMap(FadeIn, bits, lag_ratio=0.05))
            self.play(*[bits[i].animate.set_fill(C_ITEM, 0.6) for i in (1, 3, 6, 8, 11, 13, 15)])

        with self.say("sum_10"):
            self.clear_all(0.4)
            thanks = Text("Thanks for watching!", font_size=60, weight=BOLD)
            self.play(Write(thanks))
        self.play(FadeOut(thanks), run_time=1)
        self.wait(0.5)


SCENES = [S01Intro, S02Problem, S03Idea, S04How, S05Tradeoff,
          S06Family, S07ProsCons, S08Uses, S09NotUse, S10Summary]
