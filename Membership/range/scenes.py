"""Range filters: history, how three designs work, other variants, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import random

from manim import *

from common import *

# ---------------------------------------------------------------- example data
# Prefixes and Rosetta: a set of 4-bit numbers.
KEYS = [3, 6, 13]


def b4(v):
    return format(v, "04b")


def stored(prefix):
    return any(b4(k).startswith(prefix) for k in KEYS)


def cover(a, b):
    """The fewest prefix blocks that cover a..b exactly, from left to right."""
    out = []
    while a <= b:
        size = 8
        while a % size or a + size - 1 > b:
            size //= 2
        out.append(b4(a)[: 4 - size.bit_length() + 1])
        a += size
    return out


assert {b4(k)[:2] for k in KEYS} == {"00", "01", "11"}
assert cover(8, 11) == ["10"] and cover(8, 12) == ["10", "1100"] and cover(4, 5) == ["010"]
assert not stored("10") and not stored("1100") and not stored("100") and not stored("101")
assert stored("01") and not any(k in KEYS for k in (4, 5))

# SuRF: a pruned trie.
WORDS = ["camel", "cat", "horse", "hound", "owl"]


def prune(words):
    """The shortest prefix of each word that no other word shares."""
    return [next(w[:n] for n in range(1, len(w) + 1) if sum(v.startswith(w[:n]) for v in words) == 1) for w in words]


PRUNED = prune(WORDS)
assert PRUNED == ["cam", "cat", "hor", "hou", "o"] and WORDS == sorted(WORDS)
assert next(p for p in PRUNED if p >= "dog") == "hor" and "hor" > "goat"
assert not any("dog" <= w <= "goat" for w in WORDS) and not any("camera" <= w <= "camp" for w in WORDS)
assert "camel" < "camera" < "camp" and all(w.startswith("cam") for w in ("camera", "camp"))

# Grafite: a line of 64 numbers, cut into 4 pieces of 16, each shifted by its own random amount.
PIECE, SHIFTS = 16, [10, 11, 3, 7]
G_KEYS = [2, 11, 27, 38, 55]
NEAR, UNLUCKY = (22, 25), (39, 42)  # both empty; NEAR stops just short of key 27


def fold(x):
    return (x % PIECE + SHIFTS[x // PIECE]) % PIECE


def fooled_by(a, b):
    """Keys that land inside the shifted range."""
    return [k for k in G_KEYS if fold(k) in range(fold(a), fold(a) + b - a + 1)]


for _a, _b in (NEAR, UNLUCKY):
    assert not any(_a <= k <= _b for k in G_KEYS)
    assert fold(_b) == fold(_a) + _b - _a, "the example ranges must not wrap around"
assert fooled_by(*NEAR) == [] and 0 < fold(27) - fold(NEAR[1]) <= 2
assert len(fooled_by(*UNLUCKY)) == 1 and fooled_by(*UNLUCKY)[0] // PIECE != UNLUCKY[0] // PIECE
assert len({fold(k) for k in G_KEYS}) == len(G_KEYS)


def grafite_error(bits, length):
    """Upper bound on the false positive rate, from the paper."""
    return length / 2 ** (bits - 2)


assert grafite_error(16, 16) == 1 / 1024 and grafite_error(16, 256) == 1 / 64
assert 0.99 ** 1000 < 0.0001  # "almost certainly"


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Range Filters", font_size=80, weight=BOLD)
        sub = Text("Is there anything between here and there?", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        ln = KeyLine(100, 8).next_to(sub, DOWN, buff=0.7)
        ks = VGroup(*[ln.key(v) for v in (8, 22, 71, 90)])
        bd = ln.band(36, 60)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(Create(ln), LaggedStart(*[FadeIn(k, scale=2) for k in ks], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(bd), run_time=0.5)
        self.wait(1)
        self.play(FadeOut(VGroup(title, sub, ln, ks, bd)))

        with self.say("intro_1"):
            q = pill("is “cat” in the set?", C_ITEM, font_size=30)
            f = filter_icon(C_FILTER, 1.3, None)
            a = VGroup(Text("definitely not", font_size=28, color=C_NO), Text("probably yes", font_size=28, color=C_MAYBE)).arrange(DOWN, buff=0.4)
            g = VGroup(q, Arrow(LEFT * 0.5, RIGHT * 0.5, color=C_DIM), f, Arrow(LEFT * 0.5, RIGHT * 0.5, color=C_DIM), a).arrange(RIGHT, buff=0.35).move_to(UP * 0.4)
            self.play(FadeIn(q), GrowArrow(g[1]), FadeIn(f))
            self.play(GrowArrow(g[3]), FadeIn(a))
        with self.say("intro_2"):
            self.clear_all(0.4)
            days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            cells = VGroup(*[Rectangle(width=0.62, height=1.0, stroke_color=C_DIM, stroke_width=2) for _ in range(21)]).arrange(RIGHT, buff=0).move_to(UP * 0.2)
            tx = VGroup(*[Text(days[k % 7], font_size=16, color=C_DIM).next_to(c, DOWN, buff=0.1) for k, c in enumerate(cells)])
            dots = VGroup(*[Dot(cells[k].get_center(), color=C_KEY, radius=0.12) for k in (1, 3, 4, 15, 18)])
            bd = SurroundingRectangle(cells[7:14], color=C_RANGE, buff=0.05, stroke_width=6)
            bl = Text("last week: any orders?", font_size=30, color=C_RANGE).next_to(bd, UP, buff=0.3)
            self.play(FadeIn(cells), FadeIn(tx), LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.15))
            self.play(Create(bd), FadeIn(bl))
        with self.say("intro_3"):
            self.clear_all(0.4)
            nm = Text("Range filters", font_size=64, weight=BOLD, color=C_RANGE).move_to(UP * 1.6)
            row = VGroup(*[pill(s, c, font_size=30) for s, c in (("Rosetta", C_ROSETTA), ("SuRF", C_SURF), ("Grafite", C_GRAFITE))]).arrange(RIGHT, buff=0.7).move_to(DOWN * 0.4)
            self.play(Write(nm))
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in row], lag_ratio=0.3))
        with self.say("intro_4"):
            self.clear_all(0.4)
            topics = ["A little history", "Why ranges are hard", "Three designs: Rosetta, SuRF, Grafite", "More variants",
                      "Pros and cons", "Where to use them, and where not to"]
            rows = VGroup(*[VGroup(Text(f"{i + 1}", font_size=28, color=C_RANGE, weight=BOLD), Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                            for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.35), run_time=2.5)
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")
        line = Line(LEFT * 6.4, RIGHT * 6.4, color=C_DIM, stroke_width=3).move_to(UP * 2.0)
        marks = VGroup()
        for k, (y, n, c) in enumerate([("2013", "adaptive filter", C_RANGE), ("2014", "the limit", C_DIM), ("2018", "SuRF", C_SURF),
                                       ("2020", "Rosetta", C_ROSETTA), ("2024", "Grafite", C_GRAFITE)]):
            d = Dot(line.point_from_proportion((k + 0.5) / 5), color=c, radius=0.09)
            marks.add(VGroup(d, Text(y, font_size=26, color=c, weight=BOLD).next_to(d, UP, buff=0.18),
                             Text(n, font_size=22, color=c).next_to(d, DOWN, buff=0.18)))
        stage = DOWN * 0.7
        with self.say("hist_1"):
            self.play(Create(line))
            self.play(FadeIn(marks[0], shift=UP * 0.2))
            hot = VGroup(database_icon(ORANGE, None, 0.9), Text("hot data: fast", font_size=26, color=ORANGE)).arrange(DOWN, buff=0.25)
            cold = VGroup(database_icon(BLUE_B, None, 1.4), Text("cold data: slow", font_size=26, color=BLUE_B)).arrange(DOWN, buff=0.25)
            body = VGroup(hot, cold).arrange(RIGHT, buff=3.2, aligned_edge=DOWN).move_to(stage + UP * 0.4)
            self.play(FadeIn(hot, shift=UP * 0.2))
            self.play(FadeIn(cold, shift=UP * 0.2))
        with self.say("hist_2"):
            trip = Arrow(hot[0].get_right(), [cold[0].get_left()[0], hot[0].get_y(), 0], color=C_DIM, buff=0.3)
            self.play(GrowArrow(trip))
            self.play(FadeIn(cross_mark(scale=1.6).move_to(trip)))
            self.play(FadeIn(Text("“Avoiding Trips to Siberia”", font_size=30, color=C_RANGE).move_to(DOWN * 2.4)))
        rest = lambda: [m for m in self.mobjects if m is not line and m not in marks.submobjects]
        with self.say("hist_3"):
            self.play(*[FadeOut(m) for m in rest()], FadeIn(marks[1], shift=UP * 0.2), run_time=0.6)
            body = VGroup(Text("Mayank Goswami and colleagues", font_size=32), Text("How small can a range filter be?", font_size=30, color=C_RANGE)).arrange(DOWN, buff=0.4).move_to(stage)
            self.play(FadeIn(body, shift=UP * 0.2))
        with self.say("hist_4"):
            self.play(FadeOut(body), FadeIn(marks[2], shift=UP * 0.2), run_time=0.6)
            a = labeled_box("SuRF", "Carnegie Mellon and others", C_SURF, 4.6, 1.5).move_to(stage + LEFT * 3.0 + UP * 0.3)
            b = labeled_box("Rosetta", "Harvard", C_ROSETTA, 4.6, 1.5).move_to(stage + RIGHT * 3.0 + UP * 0.3)
            r = Text("both tested inside RocksDB", font_size=28, color=C_DIM).move_to(stage + DOWN * 1.2)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.play(FadeIn(marks[3], shift=UP * 0.2), FadeIn(b, shift=UP * 0.2))
            self.play(FadeIn(r))
        with self.say("hist_5"):
            self.play(FadeOut(VGroup(a, b, r)), FadeIn(marks[4], shift=UP * 0.2), run_time=0.6)
            body = VGroup(Text("Marco Costa, Paolo Ferragina, Giorgio Vinciguerra", font_size=30),
                          pill("“Grafite: Taming Adversarial Queries\nwith Optimal Range Filters”", C_GRAFITE, font_size=28)).arrange(DOWN, buff=0.45).move_to(stage)
            self.play(FadeIn(body, shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S03Problem(NarratedScene):
    def construct(self):
        self.section_title(2, "Why are ranges hard?")
        ln = KeyLine(100, 11.5, (0, 20, 40, 60, 80, 100)).shift(UP * 0.4)
        vals = [7, 18, 33, 71, 78, 94]
        ks = VGroup(*[ln.key(v) for v in vals])
        full, empty = (26, 40), (44, 62)
        assert any(full[0] <= v <= full[1] for v in vals) and not any(empty[0] <= v <= empty[1] for v in vals)
        with self.say("pr_1"):
            self.play(Create(ln.line), FadeIn(ln.marks), FadeIn(ln.nums))
            self.play(LaggedStart(*[FadeIn(k, scale=2.5) for k in ks], lag_ratio=0.2))
        with self.say("pr_2"):
            b1, b2 = ln.band(*full), ln.band(*empty)
            t1 = Text("maybe", font_size=32, weight=BOLD, color=C_MAYBE).next_to(b1, UP, buff=0.25)
            t2 = Text("no", font_size=32, weight=BOLD, color=C_NO).next_to(b2, UP, buff=0.25)
            self.play(FadeIn(b1), FadeIn(t1, shift=UP * 0.2))
            self.play(FadeIn(b2), FadeIn(t2, shift=UP * 0.2))
        with self.say("pr_3"):
            w = VGroup(VGroup(Text("wrong “maybe”", font_size=28, color=C_MAYBE), Text("a wasted search", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.15),
                       VGroup(Text("wrong “no”", font_size=28, color=C_FP), Text("never allowed", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.15)).arrange(RIGHT, buff=2.0).move_to(DOWN * 1.6)
            self.play(FadeIn(w[0], shift=UP * 0.2))
            self.play(FadeIn(w[1], shift=UP * 0.2))
        with self.say("pr_4"):
            self.clear_all(0.4)
            top = KeyLine(100, 11).shift(UP * 1.7)
            bot = KeyLine(100, 11).shift(DOWN * 1.2)
            src, dst = [40, 44, 48, 52, 56], [63, 8, 91, 30, 77]
            cols = [BLUE_C, GREEN_C, GOLD_C, ORANGE, PURPLE_B]
            d1 = [top.key(v, c) for v, c in zip(src, cols)]
            d2 = [bot.key(v, c) for v, c in zip(dst, cols)]
            hs = Text("hash", font_size=30, color=C_DIM).move_to(LEFT * 5.0 + UP * 0.25)
            ls = VGroup(*[Line(a.get_center(), b.get_center(), stroke_color=c, stroke_width=3, stroke_opacity=0.6) for a, b, c in zip(d1, d2, cols)])
            self.play(Create(top), Create(bot), *[FadeIn(d) for d in d1], FadeIn(hs))
            self.play(Create(ls), *[TransformFromCopy(a, b) for a, b in zip(d1, d2)], run_time=1.8)
        with self.say("pr_5"):
            self.clear_all(0.4)
            sq = VGroup(*[Square(0.2, stroke_width=0, fill_color=C_DIM, fill_opacity=0.35) for _ in range(1000)]).arrange_in_grid(20, 50, buff=0.045).move_to(UP * 0.75)
            cap = Text("one question for each value: 1,000 lookups", font_size=28, color=C_RANGE).next_to(sq, DOWN, buff=0.3)
            self.play(FadeIn(sq, lag_ratio=0.001), FadeIn(cap), run_time=2.0)
        with self.say("pr_6"):
            rnd = random.Random(4)
            bad = rnd.sample(range(1000), 10)
            c2 = Text("1% errors: about 10 false alarms", font_size=28, color=C_FP).move_to(cap)
            self.play(sq.animate.set_fill(C_NO, 0.45), run_time=1.0)
            self.play(LaggedStart(*[sq[k].animate.set_fill(C_FP, 1).scale(1.6) for k in bad], lag_ratio=0.15), FadeOut(cap), FadeIn(c2), run_time=1.6)
        with self.say("pr_7"):
            self.clear_all(0.4)
            self.play(Write(Text("We need a little bit of order.", font_size=44, weight=BOLD, color=C_RANGE).move_to(UP * 0.5)))
        self.clear_all()


# ======================================================================
class S04Prefixes(NarratedScene):
    def construct(self):
        self.section_title(3, "First idea: prefixes")
        tree = BlockTree(KEYS, levels=(2, 4), top=0.9, dy=0.95)
        fours, twos = tree.level(4), tree.level(2)
        with self.say("px_1"):
            self.play(LaggedStart(*[FadeIn(m) for m in tree.nums], lag_ratio=0.04), LaggedStart(*[FadeIn(m) for m in fours], lag_ratio=0.04), run_time=1.6)
            self.play(LaggedStart(*[Indicate(tree.blocks[b4(k)], color=C_KEY) for k in KEYS], lag_ratio=0.4))
        with self.say("px_2"):
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in twos], lag_ratio=0.2))
            self.play(*[Indicate(tree.blocks[b4(v)], color=C_RANGE) for v in range(4, 8)], Indicate(tree.blocks["01"], color=C_RANGE))
        with self.say("px_3"):
            bf = VGroup(filter_icon(C_BLOOM, 0.75, None), Text("Bloom filter: 00, 01, 11", font_size=30, color=C_BLOOM)).arrange(RIGHT, buff=0.35).move_to(UP * 2.5)
            pre = [tree.blocks[p][1].copy() for p in ("00", "01", "11")]
            self.play(FadeIn(bf[0]))
            self.play(*[p.animate.move_to(bf[0]).set_opacity(0) for p in pre], run_time=1.0)
            self.remove(*pre)
            self.play(FadeIn(bf[1]))
        with self.say("px_4"):
            bd = tree.band(8, 11)
            qt = Text("8 to 11?", font_size=30, color=C_RANGE).next_to(bd, DOWN, buff=0.3)
            self.play(Create(bd), FadeIn(qt))
            hl = SurroundingRectangle(tree.blocks["10"], color=C_NO, buff=0.05, stroke_width=6)
            v = Text("10 isn't there: “no”", font_size=30, weight=BOLD, color=C_NO).next_to(qt, DOWN, buff=0.2)
            self.play(Create(hl))
            self.play(FadeIn(v))
        with self.say("px_5"):
            self.play(FadeOut(VGroup(bd, qt, hl, v)), run_time=0.4)
            pl = pill("prefix Bloom filter", C_RANGE, font_size=34).move_to(DOWN * 1.7)
            self.play(FadeIn(pl, scale=1.2))
        with self.say("px_6"):
            self.play(FadeOut(pl), run_time=0.3)
            bd = tree.band(4, 5)
            qt = Text("4 to 5?", font_size=30, color=C_RANGE).next_to(bd, DOWN, buff=0.3)
            self.play(Create(bd), FadeIn(qt))
            hl = SurroundingRectangle(tree.blocks["01"], color=C_FP, buff=0.05, stroke_width=6)
            v = Text("01 is there: “maybe”", font_size=30, weight=BOLD, color=C_FP).next_to(qt, DOWN, buff=0.2)
            self.play(Create(hl), Indicate(tree.blocks["0110"], color=C_KEY))
            self.play(FadeIn(v))
        with self.say("px_7"):
            self.clear_all(0.4)
            rows = VGroup(VGroup(Text("short prefixes", font_size=34, weight=BOLD), Text("too coarse for small ranges", font_size=30, color=C_FP)).arrange(DOWN, buff=0.2),
                          VGroup(Text("long prefixes", font_size=34, weight=BOLD), Text("many lookups for big ranges", font_size=30, color=C_FP)).arrange(DOWN, buff=0.2)).arrange(DOWN, buff=0.8).move_to(UP * 0.4)
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(FadeIn(rows[1], shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S05Rosetta(NarratedScene):
    def ring(self, name, color):
        return SurroundingRectangle(self.tree.blocks[name], color=color, buff=0.03, stroke_width=6)

    def construct(self):
        self.section_title(4, "Rosetta: every length at once")
        self.tree = tree = BlockTree(KEYS, width=11.0, top=2.2, dy=0.8).shift(RIGHT * 0.9)
        with self.say("ro_1"):
            p = b4(6)
            key = VGroup(Text("key 6", font_size=32, color=C_KEY), fp_label(p, C_KEY, 32, 1.6, 0.7)).arrange(RIGHT, buff=0.4).move_to(UP * 2.3)
            self.play(FadeIn(key))
            fs = VGroup()
            for k in range(1, 5):
                fs.add(VGroup(fp_label(p[:k], C_ROSETTA, 28, 0.6 + 0.3 * k, 0.62), filter_icon(C_BLOOM, 0.8, None),
                              Text(f"{k} bit" + ("s" if k > 1 else ""), font_size=24, color=C_DIM)).arrange(DOWN, buff=0.3))
            fs.arrange(RIGHT, buff=1.2, aligned_edge=UP).move_to(DOWN * 0.3)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(f[1]), FadeIn(f[2]), FadeIn(f[0], shift=DOWN * 0.4)) for f in fs], lag_ratio=0.4), run_time=2.4)
        with self.say("ro_2"):
            self.clear_all(0.4)
            lab = VGroup(*[Text(f"{k} bit" + ("s" if k > 1 else ""), font_size=20, color=C_BLOOM).move_to([-5.4, 2.2 - 0.8 * (k - 1), 0]) for k in range(1, 5)])
            for k in range(1, 5):
                self.play(FadeIn(lab[k - 1]), LaggedStart(*[FadeIn(b, shift=DOWN * 0.15) for b in tree.level(k)], lag_ratio=0.05), run_time=0.9)
            self.play(FadeIn(tree.nums))
        with self.say("ro_3"):
            bd = tree.band(8, 12)
            qt = Text("8 to 12?", font_size=30, color=C_RANGE).next_to(bd, DOWN, buff=0.25)
            self.play(Create(bd), FadeIn(qt))
            r1, r2 = [self.ring(n, C_RANGE) for n in cover(8, 12)]
            self.play(Create(r1))
            self.play(Create(r2))
        with self.say("ro_4"):
            for r, n in ((r1, "10"), (r2, "1100")):
                self.play(Indicate(tree.blocks[n], color=C_NO), r.animate.set_color(C_NO), run_time=0.9)
            v = Text("“no”: 2 lookups", font_size=32, weight=BOLD, color=C_NO).next_to(qt, DOWN, buff=0.2)
            self.play(FadeIn(v, scale=1.2))
        with self.say("ro_5"):
            self.play(FadeOut(v), r1.animate.set_color(C_FP), run_time=0.5)
            w = Text("wrong!", font_size=20, weight=BOLD, color=C_FP).move_to(tree.blocks["10"]).shift(RIGHT * 0.75)
            self.play(FadeIn(w, scale=1.4))
            c1, c2 = self.ring("100", C_RANGE), self.ring("101", C_RANGE)
            self.play(Create(c1), Create(c2))
        with self.say("ro_6"):
            for c, n in ((c1, "100"), (c2, "101")):
                self.play(Indicate(tree.blocks[n], color=C_NO), c.animate.set_color(C_NO), run_time=0.9)
            v = Text("mistake caught: still “no”", font_size=32, weight=BOLD, color=C_NO).next_to(qt, DOWN, buff=0.2)
            self.play(FadeOut(w), r1.animate.set_color(C_NO), FadeIn(v))
        with self.say("ro_7"):
            self.clear_all(0.4)
            tr = VGroup(bullet_row("very accurate for short ranges", True, 34), bullet_row("many lookups for long ranges", False, 34),
                        bullet_row("all levels share the memory", False, 34)).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(UP * 0.3)
            for r in tr:
                self.play(FadeIn(r, shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class Trie(VGroup):
    """A trie of words, drawn top down. nodes[prefix] is a node, edges[prefix] the line to its parent."""

    POS = {"": 0.0, "c": -3.2, "ca": -3.2, "cam": -4.2, "cat": -2.2, "h": 1.2, "ho": 1.2, "hor": 0.2, "hou": 2.2, "o": 4.4}

    def __init__(self, words, pruned, top=2.75, dy=0.86, **kw):
        super().__init__(**kw)
        self.nodes, self.edges, self.rest = {}, {}, VGroup()
        for w in words:
            for n in range(len(w) + 1):
                p = w[:n]
                if p in self.nodes:
                    continue
                x = self.POS.get(p) if p in self.POS else self.nodes[p[:-1]].get_x()
                leaf = p in pruned
                col = C_SURF if leaf else C_DIM
                c = Circle(radius=0.27, stroke_color=col, stroke_width=4 if leaf else 2.5, fill_color=col, fill_opacity=0.35 if leaf else 0.12)
                c.move_to([x, top - n * dy, 0])
                self.nodes[p] = VGroup(c, Text(p[-1:] or "•", font_size=26).move_to(c))
                if p:
                    a, b = self.nodes[p[:-1]].get_center(), c.get_center()
                    u = (b - a) / np.linalg.norm(b - a)
                    self.edges[p] = Line(a + 0.27 * u, b - 0.27 * u, stroke_color=C_DIM, stroke_width=3)
                    if any(len(p) > len(q) and p.startswith(q) for q in pruned):
                        self.rest.add(self.edges[p], self.nodes[p])
        self.add(*self.edges.values(), *self.nodes.values())

    def grow(self, word):
        return [m for n in range(1, len(word) + 1) for m in (self.edges[word[:n]], self.nodes[word[:n]])]

    def tag(self, prefix, color=C_SURF):
        return Text(prefix, font_size=26, weight=BOLD, color=color).next_to(self.nodes[prefix], DOWN, buff=0.15)


class S06SuRF(NarratedScene):
    def construct(self):
        self.section_title(5, "SuRF: a pruned tree")
        tr = Trie(WORDS, PRUNED)
        with self.say("su_1"):
            big = Text("c a t", font_size=60, weight=BOLD).move_to(LEFT * 3 + UP * 0.5)
            a = Arrow(LEFT * 0.7, RIGHT * 0.7, color=C_DIM).move_to(LEFT * 0.6 + UP * 0.5)
            col = VGroup(*[VGroup(Circle(radius=0.36, stroke_color=C_SURF, fill_color=C_SURF, fill_opacity=0.25), Text(c, font_size=34)) for c in "cat"]).arrange(DOWN, buff=0.45).move_to(RIGHT * 2.2 + UP * 0.5)
            es = VGroup(*[Line(col[k].get_bottom(), col[k + 1].get_top(), color=C_DIM) for k in range(2)])
            self.play(FadeIn(big))
            self.play(GrowArrow(a), LaggedStart(FadeIn(col[0]), FadeIn(es[0]), FadeIn(col[1]), FadeIn(es[1]), FadeIn(col[2]), lag_ratio=0.3), run_time=1.6)
        with self.say("su_2"):
            self.clear_all(0.4)
            self.play(FadeIn(tr.nodes[""]), run_time=0.4)
            seen = {id(tr.nodes[""])}
            for w in WORDS:
                new = [m for m in tr.grow(w) if id(m) not in seen]
                seen |= {id(m) for m in new}
                self.play(LaggedStart(*[FadeIn(m) for m in new], lag_ratio=0.15), run_time=0.95)
        with self.say("su_3"):
            self.play(tr.rest.animate.set_opacity(0.0), run_time=1.2)
            self.remove(tr.rest)
            tags = {p: tr.tag(p) for p in PRUNED}
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in tags.values()], lag_ratio=0.2))
        ask = lambda a, b: Text(f"“{a}” to “{b}”?", font_size=34, weight=BOLD, color=C_RANGE).move_to(LEFT * 2.6 + DOWN * 1.55)
        with self.say("su_4"):
            q = ask("dog", "goat")
            self.play(FadeIn(q))
            self.play(*[tr.nodes[p].animate.set_opacity(0.3) for p in ("cam", "cat", "ca", "c")], *[tags[p].animate.set_opacity(0.3) for p in ("cam", "cat")])
            ring = Circle(radius=0.36, color=C_RANGE, stroke_width=6).move_to(tr.nodes["hor"])
            path = [tr.nodes[p] for p in ("h", "ho", "hor")]
            self.play(LaggedStart(*[Indicate(m, color=C_RANGE) for m in path], lag_ratio=0.4), run_time=1.4)
            self.play(Create(ring))
        with self.say("su_5"):
            od = Text("dog  <  goat  <  hor…", font_size=32, color=C_DIM).move_to(RIGHT * 2.6 + DOWN * 1.55)
            v = Text("“no”", font_size=38, weight=BOLD, color=C_NO).move_to(DOWN * 2.25)
            self.play(FadeIn(od))
            self.play(FadeIn(v, scale=1.3))
        with self.say("su_6"):
            self.play(FadeOut(VGroup(q, od, v, ring)), *[tr.nodes[p].animate.set_opacity(1) for p in ("cam", "cat", "ca", "c")],
                      *[tags[p].animate.set_opacity(1) for p in ("cam", "cat")], run_time=0.5)
            for p in ("cam", "cat", "ca", "c"):
                tr.nodes[p][0].set_fill(opacity=0.3)
            q = ask("camera", "camp")
            ring = Circle(radius=0.36, color=C_FP, stroke_width=6).move_to(tr.nodes["cam"])
            self.play(FadeIn(q), Create(ring))
            v = Text("cam…?  “maybe”", font_size=34, weight=BOLD, color=C_MAYBE).move_to(RIGHT * 2.8 + DOWN * 1.55)
            self.play(FadeIn(v, scale=1.2))
        with self.say("su_7"):
            od = Text("camel  <  camera  <  camp", font_size=32).move_to(DOWN * 2.25)
            od[:5].set_color(C_KEY)
            self.play(FadeIn(od))
            self.play(Transform(v, Text("a false positive", font_size=34, weight=BOLD, color=C_FP).move_to(v)))
        with self.say("su_8"):
            self.clear_all(0.4)
            cmp = VGroup(VGroup(pill("cam", C_SURF, font_size=36), Text("camera to camp: maybe", font_size=30, color=C_FP)).arrange(RIGHT, buff=0.6),
                         VGroup(pill("came", C_SURF, font_size=36), Text("still maybe", font_size=30, color=C_FP)).arrange(RIGHT, buff=0.6),
                         VGroup(pill("camel", C_SURF, font_size=36), Text("“no”", font_size=30, weight=BOLD, color=C_NO)).arrange(RIGHT, buff=0.6)).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(UP * 0.5)
            x = max(r[0].get_right()[0] for r in cmp) + 0.5
            for r in cmp:
                r[1].align_to([x, 0, 0], LEFT)
            assert "camera"[:4] == "came" and "camera"[:5] != "camel"
            for r in cmp:
                self.play(FadeIn(r, shift=UP * 0.2), run_time=0.8)
        with self.say("su_9"):
            self.clear_all(0.4)
            fx = VGroup(VGroup(Text("~10 bits", font_size=54, weight=BOLD, color=C_SURF), Text("per tree node", font_size=28, color=C_DIM)).arrange(DOWN, buff=0.25),
                        VGroup(Text("up to 5×", font_size=54, weight=BOLD, color=C_NO), Text("faster range queries (authors' tests)", font_size=28, color=C_DIM)).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=1.4).move_to(UP * 0.4)
            self.play(FadeIn(fx[0], shift=UP * 0.2))
            self.play(FadeIn(fx[1], shift=UP * 0.2))
        self.clear_all()


# ======================================================================
P_COL = [BLUE_C, GREEN_C, GOLD_C, MAROON_B]


class S07Grafite(NarratedScene):
    def construct(self):
        self.section_title(6, "Grafite: folding the line")
        with self.say("gr_1"):
            ln = KeyLine(100, 11.5).shift(UP * 0.6)
            k = ln.key(52, radius=0.15)
            bd = ln.band(30, 50.3)
            kl = Text("key", font_size=26, color=C_KEY).next_to(k, UP, buff=0.4).shift(RIGHT * 0.25)
            self.play(Create(ln), FadeIn(k), FadeIn(kl))
            self.play(FadeIn(bd))
            self.play(FadeIn(Text("empty, but so close: “maybe”", font_size=32, weight=BOLD, color=C_FP).move_to(DOWN * 0.9)))
        with self.say("gr_2"):
            at = VGroup(person_icon(C_FP, 1.2), Text("“anything right next to key 52?”", font_size=28, color=C_FP)).arrange(RIGHT, buff=0.35).move_to(UP * 2.4)
            self.play(FadeIn(at, shift=DOWN * 0.2))
            self.play(Wiggle(at[0]))

        # ---- the long line, in four coloured pieces; one unit is u wide
        u, y0 = 0.19, 1.6
        xs = lambda v: (v - 32) * u

        def piece_line(p, x, y):
            return Line([x, y, 0], [x + PIECE * u, y, 0], stroke_color=P_COL[p], stroke_width=7)

        def key_dot(v, x, y):
            return Dot([x, y, 0], color=WHITE, radius=0.11).set_stroke(P_COL[v // PIECE], 4)
        segs = [piece_line(p, xs(p * PIECE), y0) for p in range(4)]
        dots = {v: key_dot(v, xs(v + 0.5), y0) for v in G_KEYS}
        with self.say("gr_3"):
            self.clear_all(0.4)
            whole = Line([xs(0), y0, 0], [xs(64), y0, 0], color=C_DIM, stroke_width=7)
            self.play(Create(whole), *[FadeIn(d, scale=2) for d in dots.values()])
            self.add(*segs, *dots.values())
            cuts = VGroup(*[DashedLine([xs(p * PIECE), y0 + 0.5, 0], [xs(p * PIECE), y0 - 0.5, 0], color=WHITE) for p in (1, 2, 3)])
            self.play(FadeOut(whole), *[FadeIn(s) for s in segs], LaggedStart(*[Create(c) for c in cuts], lag_ratio=0.3))

        # ---- the four pieces stacked in rows, at twice the size
        w2, left = 0.5, -4.0 + 0.6
        rows_y = [2.6, 1.8, 1.0, 0.2]
        big_line = lambda p, y: Line([left, y, 0], [left + PIECE * w2, y, 0], stroke_color=P_COL[p], stroke_width=7)
        big_x = lambda pos: left + (pos + 0.5) * w2
        with self.say("gr_4"):
            self.play(FadeOut(cuts), *[Transform(segs[p], big_line(p, rows_y[p])) for p in range(4)],
                      *[d.animate.move_to([big_x(v % PIECE), rows_y[v // PIECE], 0]) for v, d in dots.items()], run_time=1.4)
            labs = VGroup(*[Text(f"shift {SHIFTS[p]}", font_size=24, color=P_COL[p]).move_to([left - 1.1, rows_y[p], 0]) for p in range(4)])
            self.play(FadeIn(labs))
            stay, wrap = [], []
            for v, d in dots.items():
                (stay if v % PIECE + SHIFTS[v // PIECE] < PIECE else wrap).append((v, d))
            assert stay and wrap
            edge = left + PIECE * w2
            self.play(*[d.animate.set_x(big_x(fold(v))) for v, d in stay], *[d.animate.set_x(edge + 0.15) for v, d in wrap], run_time=1.3)
            for v, d in wrap:
                d.set_x(left - 0.15)
            self.play(*[d.animate.set_x(big_x(fold(v))) for v, d in wrap], run_time=0.8)
        y1 = -1.2
        with self.say("gr_5"):
            short = Line([left, y1, 0], [left + PIECE * w2, y1, 0], color=WHITE, stroke_width=7)
            low = {v: d.copy() for v, d in dots.items()}
            self.play(*[TransformFromCopy(s, short) if p == 0 else s.copy().animate(remover=True).move_to(short) for p, s in enumerate(segs)],
                      *[d.animate.set_y(y1) for d in low.values()], run_time=1.6)

        def shifted_band(rng, y, color):
            a, b = fold(rng[0]), fold(rng[1])
            r = Rectangle(width=(b - a + 1) * w2, height=0.52, stroke_color=color, stroke_width=5, fill_color=color, fill_opacity=0.2)
            return r.move_to([(big_x(a) + big_x(b)) / 2, y, 0])
        with self.say("gr_6"):
            up = shifted_band(NEAR, rows_y[NEAR[0] // PIECE], C_RANGE)
            self.play(Create(up))
            dn = up.copy()
            self.play(dn.animate.move_to(shifted_band(NEAR, y1, C_RANGE)), run_time=1.2)
        with self.say("gr_7"):
            self.play(Indicate(dots[27], color=C_KEY, scale_factor=1.8), Indicate(low[27], color=C_KEY, scale_factor=1.8))
            v = Text("empty: “no”", font_size=32, weight=BOLD, color=C_NO).move_to([left + PIECE * w2 / 2, y1 - 0.75, 0])
            self.play(FadeIn(v), dn.animate.set_color(C_NO))
        with self.say("gr_8"):
            self.play(FadeOut(VGroup(v, dn, up)), run_time=0.4)
            up = shifted_band(UNLUCKY, rows_y[UNLUCKY[0] // PIECE], C_RANGE)
            dn = shifted_band(UNLUCKY, y1, C_FP)
            self.play(Create(up))
            self.play(TransformFromCopy(up, dn))
            who = fooled_by(*UNLUCKY)[0]
            self.play(Indicate(dots[who], color=C_FP, scale_factor=1.8), Indicate(low[who], color=C_FP, scale_factor=1.8))
            v = Text("a stranger: “maybe”", font_size=32, weight=BOLD, color=C_FP).move_to([left + PIECE * w2 / 2, y1 - 0.75, 0])
            self.play(FadeIn(v))
        with self.say("gr_9"):
            self.clear_all(0.4)
            hd = Text("16 bits per key", font_size=34, color=C_GRAFITE).move_to(UP * 2.3)
            r1 = VGroup(Text("range of 16", font_size=32), Text("at most 1 in 1,024", font_size=36, weight=BOLD, color=C_NO)).arrange(RIGHT, buff=0.9).move_to(UP * 0.9)
            self.play(FadeIn(hd))
            self.play(FadeIn(r1, shift=UP * 0.2))
        with self.say("gr_10"):
            assert 16 * 16 == 256
            r2 = VGroup(Text("range of 256", font_size=32), Text("at most 1 in 64", font_size=36, weight=BOLD, color=C_MAYBE)).arrange(RIGHT, buff=0.9)
            r2.move_to(DOWN * 0.4).shift(RIGHT * (r1[1].get_left()[0] - r2[1].get_left()[0]))
            self.play(FadeIn(r2, shift=UP * 0.2))
        with self.say("gr_11"):
            self.clear_all(0.4)
            g = VGroup(pill("longer ranges", C_RANGE, font_size=36), Text("→", font_size=44), VGroup(pill("more memory", C_FILTER, font_size=32), Text("or", font_size=28, color=C_DIM), pill("more errors", C_FP, font_size=32)).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=0.6).move_to(UP * 0.4)
            self.play(FadeIn(g[0]))
            self.play(FadeIn(g[1]), FadeIn(g[2], shift=RIGHT * 0.2))
        self.clear_all()


# ======================================================================
class S08Variants(NarratedScene):
    def construct(self):
        self.section_title(7, "More range filters")
        with self.say("v_1"):
            t = Text("SNARF", font_size=38, weight=BOLD, color=C_RANGE).to_edge(UP, buff=0.4)
            ax = Axes(x_range=[0, 10, 10], y_range=[0, 1, 1], x_length=7.5, y_length=2.6, tips=False, axis_config={"color": GREY_B, "include_ticks": False}).move_to(UP * 0.85)
            f = lambda x: 1 / (1 + np.exp(-(x - 5) * 1.1))
            lo, hi = f(0), f(10)
            g = lambda x: (f(x) - lo) / (hi - lo)
            cv = ax.plot(g, x_range=[0, 10], color=C_RANGE, stroke_width=5)
            ks = [1.2, 3.4, 4.1, 4.7, 5.2, 5.8, 6.6, 8.9]
            kd = VGroup(*[Dot(ax.c2p(x, 0), color=C_KEY, radius=0.09) for x in ks])
            n = 24
            bit = VGroup(*[Square(0.34, stroke_color=C_DIM, stroke_width=2) for _ in range(n)]).arrange(RIGHT, buff=0).move_to(DOWN * 1.65)
            on = [min(n - 1, int(g(x) * n)) for x in ks]
            assert len(set(on)) == len(on)
            self.play(FadeIn(t), Create(ax), LaggedStart(*[FadeIn(d, scale=2) for d in kd], lag_ratio=0.1))
            self.play(Create(cv), FadeIn(Text("where are the keys?", font_size=24, color=C_RANGE).move_to(LEFT * 2.0 + UP * 1.7)))
            self.play(FadeIn(bit))
            self.play(LaggedStart(*[bit[j].animate.set_fill(C_KEY, 0.9) for j in on], lag_ratio=0.1))
        with self.say("v_2"):
            self.clear_all(0.4)
            t = Text("SNARF", font_size=38, weight=BOLD, color=C_RANGE).to_edge(UP, buff=0.4)
            tr = VGroup(bullet_row("up to 50× fewer false positives (authors' tests)", True, 32), bullet_row("weak near the keys", False, 32)).arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to(UP * 0.3)
            self.play(FadeIn(t), FadeIn(tr[0], shift=UP * 0.2))
            self.play(FadeIn(tr[1], shift=UP * 0.2))
        with self.say("v_3"):
            self.clear_all(0.4)
            t = Text("Proteus", font_size=38, weight=BOLD, color=C_RANGE).to_edge(UP, buff=0.4)
            row = VGroup(pill("pruned tree", C_SURF, font_size=32), Text("+", font_size=44), pill("prefix Bloom filter", C_BLOOM, font_size=32)).arrange(RIGHT, buff=0.4).move_to(UP * 1.1)
            tn = VGroup(Text("sample queries", font_size=28, color=C_DIM), Arrow(LEFT * 0.6, RIGHT * 0.6, color=C_DIM), Text("best settings", font_size=30, color=C_NO)).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.8)
            self.play(FadeIn(t), FadeIn(row, shift=UP * 0.2))
            self.play(FadeIn(tn[0]))
            self.play(GrowArrow(tn[1]), FadeIn(tn[2]))
        with self.say("v_4"):
            self.clear_all(0.4)
            t = Text("Memento filter", font_size=38, weight=BOLD, color=C_RANGE).to_edge(UP, buff=0.4)
            ab = VGroup(*[bullet_row(s, True, 36) for s in ("add", "delete", "grow")]).arrange(RIGHT, buff=1.1).move_to(UP * 0.7)
            bs = pill("built on a quotient filter", C_FILTER, font_size=30).move_to(DOWN * 0.9)
            self.play(FadeIn(t), FadeIn(bs, shift=UP * 0.2))
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in ab], lag_ratio=0.4))
        with self.say("v_5"):
            self.clear_all(0.4)
            for k, (a, b, c) in enumerate([("short ranges", "Rosetta", C_ROSETTA), ("longer ranges, text", "SuRF", C_SURF), ("a guarantee", "Grafite", C_GRAFITE)]):
                y = 1.6 - 1.2 * k
                p = pill(a, c, font_size=30)
                p.move_to([0.2 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=36, weight=BOLD, color=c).move_to([0.8, y, 0], aligned_edge=LEFT)))
        self.clear_all()


# ======================================================================
class S09ProsCons(NarratedScene):
    def construct(self):
        self.section_title(8, "Pros and cons")
        pros = ["Can rule out a whole range", "Single items work too", "Never miss a key"]
        cons = ["More memory; long ranges cost", "Many can't be updated", "Some fail close to the keys"]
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
        self.section_title(9, "Where range filters help")
        with self.say("u_1"):
            ps = VGroup(pill("ranges are often empty", C_RANGE, font_size=36), Text("and", font_size=30, color=C_DIM), pill("checking is slow", C_FP, font_size=36)).arrange(DOWN, buff=0.35).move_to(UP * 0.4)
            self.play(FadeIn(ps[0], shift=UP * 0.2))
            self.play(FadeIn(ps[1:], shift=UP * 0.2))
        files = VGroup(*[VGroup(file_icon(BLUE_D, None, 1.4), filter_icon(C_RANGE, 0.6, None)).arrange(DOWN, buff=0.3) for _ in range(6)]).arrange(RIGHT, buff=0.85).move_to(DOWN * 0.6)
        q = pill("anything from 40 to 60?", C_RANGE, font_size=28).move_to(UP * 2.2)
        with self.say("u_2"):
            self.clear_all(0.4)
            self.play(LaggedStart(*[FadeIn(f[0]) for f in files], lag_ratio=0.12), FadeIn(q))
            ars = VGroup(*[Arrow(q.get_bottom(), f[0].get_top(), color=C_DIM, buff=0.12, stroke_width=3) for f in files])
            self.play(LaggedStart(*[GrowArrow(a) for a in ars], lag_ratio=0.12))
        with self.say("u_3"):
            self.play(LaggedStart(*[FadeIn(f[1], shift=UP * 0.2) for f in files], lag_ratio=0.12))
            self.play(*[f[0].animate.set_opacity(0.15) for k, f in enumerate(files) if k != 4], *[a.animate.set_opacity(0.0) for k, a in enumerate(ars) if k != 4],
                      ars[4].animate.set_color(C_MAYBE))
        with self.say("u_4"):
            self.clear_all(0.4)
            ln = KeyLine(12, 11, (0, 4, 8, 12)).shift(UP * 0.4)
            for m, s in zip(ln.nums, ("1:55", "2:00", "2:05", "2:10")):
                m.become(Text(s, font_size=24, color=C_DIM).move_to(m))
            ev = VGroup(*[ln.key(v) for v in (0.7, 1.5, 2.2, 9.1, 10.8)])
            bd = ln.band(4, 8)
            self.play(Create(ln), LaggedStart(*[FadeIn(e, scale=2) for e in ev], lag_ratio=0.15))
            self.play(FadeIn(bd), FadeIn(Text("nothing happened", font_size=30, weight=BOLD, color=C_NO).next_to(bd, UP, buff=0.3)))
        with self.say("u_5"):
            self.clear_all(0.4)
            fl = filter_icon(C_RANGE, 1.4, None).move_to(LEFT * 2.6 + UP * 0.4)
            db = database_icon(BLUE_B, "“Siberia”", 1.5).move_to(RIGHT * 3.8 + UP * 0.4)
            qs = pill("range?", C_RANGE, font_size=28).move_to(LEFT * 5.4 + UP * 0.4)
            a1 = Arrow(qs.get_right(), fl.get_left(), color=C_DIM, buff=0.15)
            a2 = Arrow(fl.get_right(), [db.get_left()[0], fl.get_y(), 0], color=C_MAYBE, buff=0.25)
            mb = Text("only if “maybe”", font_size=26, color=C_MAYBE).next_to(a2, UP, buff=0.15)
            self.play(FadeIn(qs), GrowArrow(a1), FadeIn(fl), FadeIn(db))
            self.play(GrowArrow(a2), FadeIn(mb))
        with self.say("u_6"):
            self.clear_all(0.4)
            ws = ["com.apple", "com.example.mail", "com.example.shop", "com.example.www", "com.ferry", "org.birds"]
            assert ws == sorted(ws)
            col = VGroup(*[Text(w, font=MONO, font_size=28, color=C_RANGE if w.startswith("com.example") else C_DIM) for w in ws]).arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in col], lag_ratio=0.12))
            bx = SurroundingRectangle(col[1:4], color=C_RANGE, buff=0.14, stroke_width=5)
            self.play(Create(bx), FadeIn(Text("one range", font_size=28, color=C_RANGE).next_to(bx, RIGHT, buff=0.4)))
        self.clear_all()


# ======================================================================
class S11NotUse(NarratedScene):
    def construct(self):
        self.section_title(10, "When not to use one")
        items = [("Only single items", "an ordinary filter"), ("Ranges are rarely empty", "nothing to skip"),
                 ("Keys in no useful order", "an ordinary filter"), ("Sorted data in fast memory", "just search it"),
                 ("A wrong “maybe” is unacceptable", "use an exact index")]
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
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_RANGE)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))
        with self.say("s_2"):
            ln = KeyLine(100, 10.5).shift(UP * 0.5)
            ks = VGroup(*[ln.key(v) for v in (8, 19, 68, 91)])
            bd = ln.band(32, 56)
            ab = VGroup(Text("A", font_size=30, color=C_RANGE).next_to(bd, DOWN, buff=0.2).align_to(bd, LEFT),
                        Text("B", font_size=30, color=C_RANGE).next_to(bd, DOWN, buff=0.2).align_to(bd, RIGHT))
            self.play(Create(ln), *[FadeIn(k) for k in ks])
            self.play(FadeIn(bd), FadeIn(ab))
            self.play(FadeIn(Text("anything here?", font_size=30, color=C_RANGE).next_to(bd, UP, buff=0.25)))
        body = [m for m in self.mobjects if m is not ttl]
        with self.say("s_3"):
            self.play(*[FadeOut(m) for m in body], run_time=0.4)
            t = BlockTree(KEYS, width=11.0, top=1.9, dy=0.78)
            for k in range(1, 5):
                self.play(FadeIn(t.level(k), shift=DOWN * 0.15), run_time=0.5)
            self.play(FadeIn(t.nums), run_time=0.4)
        with self.say("s_4"):
            self.play(FadeOut(t), run_time=0.4)
            tags = VGroup(*[fp_label(p, C_SURF, 26, 0.45 + 0.22 * len(p), 0.55) for p in PRUNED]).arrange(RIGHT, buff=0.15)
            su = VGroup(Text("SuRF", font_size=34, weight=BOLD, color=C_SURF), tags).arrange(DOWN, buff=0.35)
            pcs = VGroup(*[Line(ORIGIN, RIGHT * 3.2, stroke_color=c, stroke_width=7) for c in P_COL]).arrange(DOWN, buff=0.16)
            gr = VGroup(Text("Grafite", font_size=34, weight=BOLD, color=C_GRAFITE), pcs).arrange(DOWN, buff=0.35)
            VGroup(su, gr).arrange(RIGHT, buff=1.8).move_to(UP * 0.4)
            self.play(FadeIn(su, shift=UP * 0.2))
            self.play(FadeIn(gr, shift=UP * 0.2))
        with self.say("s_5"):
            self.play(FadeOut(su), FadeOut(gr), run_time=0.4)
            g = VGroup(pill("longer ranges", C_RANGE, font_size=34), Text("→", font_size=40), Text("more memory, or more errors", font_size=34)).arrange(RIGHT, buff=0.4).move_to(UP * 0.4)
            self.play(FadeIn(g))
        with self.say("s_6"):
            self.clear_all(0.4)
            for k, (a, b, c) in enumerate([("single items", "Bloom, cuckoo, xor …", C_ITEM), ("ranges, often empty", "range filter", C_RANGE)]):
                y = 1.1 - 1.4 * k
                p = pill(a, c, font_size=30)
                p.move_to([-0.6 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=36, weight=BOLD, color=c).move_to([0.0, y, 0], aligned_edge=LEFT)))
        with self.say("s_7"):
            self.clear_all(0.4)
            ln = KeyLine(100, 7).move_to(DOWN * 1.0)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)),
                      Create(ln), *[FadeIn(ln.key(v)) for v in (8, 22, 71, 90)], FadeIn(ln.band(36, 60)))
        self.wait(1)
        self.clear_all()
