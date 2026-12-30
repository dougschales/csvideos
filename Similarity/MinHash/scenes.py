"""MinHash: history, how it works, LSH, variants, and when to use it.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

from manim import *

from common import *
from sketch import TEXT_A, TEXT_B, jaccard, meet, shingles, signature, toy_hash

# ---------------------------------------------------------------- example data
SA, SB = shingles(TEXT_A), shingles(TEXT_B)
SHARED = [x for x in SA if x in SB]
ONLY_A = [x for x in SA if x not in SB]
ONLY_B = [x for x in SB if x not in SA]
ALL = SHARED + ONLY_A + ONLY_B
SIG_A, SIG_B = signature(SA), signature(SB)
SIG_C = signature(shingles("my cat sleeps on the warm sofa all day"))
MATCH = [a == b for a, b in zip(SIG_A, SIG_B)]
SHUFFLES = [sorted(ALL, key=lambda x: toy_hash(i, x)) for i in (0, 1)]
BANDS = [slice(i, i + 2) for i in range(0, 10, 2)]
SAME_BAND = [SIG_A[b] == SIG_B[b] for b in BANDS]
BIN_HASHES = sorted(toy_hash(0, x) for x in SA)
BINS = [min((h for h in BIN_HASHES if h // 200 == i), default=None) for i in range(5)]

# Sanity checks for the numbers spoken in the narration.
assert len(SA) == len(SB) == 8 and len(SHARED) == 6 and len(ONLY_A) == len(ONLY_B) == 2 and len(ALL) == 10
assert jaccard(SA, SB) == 0.6 and sum(MATCH) == 7
assert SHUFFLES[0][0] in SHARED and SHUFFLES[1][0] in ONLY_A
assert SAME_BAND == [False, True, True, False, False]
assert not any(SIG_C[b] in (SIG_A[b], SIG_B[b]) for b in BANDS)
assert round((0.6 * 0.4 / 10) ** 0.5, 2) == 0.15 and 0.5 / 100**0.5 == 0.05 and 0.5 / 400**0.5 == 0.025
assert meet(0.8) > 0.999 and round(meet(0.3), 2) == 0.05
assert BINS[0] is None and None not in BINS[1:]
assert round(64 / 3) == 21  # b-bit MinHash: 64 bits -> 1 bit, with 3 times as many samples


def color_of(x):
    return C_BOTH if x in SHARED else C_A if x in ONLY_A else C_B


def sig_row(values, color=C_MH, buff=0.12, **kw):
    return VGroup(*[num(v, color, **kw) for v in values]).arrange(RIGHT, buff=buff)


def sentence(text, special, color, font_size=32):
    """A sentence as separate words, with one word highlighted."""
    ws = VGroup(*[Text(w, font_size=font_size, color=color if w == special else WHITE,
                       weight=BOLD if w == special else NORMAL) for w in text.split()])
    # A common line height keeps the baselines level.
    for i, w in enumerate(ws):
        ref = Text("hg" + w.text, font_size=font_size)
        w.move_to(ref[2:]).shift(-ref.get_center())
        w.align_to([0, 0, 0], LEFT) if i == 0 else w.align_to([ws[i - 1].get_right()[0] + 0.22, 0, 0], LEFT)
    return ws


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        ttl = Text("MinHash", font_size=84, weight=BOLD, color=C_MH).move_to(UP * 0.7)
        sub = Text("Finding things that are nearly the same", font_size=34, color=C_DIM).next_to(ttl, DOWN, buff=0.4)
        self.play(Write(ttl), FadeIn(sub, shift=UP * 0.2), run_time=1.4)
        self.wait(1.2)
        self.clear_all()
        f1, f2 = file_icon(C_A, None, 2.6), file_icon(C_B, None, 2.6)
        VGroup(f1, f2).arrange(RIGHT, buff=3.6).move_to(UP * 0.6)
        with self.say("intro_1"):
            self.play(FadeIn(f1, shift=RIGHT * 0.3), FadeIn(f2, shift=LEFT * 0.3))
            q = Text("copy?", font_size=44, weight=BOLD, color=C_MAYBE).move_to(VGroup(f1, f2))
            self.play(FadeIn(q, scale=0.6))
            self.play(f2[1][1].animate.set_color(C_FP).set_stroke(width=6))
        with self.say("intro_2"):
            self.clear_all(0.4)
            grid = VGroup(*[file_icon(GREY_B, None, 0.55) for _ in range(75)]).arrange_in_grid(5, 15, buff=(0.32, 0.25)).move_to(UP * 0.7)
            self.play(LaggedStart(*[FadeIn(g) for g in grid], lag_ratio=0.02), run_time=1.6)
            for a, b, c in ((17, 40, C_A), (24, 58, C_B), (8, 66, C_BOTH)):
                self.play(grid[a].animate.set_color(c), grid[b].animate.set_color(c), run_time=0.7)
        with self.say("intro_3"):
            self.clear_all(0.4)
            for k, (sig, c) in enumerate(((SIG_A[2:7], C_A), (SIG_B[2:6] + [SIG_B[7]], C_B))):
                y = 1.6 - 2.1 * k
                f = file_icon(c, None, 1.5).move_to([-4.2, y, 0])
                r = sig_row(sig, C_MH, font_size=28, width=1.0, height=0.6).move_to([1.6, y, 0])
                self.play(FadeIn(f), GrowArrow(Arrow([-3.3, y, 0], [-1.6, y, 0], buff=0, color=C_DIM)), run_time=0.8)
                self.play(LaggedStart(*[FadeIn(n, shift=RIGHT * 0.2) for n in r], lag_ratio=0.15), run_time=0.8)
        with self.say("intro_4"):
            self.clear_all(0.4)
            items = ["A little history", "How it works", "Searching millions of items", "Variants", "Pros and cons", "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(str(i + 1), font_size=30, weight=BOLD, color=C_MH), Text(t, font_size=30)) for i, t in enumerate(items)])
            for i, r in enumerate(rows):
                r[0].move_to([-3.0, 2.3 - 0.75 * i, 0])
                r[1].move_to([-2.5, 2.3 - 0.75 * i, 0], aligned_edge=LEFT)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.3), run_time=3)
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")
        axis = Line(LEFT * 6.4, RIGHT * 6.4, color=C_DIM, stroke_width=3).move_to(UP * 2.2)
        body = VGroup()

        def event(x, year, name, color):
            d = Dot([x, 2.2, 0], color=color, radius=0.1)
            return VGroup(d, Text(str(year), font_size=26, weight=BOLD, color=color).next_to(d, UP, buff=0.18),
                          Text(name, font_size=22, color=color).next_to(d, DOWN, buff=0.2))

        def swap(new):
            nonlocal body
            if len(body):
                self.play(FadeOut(body), run_time=0.4)
            body = new

        def paper(who, title, color):
            return VGroup(Text(who, font_size=34), pill(title, color, font_size=28)).arrange(DOWN, buff=0.45).move_to(DOWN * 0.4)

        with self.say("hist_1"):
            pages = VGroup(*[file_icon(BLUE_D if i in (3, 4, 5, 12, 17) else GREY_C, None, 0.95) for i in range(20)]).arrange_in_grid(2, 10, buff=0.35).move_to(DOWN * 0.4)
            self.play(Create(axis), run_time=0.6)
            swap(pages)
            self.play(FadeIn(event(-5.1, "1990s", "copies everywhere", C_DIM)), LaggedStart(*[FadeIn(p, scale=0.6) for p in pages], lag_ratio=0.08), run_time=2.2)
        with self.say("hist_2"):
            swap(paper("Andrei Broder", "“On the Resemblance and Containment of Documents”", C_MH))
            self.play(FadeIn(event(-1.7, 1997, "MinHash", C_MH)), FadeIn(body, shift=UP * 0.2))
        with self.say("hist_3"):
            sq = VGroup(*[Square(0.42, stroke_width=0, fill_color=GREY_D, fill_opacity=0.9) for _ in range(30)]).arrange_in_grid(3, 10, buff=0.12)
            tx = VGroup(Text("30 million documents", font_size=30), Text("over 12 million with a copy\nor a near copy", font_size=30, weight=BOLD, color=C_MH)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            swap(VGroup(sq, tx).arrange(RIGHT, buff=0.7).move_to(DOWN * 0.5))
            self.play(FadeIn(sq), FadeIn(tx[0]))
            self.play(LaggedStart(*[s.animate.set_fill(C_MH) for s in sq[:12]], lag_ratio=0.08), FadeIn(tx[1]))
        with self.say("hist_4"):
            swap(paper("Piotr Indyk & Rajeev Motwani", "locality-sensitive hashing", C_LSH))
            self.play(FadeIn(event(1.7, 1998, "LSH", C_LSH)), FadeIn(body, shift=UP * 0.2))
        with self.say("hist_5"):
            swap(VGroup(pill("smaller", C_BOTH, 34), pill("faster", C_BOTH, 34), pill("cleaner AI training text", C_ITEM, 34)).arrange(RIGHT, buff=0.6).move_to(DOWN * 0.4))
            self.play(FadeIn(event(5.1, "2010 →", "variants, AI", C_BOTH)))
            for p in body:
                self.play(FadeIn(p, shift=UP * 0.2), run_time=0.7)
        self.clear_all()


# ======================================================================
class S03Jaccard(NarratedScene):
    def construct(self):
        self.section_title(2, "What does “similar” mean?")
        a, b = sentence(TEXT_A, "jumps", C_A), sentence(TEXT_B, "leaps", C_B)
        a.move_to(UP * 2.7 + RIGHT * 0.4)
        b.move_to(UP * 0.4 + RIGHT * 0.4)
        la = Text("A", font_size=40, weight=BOLD, color=C_A).move_to([-6.2, 2.7, 0])
        lb = Text("B", font_size=40, weight=BOLD, color=C_B).move_to([-6.2, 0.4, 0])
        with self.say("ja_1"):
            self.play(FadeIn(la), FadeIn(a, shift=RIGHT * 0.2))
            self.play(FadeIn(lb), FadeIn(b, shift=RIGHT * 0.2))
            self.play(Indicate(a[4], color=C_A), Indicate(b[4], color=C_B))
        cards = {}
        for name, sh, y in (("A", SA, 1.85), ("B", SB, -0.45)):
            for i, x in enumerate(sh):
                cards[name, x] = card(x, GREY_B).move_to([-4.1 + 2.8 * (i % 4), y - 0.58 * (i // 4), 0])
        with self.say("ja_2"):
            box = SurroundingRectangle(a[:2], color=C_MAYBE, buff=0.08)
            self.play(Create(box), run_time=0.5)
            for i, x in enumerate(SA):
                anim = [FadeIn(cards["A", x], shift=DOWN * 0.3)]
                if i:
                    anim.append(Transform(box, SurroundingRectangle(a[i:i + 2], color=C_MAYBE, buff=0.08)))
                self.play(*anim, run_time=0.6)
            self.play(FadeOut(box), run_time=0.3)
        with self.say("ja_3"):
            self.play(LaggedStart(*[FadeIn(cards["B", x], shift=DOWN * 0.3) for x in SB], lag_ratio=0.15), run_time=1.6)
        # Overlapping boxes rather than circles, so that no outline crosses a card.
        ca, cb = [RoundedRectangle(corner_radius=0.5, width=7.7, height=4.2, color=c, fill_opacity=0.12).move_to([x, 0.85, 0]) for c, x in ((C_A, -2.25), (C_B, 2.25))]
        with self.say("ja_4"):
            self.play(*[FadeOut(m) for m in (a, b, la, lb)], run_time=0.4)
            anims = []
            for i, x in enumerate(SHARED):
                p = [0, 2.3 - 0.58 * i, 0]
                anims += [cards["A", x].animate.move_to(p).set_color(C_BOTH), cards["B", x].animate.move_to(p).set_color(C_BOTH)]
            for n, xs, s, c in (("A", ONLY_A, -1, C_A), ("B", ONLY_B, 1, C_B)):
                anims += [cards[n, x].animate.move_to([3.75 * s, 1.05 - 0.6 * i, 0]).set_color(c) for i, x in enumerate(xs)]
            for m in cards.values():
                m[1].set_z_index(2)
            self.play(FadeIn(ca), FadeIn(cb), *anims, run_time=1.6)
            self.play(*[m[1].animate.set_color(WHITE) for m in cards.values()], run_time=0.3)
            self.play(FadeIn(Text("A", font_size=40, weight=BOLD, color=C_A).move_to([-5.5, 2.4, 0])), FadeIn(Text("B", font_size=40, weight=BOLD, color=C_B).move_to([5.5, 2.4, 0])))
        with self.say("ja_5"):
            f = MathTex(r"\frac{\text{shared}}{\text{all}} = \frac{6}{10} =", r"60\%", font_size=46).move_to(DOWN * 2.0)
            f[1].set_color(C_MAYBE)
            self.play(Write(f))
        with self.say("ja_6"):
            self.clear_all(0.4)
            self.play(Write(Text("Jaccard similarity", font_size=48, weight=BOLD, color=C_MH).move_to(UP * 2.6)))
            for x, off, v, t in ((-3.6, 1.15, "0", "nothing in common"), (3.6, 0.0, "1", "identical")):
                p = VGroup(Circle(0.95, color=C_A, fill_opacity=0.3).move_to([x - off, 0.7, 0]), Circle(0.95, color=C_B, fill_opacity=0.3).move_to([x + off, 0.7, 0]))
                self.play(FadeIn(p), FadeIn(Text(v, font_size=48, weight=BOLD).move_to([x, -1.0, 0])), FadeIn(Text(t, font_size=28, color=C_DIM).move_to([x, -1.75, 0])))
        with self.say("ja_7"):
            self.clear_all(0.4)
            doc = file_icon(C_A, None, 2.4).move_to([-4.6, 0.6, 0])
            many = VGroup(*[Rectangle(width=0.42, height=0.16, stroke_width=0, fill_color=C_A, fill_opacity=0.7) for _ in range(180)]).arrange_in_grid(15, 12, buff=0.1).move_to([1.6, 0.6, 0])
            self.play(FadeIn(doc))
            self.play(LaggedStart(*[FadeIn(m) for m in many], lag_ratio=0.01), run_time=1.8)
            self.play(FadeIn(Text("thousands of pieces", font_size=30, color=C_DIM).next_to(many, DOWN, buff=0.3)))
        self.clear_all()


# ======================================================================
class S04Shuffle(NarratedScene):
    def construct(self):
        self.section_title(3, "Shuffle, and look at the first card")
        slot = [np.array([0, 2.9 - 0.53 * i, 0]) for i in range(10)]
        cs = {x: card(x, color_of(x), width=2.8).move_to(slot[i]) for i, x in enumerate(ALL)}
        with self.say("sh_1"):
            self.play(LaggedStart(*[FadeIn(cs[x], shift=RIGHT * 0.4) for x in ALL], lag_ratio=0.15), run_time=2.2)
            key = VGroup(*[Text(t, font_size=26, color=c) for t, c in (("in both", C_BOTH), ("only in A", C_A), ("only in B", C_B))]).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([5.4, 2.2, 0])
            self.play(FadeIn(key))

        def shuffle(order):
            self.play(*[cs[x].animate.move_to([(-1) ** i * (0.5 + 0.12 * i), slot[i][1] * 0.4 + 0.3, 0]).rotate((-1) ** i * 0.25) for i, x in enumerate(order)], run_time=0.7)
            self.play(*[cs[x].animate.rotate(-(-1) ** i * 0.25).move_to(slot[i]) for i, x in enumerate(order)], run_time=0.9)

        def pointers(order):
            ia = next(i for i, x in enumerate(order) if x in SA)
            ib = next(i for i, x in enumerate(order) if x in SB)
            pa = VGroup(Text("first for A", font_size=26, color=C_A), Arrow(ORIGIN, RIGHT * 0.9, buff=0, color=C_A)).arrange(RIGHT, buff=0.15).next_to(slot[ia] + LEFT * 1.4, LEFT, buff=0.1)
            pb = VGroup(Arrow(ORIGIN, LEFT * 0.9, buff=0, color=C_B), Text("first for B", font_size=26, color=C_B)).arrange(RIGHT, buff=0.15).next_to(slot[ib] + RIGHT * 1.4, RIGHT, buff=0.1)
            return pa, pb

        def verdict(t, c):
            return Text(t, font_size=44, weight=BOLD, color=c).move_to([-4.7, 0.6, 0])

        with self.say("sh_2"):
            self.play(FadeOut(key), run_time=0.3)
            shuffle(SHUFFLES[0])
            pa, pb = pointers(SHUFFLES[0])
            self.play(FadeIn(pa, shift=RIGHT * 0.3))
            self.play(FadeIn(pb, shift=LEFT * 0.3))
        with self.say("sh_3"):
            v = verdict("match!", C_NO)
            self.play(Indicate(cs[SHUFFLES[0][0]], color=C_NO), FadeIn(v, scale=0.6))
        with self.say("sh_4"):
            self.play(*[FadeOut(m) for m in (pa, pb, v)], run_time=0.3)
            shuffle(SHUFFLES[1])
            pa, pb = pointers(SHUFFLES[1])
            self.play(FadeIn(pa, shift=RIGHT * 0.3))
            self.play(FadeIn(pb, shift=LEFT * 0.3))
            v = verdict("no match", C_FP)
            self.play(FadeIn(v, scale=0.6))
        with self.say("sh_5"):
            self.play(*[FadeOut(m) for m in (pa, pb, v)], run_time=0.3)
            self.play(*[cs[x].animate.move_to(slot[i]) for i, x in enumerate(ALL)], run_time=0.9)
            br = Brace(VGroup(*[cs[x] for x in SHARED]), RIGHT, color=C_BOTH)
            self.play(GrowFromCenter(br), FadeIn(Text("6 of 10", font_size=36, weight=BOLD, color=C_BOTH).next_to(br, RIGHT, buff=0.25)))
        with self.say("sh_6"):
            self.clear_all(0.4)
            eq = VGroup(Text("chance of a match", font_size=42, color=C_MH), Text("=", font_size=42), Text("similarity", font_size=42, color=C_MAYBE)).arrange(RIGHT, buff=0.4).move_to(UP * 1.0)
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.2) for e in eq], lag_ratio=0.4))
            self.play(FadeIn(Text("60%", font_size=60, weight=BOLD).move_to(DOWN * 0.6)))
        order = SHUFFLES[0]
        with self.say("sh_7"):
            self.clear_all(0.4)
            cs = {x: card(x, color_of(x), width=2.8).move_to(slot[i] + LEFT * 1.0) for i, x in enumerate(ALL)}
            ns = {x: Text(f"{toy_hash(0, x):03d}", font=MONO, font_size=26, color=C_MH).next_to(cs[x], RIGHT, buff=1.2) for x in ALL}
            hl = Text("hash", font_size=28, color=C_MH).move_to([3.4, 2.9, 0])
            self.play(*[FadeIn(c) for c in cs.values()])
            self.play(FadeIn(hl), LaggedStart(*[FadeIn(ns[x], shift=RIGHT * 0.5) for x in ALL], lag_ratio=0.1), run_time=1.6)
            self.wait(1)
            self.play(*[VGroup(cs[x], ns[x]).animate.shift(UP * (slot[i][1] - cs[x].get_center()[1])) for i, x in enumerate(order)], run_time=1.6)
        with self.say("sh_8"):
            r = SurroundingRectangle(VGroup(cs[order[0]], ns[order[0]]), color=C_MAYBE, buff=0.06)
            self.play(Create(r), FadeOut(hl), *[VGroup(cs[x], ns[x]).animate.set_opacity(0.25) for x in order[1:]])
            self.play(FadeIn(Text("MinHash", font_size=36, weight=BOLD, color=C_MAYBE).next_to(r, RIGHT, buff=0.4)))
        self.clear_all()


# ======================================================================
class S05Signature(NarratedScene):
    def construct(self):
        self.section_title(4, "The signature")
        xs = [-4.0 + 1.0 * i for i in range(10)]
        heads = VGroup(*[Text(f"h{i + 1}", font_size=24, color=C_DIM).move_to([x, 2.7, 0]) for i, x in enumerate(xs)])

        def row(sig, y, color):
            return VGroup(*[num(v, color).move_to([x, y, 0]) for v, x in zip(sig, xs)])

        a, b = row(SIG_A, 1.8, C_A), row(SIG_B, 0.9, C_B)
        la, lb = [Text(t, font_size=36, weight=BOLD, color=c).move_to([-5.4, y, 0]) for t, y, c in (("A", 1.8, C_A), ("B", 0.9, C_B))]
        with self.say("sg_1"):
            self.play(LaggedStart(*[FadeIn(h, shift=DOWN * 0.2) for h in heads], lag_ratio=0.15), run_time=1.8)
        with self.say("sg_2"):
            self.play(FadeIn(la))
            # The first column in full, then the rest.
            col = VGroup(*[Text(f"{v:03d}", font=MONO, font_size=22, color=C_DIM).move_to([xs[0], 1.8 - 0.42 * i, 0]) for i, v in enumerate(toy_hash(0, x) for x in SA)])
            self.play(FadeIn(col))
            self.play(col[SA.index(SHUFFLES[0][0])].animate.set_color(C_MAYBE).scale(1.3))
            self.play(FadeOut(col), FadeIn(a[0]))
            self.play(LaggedStart(*[FadeIn(n, shift=DOWN * 0.2) for n in a[1:]], lag_ratio=0.12), run_time=1.4)
        with self.say("sg_3"):
            self.play(FadeIn(lb), LaggedStart(*[FadeIn(n, shift=DOWN * 0.2) for n in b], lag_ratio=0.12), run_time=1.8)
        with self.say("sg_4"):
            marks = [(check_mark(scale=0.7) if m else cross_mark(scale=0.7)).move_to([x, 0.1, 0]) for m, x in zip(MATCH, xs)]
            self.play(LaggedStart(*[FadeIn(m, scale=0.5) for m in marks], lag_ratio=0.2), run_time=2.2)
            est = VGroup(Text("estimate: 7 of 10 = 70%", font_size=34, weight=BOLD, color=C_MH), Text("true: 60%", font_size=34, color=C_NO)).arrange(RIGHT, buff=1.0).move_to(DOWN * 1.0)
            self.play(FadeIn(est[0]))
            self.play(FadeIn(est[1]))
        with self.say("sg_5"):
            self.play(FadeIn(Text("typical error with 10 numbers: about 15 points", font_size=28, color=C_MAYBE).move_to(DOWN * 2.0)))
        with self.say("sg_6"):
            self.clear_all(0.4)
            ttl, rs = bar_chart("Typical error (at most)", [("10 numbers", 15.8, C_MH, "16 points"), ("100 numbers", 5, C_MH, "5 points"), ("400 numbers", 2.5, C_MH, "2.5 points")], scale=0.36, top=1.3, dy=1.15)
            self.play(FadeIn(ttl), grow_bar(rs[0]))
            self.play(grow_bar(rs[1]))
            self.play(grow_bar(rs[2]))
        with self.say("sg_7"):
            self.clear_all(0.4)
            for y, n, s in ((1.5, "a short note", 0.9), (-0.7, "a whole book", 2.0)):
                f = file_icon(C_A, None, s).move_to([-4.7, y, 0])
                box = labeled_box("800 bytes", "100 numbers", C_MH, 3.2, 1.3, 30).move_to([3.6, y, 0])
                self.play(FadeIn(f), FadeIn(Text(n, font_size=28).move_to([-1.9, y + 0.35, 0])), GrowArrow(Arrow([-3.4, y, 0], [1.7, y, 0], buff=0, color=C_DIM, max_tip_length_to_length_ratio=0.06)), FadeIn(box))
        self.clear_all()


# ======================================================================
class S06LSH(NarratedScene):
    def construct(self):
        self.section_title(5, "Searching millions of items")
        with self.say("ls_1"):
            t1 = Text("1,000,000 documents", font_size=44).move_to(UP * 1.6)
            t2 = Text("≈ 500,000,000,000 pairs", font_size=52, weight=BOLD, color=C_FP).move_to(DOWN * 0.3)
            self.play(FadeIn(t1))
            self.play(GrowArrow(Arrow(t1.get_bottom(), t2.get_top(), buff=0.2, color=C_DIM)), FadeIn(t2, scale=0.8))
        with self.say("ls_2"):
            self.clear_all(0.4)
            dots = [Dot([5.2 * np.cos(k * TAU / 14) * 0.8, 0.5 + 2.2 * np.sin(k * TAU / 14), 0], radius=0.13, color=C_ITEM) for k in range(14)]
            lines = {(i, j): Line(dots[i].get_center(), dots[j].get_center(), stroke_width=1.5, color=GREY_C) for i in range(14) for j in range(i)}
            self.play(*[FadeIn(d) for d in dots], *[FadeIn(q) for q in lines.values()])
            keep = [(5, 3), (11, 9)]
            self.play(*[lines[k].animate.set_color(C_LSH).set_stroke(width=7) if k in keep else FadeOut(lines[k]) for k in lines], run_time=1.4)
        self.clear_all(0.4)
        docs = [("A", SIG_A, C_A), ("B", SIG_B, C_B), ("C", SIG_C, GREY_B)]
        rows, labs = [], []
        for k, (n, sig, c) in enumerate(docs):
            y = 2.7 - 0.85 * k
            rows.append(VGroup(*[num(v, c).move_to([-4.5 + 0.92 * i, y, 0]) for i, v in enumerate(sig)]))
            labs.append(Text(n, font_size=36, weight=BOLD, color=c).move_to([-5.9, y, 0]))
        with self.say("ls_3"):
            self.play(*[FadeIn(m) for m in rows + labs])
            self.play(*[r[i].animate.shift(RIGHT * 0.42 * (i // 2)) for r in rows for i in range(10)])
        buckets = VGroup()

        def bucket(x, sig, b):
            box = RoundedRectangle(corner_radius=0.12, width=2.8, height=1.0, stroke_color=C_LSH, fill_color=C_LSH, fill_opacity=0.1).move_to([x, -1.75, 0])
            lab = Text(", ".join(f"{v:03d}" for v in sig[b]), font=MONO, font_size=24, color=C_LSH).next_to(box, UP, buff=0.12)
            return VGroup(box, lab)

        band = BANDS[1]
        hl = SurroundingRectangle(VGroup(*[r[band] for r in rows]), color=C_LSH, buff=0.08)

        def drop(k, bk, dx):
            n, _, c = docs[k]
            t = Text(n, font_size=34, weight=BOLD, color=c).move_to(bk[0].get_center() + RIGHT * dx)
            self.play(TransformFromCopy(labs[k], t), run_time=0.9)
            return t

        with self.say("ls_4"):
            self.play(Create(hl))
            b1 = bucket(-2.0, SIG_A, band)
            self.play(FadeIn(b1))
            ta = drop(0, b1, -0.5)
        with self.say("ls_5"):
            tb = drop(1, b1, 0.5)
            self.play(b1[0].animate.set_fill(C_LSH, 0.4))
            b2 = bucket(2.6, SIG_C, band)
            self.play(FadeIn(b2))
            tc = drop(2, b2, 0)
        with self.say("ls_6"):
            self.play(*[FadeOut(m) for m in (b1, b2, ta, tb, tc, hl)], run_time=0.4)
            self.play(rows[2].animate.set_opacity(0.25), labs[2].animate.set_opacity(0.25), run_time=0.4)
            for b, same in zip(BANDS, SAME_BAND):
                g = VGroup(rows[0][b], rows[1][b])
                r = SurroundingRectangle(g, color=C_NO if same else GREY_C, buff=0.08, stroke_width=6 if same else 3)
                m = (check_mark(scale=0.7) if same else cross_mark(GREY_C, 0.6)).move_to([g.get_center()[0], 0.15, 0])
                self.play(Create(r), FadeIn(m), run_time=0.5)
            self.play(FadeIn(pill("candidate pair:  A and B", C_LSH, 34).move_to(DOWN * 1.4)))
        with self.say("ls_7"):
            self.clear_all(0.4)
            total = Rectangle(width=10, height=1.3, stroke_width=0, fill_color=GREY_D, fill_opacity=0.6).move_to(UP * 0.8)
            part = Rectangle(width=0.14, height=1.3, stroke_width=0, fill_color=C_LSH, fill_opacity=1).align_to(total, LEFT).align_to(total, UP)
            self.play(FadeIn(total), FadeIn(Text("never looked at", font_size=32, color=C_DIM).move_to(total)))
            self.play(FadeIn(part), FadeIn(Text("candidates", font_size=30, weight=BOLD, color=C_LSH).next_to(part, DOWN, buff=0.3).align_to(total, LEFT)))
        with self.say("ls_8"):
            self.clear_all(0.4)
            ax = Axes(x_range=[0, 1, 0.2], y_range=[0, 1, 0.5], x_length=8.2, y_length=3.7, axis_config=dict(color=C_DIM, include_tip=False)).move_to(UP * 0.75 + RIGHT * 0.4)
            xl = VGroup(*[Text(f"{p}%", font_size=22, color=C_DIM).next_to(ax.c2p(p / 100, 0), DOWN, buff=0.2) for p in range(0, 101, 20)])
            yl = VGroup(*[Text(f"{p}%", font_size=22, color=C_DIM).next_to(ax.c2p(0, p / 100), LEFT, buff=0.2) for p in (50, 100)])
            xt = Text("similarity", font_size=26).next_to(ax, DOWN, buff=0.6)
            yt = Text("chance to meet", font_size=26).rotate(PI / 2).next_to(yl, LEFT, buff=0.3)
            head = Text("20 bands of 5 numbers", font_size=30, weight=BOLD, color=C_LSH).move_to(UP * 3.3)
            curve = ax.plot(meet, x_range=[0, 1, 0.01], color=C_LSH, stroke_width=6)
            self.play(Create(ax), *[FadeIn(m) for m in (xl, yl, xt, yt, head)])
            self.play(Create(curve), run_time=2.2)
        with self.say("ls_9"):
            marks = VGroup()
            for s, t, c, d in ((0.8, "80% alike: 99.9%+", C_NO, DR), (0.3, "30% alike: 5%", C_MAYBE, UL)):
                p = Dot(ax.c2p(s, meet(s)), color=c, radius=0.13)
                lab = Text(t, font_size=26, weight=BOLD, color=c).next_to(p, d, buff=0.2)
                if s == 0.3:
                    lab.move_to(ax.c2p(0.17, 0.27))
                marks.add(p, lab)
                self.play(FadeIn(p, scale=2), FadeIn(lab))
                self.wait(1)
        with self.say("ls_10"):
            self.play(FadeOut(marks), FadeOut(head), curve.animate.set_stroke(opacity=0.35), run_time=0.5)
            for r, b, t, c in ((10, 20, "longer bands", C_A), (5, 100, "more bands", C_BOTH)):
                q = ax.plot(lambda s: meet(s, b, r), x_range=[0, 1, 0.01], color=c, stroke_width=6)
                pos = ax.c2p(0.89, 0.3) if r == 10 else ax.c2p(0.17, 0.72)
                self.play(Create(q), FadeIn(Text(t, font_size=26, weight=BOLD, color=c).move_to(pos)), run_time=1.4)
        self.clear_all()


# ======================================================================
class S07Variants(NarratedScene):
    def construct(self):
        self.section_title(6, "Faster and smaller versions")

        def head(t, c):
            return Text(t, font_size=38, weight=BOLD, color=c).to_edge(UP, buff=0.45)

        with self.say("v_1"):
            self.play(FadeIn(head("The weak spot", C_FP)))
            p = card("over the", C_A, 2.6, 0.6, 28).move_to([-4.6, 0.4, 0])
            hs = VGroup(*[Square(0.3, stroke_width=0, fill_color=C_MH, fill_opacity=0.8) for _ in range(100)]).arrange_in_grid(10, 10, buff=0.1).move_to([2.2, 0.55, 0])
            self.play(FadeIn(p), GrowArrow(Arrow([-3.1, 0.4, 0], [-0.1, 0.4, 0], buff=0, color=C_DIM)))
            self.play(LaggedStart(*[FadeIn(h, scale=0.4) for h in hs], lag_ratio=0.015), run_time=1.8)
            self.play(FadeIn(Text("× 100", font_size=40, weight=BOLD, color=C_FP).next_to(hs, RIGHT, buff=0.4)))
        L, W = -5.5, 11.0
        x_of = lambda h: L + W * h / 1000
        with self.say("v_2"):
            self.clear_all(0.4)
            self.play(FadeIn(head("One permutation hashing", C_BOTH)))
            line = Line([L, 1.0, 0], [L + W, 1.0, 0], color=C_DIM, stroke_width=4)
            ds = VGroup(*[Dot([x_of(h), 1.0, 0], radius=0.12, color=C_A) for h in BIN_HASHES])
            self.play(Create(line), LaggedStart(*[FadeIn(d, shift=DOWN * 0.5) for d in ds], lag_ratio=0.1))
            self.play(LaggedStart(*[Create(Line([x_of(200 * i), 1.45, 0], [x_of(200 * i), 0.55, 0], color=C_BOTH, stroke_width=4)) for i in range(6)], lag_ratio=0.1))
            out = []
            for i, h in enumerate(BINS):
                n = num("" if h is None else h, GREY_C if h is None else C_MH, 28, 1.2, 0.65).move_to([x_of(200 * i + 100), -0.6, 0])
                out.append(n)
            self.play(*[ds[BIN_HASHES.index(h)].animate.set_color(C_MAYBE).scale(1.3) for h in BINS if h is not None], run_time=0.7)
            self.play(LaggedStart(*[FadeIn(n, shift=DOWN * 0.3) for n in out], lag_ratio=0.15))
        with self.say("v_3"):
            em = Text("empty", font_size=26, color=C_FP).next_to(out[0], DOWN, buff=0.25)
            self.play(FadeIn(em), Indicate(out[0], color=C_FP))
            arr = CurvedArrow(out[1].get_bottom() + DOWN * 0.1, out[0].get_bottom() + DOWN * 0.1, angle=-PI / 2.5, color=C_BOTH)
            new = num(BINS[1], C_BOTH, 28, 1.2, 0.65).move_to(out[0])
            self.play(FadeOut(em), Create(arr))
            self.play(FadeOut(out[0]), FadeIn(new))
        with self.say("v_4"):
            self.clear_all(0.4)
            self.play(FadeIn(head("b-bit MinHash", C_MAYBE)))
            rows = VGroup()
            for k, v in enumerate(SIG_A[2:6]):
                bits = VGroup(*[Text(b, font=MONO, font_size=32) for b in f"{v:010b}"]).arrange(RIGHT, buff=0.16)
                y = 1.7 - 0.8 * k
                rows.add(VGroup(num(v).move_to([-4.0, y, 0]), bits.move_to([0.6, y, 0])))
            self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.2))
            self.play(*[r[1][:-1].animate.set_opacity(0.2) for r in rows], *[r[1][-1].animate.set_color(C_MAYBE).scale(1.3) for r in rows], *[r[0].animate.set_opacity(0.3) for r in rows])
        with self.say("v_5"):
            self.clear_all(0.4)
            ttl, rs = bar_chart("Space for the same accuracy (at least 50% alike)", [("64-bit MinHash", 64, C_MH, "64 bits"), ("1-bit MinHash", 3, C_MAYBE, "1 bit × 3 as many")], scale=0.095, x0=-2.4, top=1.0, dy=1.4)
            self.play(FadeIn(ttl), grow_bar(rs[0]))
            self.play(grow_bar(rs[1]))
            self.play(FadeIn(Text("about 21× smaller", font_size=38, weight=BOLD, color=C_MAYBE).move_to(DOWN * 1.8)))
        with self.say("v_6"):
            self.clear_all(0.4)
            self.play(FadeIn(head("KMV, or “bottom-k”", C_NO)))
            line = Line([L, 0.9, 0], [L + W, 0.9, 0], color=C_DIM, stroke_width=4)
            ds = VGroup(*[Dot([x_of(h), 0.9, 0], radius=0.13, color=GREY_C) for h in BIN_HASHES])
            self.play(Create(line), FadeIn(ds))
            self.play(ds[:4].animate.set_color(C_NO))
            keep = VGroup(*[num(h, C_NO, 28, 1.2, 0.65) for h in BIN_HASHES[:4]]).arrange(RIGHT, buff=0.2).move_to(DOWN * 0.6)
            self.play(FadeIn(keep, shift=DOWN * 0.3), FadeIn(Text("the k smallest, from one hash", font_size=28, color=C_DIM).move_to(DOWN * 1.6)))
        with self.say("v_7"):
            self.clear_all(0.4)
            self.play(FadeIn(head("SimHash", C_ITEM)))
            o = np.array([-1.8, -1.6, 0])
            v1, v2 = [Arrow(o, o + 4.0 * np.array([np.cos(t), np.sin(t), 0]), buff=0, color=c, stroke_width=7) for t, c in ((0.25, C_A), (0.95, C_B))]
            arc = Arc(radius=1.3, start_angle=0.25, angle=0.7, arc_center=o, color=C_MAYBE, stroke_width=6)
            self.play(GrowArrow(v1), GrowArrow(v2))
            self.play(Create(arc), FadeIn(Text("angle", font_size=28, color=C_MAYBE).move_to(o + 2.1 * np.array([np.cos(0.6), np.sin(0.6), 0]))))
        self.clear_all()


# ======================================================================
class S08ProsCons(NarratedScene):
    def construct(self):
        self.section_title(7, "Pros and cons")
        pros = ["Tiny, fixed-size signatures", "Predictable error", "Fast search with LSH"]
        cons = ["Basic version is slow to build", "Doesn't understand meaning", "Weak when sizes differ a lot"]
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
class S09Uses(NarratedScene):
    def construct(self):
        self.section_title(8, "Where it shines")
        with self.say("u_1"):
            g = VGroup(*[file_icon(GREY_C, None, 0.75) for _ in range(48)]).arrange_in_grid(4, 12, buff=0.3).move_to(UP * 0.6)
            self.play(LaggedStart(*[FadeIn(f) for f in g], lag_ratio=0.02))
            self.play(*[g[i].animate.set_color(C_MH).scale(1.2) for i in (15, 32)])
        with self.say("u_2"):
            self.clear_all(0.4)
            bar = RoundedRectangle(corner_radius=0.3, width=8, height=0.65, stroke_color=C_DIM).move_to(UP * 2.7)
            q = Text("pancake recipe", font_size=28).move_to(bar).align_to(bar.get_left() + RIGHT * 0.4, LEFT)
            res = VGroup(*[RoundedRectangle(corner_radius=0.1, width=8, height=0.6, stroke_color=c, fill_color=c, fill_opacity=0.25) for c in (C_A, C_A, C_A, C_B, C_BOTH)]).arrange(DOWN, buff=0.2).move_to(DOWN * 0.1)
            self.play(FadeIn(bar), FadeIn(q))
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in res], lag_ratio=0.15))
            self.play(*[FadeOut(r, shift=RIGHT * 1.5) for r in res[1:3]])
            self.play(res[3:].animate.shift(UP * 1.6))
        with self.say("u_3"):
            self.clear_all(0.4)
            t = Text("GPT-3 training text", font_size=36, weight=BOLD).move_to(UP * 2.2)
            full = Rectangle(width=9, height=1.1, stroke_width=0, fill_color=C_ITEM, fill_opacity=0.8).move_to(LEFT * 0.5 + UP * 0.5)
            cut = Rectangle(width=1, height=1.1, stroke_width=0, fill_color=C_FP, fill_opacity=0.8).next_to(full, RIGHT, buff=0)
            self.play(FadeIn(t), FadeIn(full), FadeIn(cut))
            self.play(cut.animate.shift(RIGHT * 0.5 + DOWN * 0.3).set_opacity(0.4), FadeIn(Text("about 10% near copies removed", font_size=32, color=C_FP).move_to(DOWN * 1.2)))
        with self.say("u_4"):
            self.clear_all(0.4)
            a, b = "ACGTTGCAAGCTTACG", "ACGTTGCTAGCTTACG"
            gs = VGroup(*[VGroup(*[Text(ch, font=MONO, font_size=40, color=C_FP if x != y else c) for ch, x, y in zip(s, a, b)]).arrange(RIGHT, buff=0.22) for s, c in ((a, C_A), (b, C_B))]).arrange(DOWN, buff=0.5).move_to(UP * 1.5)
            self.play(LaggedStart(*[FadeIn(c) for r in gs for c in r], lag_ratio=0.03))
            self.play(FadeIn(Text("Mash", font_size=44, weight=BOLD, color=C_MH).move_to(DOWN * 0.5)))
            self.play(FadeIn(Text("54,118 genomes in 33 hours of processor time", font_size=30).move_to(DOWN * 1.4)))
        with self.say("u_5"):
            self.clear_all(0.4)
            self.play(FadeIn(Text("Google News", font_size=38, weight=BOLD, color=C_ITEM).move_to(UP * 2.9)))
            ppl = VGroup(*[person_icon(c, 1.5) for c in (C_MH, C_MH, GREY_B)]).arrange(DOWN, buff=0.45).move_to([-3.6, 0.2, 0])
            news = VGroup(*[file_icon(BLUE_D, None, 1.05) for _ in range(4)]).arrange(DOWN, buff=0.2).move_to([3.0, 0.1, 0])
            self.play(FadeIn(ppl), FadeIn(news))
            links = {0: (0, 1, 2), 1: (0, 1), 2: (3,)}
            self.play(LaggedStart(*[Create(Line(ppl[p].get_right() + RIGHT * 0.15, news[n].get_left() + LEFT * 0.15, color=C_MH if p < 2 else GREY_B, stroke_width=3)) for p in links for n in links[p]], lag_ratio=0.2))
            self.play(Create(SurroundingRectangle(ppl[:2], color=C_MH, buff=0.15)))
        self.clear_all()


# ======================================================================
class S10NotUse(NarratedScene):
    def construct(self):
        self.section_title(9, "When not to use it")
        items = [("Only exact copies", "an ordinary hash"), ("Same meaning, other words", "embeddings"),
                 ("Few items, or small sets", "compare directly"), ("Something small inside something big", "containment methods"),
                 ("What changed, and where", "a diff tool")]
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
class S11Summary(NarratedScene):
    def construct(self):
        with self.say("s_1"):
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_MH)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))
        with self.say("s_2"):
            cs = VGroup(*[card(x, color_of(x), 2.4) for x in ONLY_A + SHARED + ONLY_B]).arrange_in_grid(2, 5, buff=0.15, flow_order="dr").move_to(UP * 1.1)
            f = Text("6 shared of 10  =  60%", font_size=38, weight=BOLD, color=C_BOTH).move_to(DOWN * 0.7)
            self.play(LaggedStart(*[FadeIn(c) for c in cs], lag_ratio=0.08))
            self.play(FadeIn(f))
        with self.say("s_3"):
            self.play(FadeOut(cs), FadeOut(f), run_time=0.4)
            pile = VGroup(*[card(x, color_of(x), 2.8) for x in SHUFFLES[0][:5]]).arrange(DOWN, buff=0.12).move_to(UP * 0.9)
            t = Text("chance of a match = similarity", font_size=36, weight=BOLD, color=C_MH).move_to(DOWN * 1.6)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in pile], lag_ratio=0.1))
            r = SurroundingRectangle(pile[0], color=C_MAYBE, buff=0.05)
            self.play(Create(r), pile[1:].animate.set_opacity(0.3), FadeIn(t))
        with self.say("s_4"):
            self.play(*[FadeOut(m) for m in (pile, r, t)], run_time=0.4)
            a, b = sig_row(SIG_A, C_A).move_to(UP * 1.4), sig_row(SIG_B, C_B).move_to(UP * 0.6)
            ms = VGroup(*[(check_mark(scale=0.6) if m else cross_mark(scale=0.6)).move_to([n.get_center()[0], -0.15, 0]) for m, n in zip(MATCH, a)])
            t = Text("7 of 10 match: about 70%", font_size=36, weight=BOLD, color=C_MH).move_to(DOWN * 1.2)
            self.play(FadeIn(a), FadeIn(b))
            self.play(FadeIn(ms), FadeIn(t))
        with self.say("s_5"):
            self.play(*[FadeOut(m) for m in (a, b, ms, t)], run_time=0.4)
            bs = VGroup(*[RoundedRectangle(corner_radius=0.15, width=3, height=1.4, stroke_color=C_LSH, fill_color=C_LSH, fill_opacity=0.12) for _ in range(3)]).arrange(RIGHT, buff=0.6).move_to(DOWN * 0.4)
            self.play(FadeIn(bs))
            self.play(*[FadeIn(Text(n, font_size=44, weight=BOLD, color=c).move_to(bs[k].get_center() + RIGHT * dx), shift=DOWN * 1.2) for n, c, k, dx in (("A", C_A, 0, -0.6), ("B", C_B, 0, 0.6), ("C", GREY_B, 2, 0))])
        with self.say("s_6"):
            self.clear_all(0.4)
            for k, (a, b, c) in enumerate([("exact copies", "an ordinary hash", GREY_B), ("the same meaning", "embeddings", C_ITEM), ("nearly the same pieces", "MinHash", C_MH)]):
                y = 1.7 - 1.2 * k
                p = pill(a, c, font_size=30)
                p.move_to([-0.6 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=34, weight=BOLD, color=c).move_to([0.0, y, 0], aligned_edge=LEFT)))
        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)), FadeIn(sig_row(SIG_A).move_to(DOWN * 0.9)))
        self.wait(1)
        self.clear_all()
