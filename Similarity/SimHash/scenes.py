"""SimHash: history, how it works, searching, variants, and when to use it.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

from manim import *

from common import *
from sketch import TEXT_A, TEXT_B, TEXT_C, angle, distance, hash_bits, shingles, simhash, totals

# ---------------------------------------------------------------- example data
SA, SB, SC = shingles(TEXT_A), shingles(TEXT_B), shingles(TEXT_C)
NEW = [x for x in SB if x not in SA]
TOT_A, TOT_B = totals(SA), totals(SB)
FP_A, FP_B, FP_C = simhash(SA), simhash(SB), simhash(SC)
FLIPPED = [i for i in range(8) if FP_A[i] != FP_B[i]]
ORD_A, ORD_B = hash_bits(TEXT_A, 32), hash_bits(TEXT_B, 32)
SIM_A, SIM_B = simhash(SA, 32), simhash(SB, 32)
THETA = angle(SA, SB)
LONG = simhash(SA, 64)
EDITS = (5, 23, 58)  # three changed bits, in blocks 1, 2 and 4
LONG2 = [b ^ (i in EDITS) for i, b in enumerate(LONG)]


def typical_error(n):
    """Typical error of the estimated angle, in degrees."""
    p = THETA / 180
    return 180 * (p * (1 - p) / n) ** 0.5


# Sanity checks for the numbers spoken in the narration.
assert len(SA) == len(SB) == 8 and len(NEW) == 2
assert distance(ORD_A, ORD_B) == 17 and distance(SIM_A, SIM_B) == 6
assert 0 not in TOT_A + TOT_B and TOT_A[0] == -2 and sum(hash_bits(x)[0] for x in SA) == 3
assert len(FLIPPED) == 2 and round(THETA) == 41 and round(angle(SA, SC)) == 90 and distance(FP_A, FP_C) == 4
assert round(typical_error(64)) in (9, 10) and round(typical_error(256)) == 5
assert 2**33 * 8 == 64 * 2**30 and {i // 16 for i in EDITS} == {0, 1, 3}
assert 2**34 // 2**16 == 262144 and 2**34 // 2**31 == 8  # entries per lookup, as in the Google paper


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


def ray(theta, color, length, origin, width=8):
    d = np.array([np.cos(theta), np.sin(theta), 0])
    return Arrow(origin, origin + length * d, buff=0, color=color, stroke_width=width, max_tip_length_to_length_ratio=0.12)


def heading(t, c):
    return Text(t, font_size=38, weight=BOLD, color=c).to_edge(UP, buff=0.45)


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        ttl = Text("SimHash", font_size=84, weight=BOLD, color=C_SH).move_to(UP * 0.7)
        sub = Text("Similar things, similar fingerprints", font_size=34, color=C_DIM).next_to(ttl, DOWN, buff=0.4)
        self.play(Write(ttl), FadeIn(sub, shift=UP * 0.2), run_time=1.4)
        self.wait(1.2)
        self.clear_all()

        def pair(fa, fb, on):
            g = []
            for y, c, fp in ((1.7, C_A, fa), (-0.6, C_B, fb)):
                f = file_icon(c, None, 1.7).move_to([-4.8, y, 0])
                ar = Arrow([-3.8, y, 0], [-2.2, y, 0], buff=0, color=C_DIM)
                g.append((f, ar, bits(fp, 0.55, on=on, font_size=26).move_to([1.3, y, 0])))
            g[1][0][1][1].set_color(C_FP).set_stroke(width=6)
            return g

        with self.say("intro_1"):
            g = pair(ORD_A[:8], ORD_B[:8], GREY_B)
            for f, ar, b in g:
                self.play(FadeIn(f), GrowArrow(ar), run_time=0.7)
                self.play(LaggedStart(*[FadeIn(x, scale=0.6) for x in b], lag_ratio=0.08), run_time=0.7)
        with self.say("intro_2"):
            q = Text("any relation?", font_size=36, weight=BOLD, color=C_MAYBE).move_to([1.3, 0.55, 0])
            self.play(FadeIn(q, scale=0.7))
        with self.say("intro_3"):
            h = pair(FP_A, FP_B, C_SH)
            self.play(FadeOut(q), *[FadeOut(x[2]) for x in g], run_time=0.5)
            self.play(*[LaggedStart(*[FadeIn(x, scale=0.6) for x in r[2]], lag_ratio=0.08) for r in h])
            self.play(*[Create(SurroundingRectangle(VGroup(h[0][2][i], h[1][2][i]), color=C_MAYBE, buff=0.06)) for i in FLIPPED])
        with self.say("intro_4"):
            self.clear_all(0.4)
            items = ["A little history", "How it works, and why", "Searching billions of pages", "Improvements and relatives", "SimHash or MinHash?", "Where to use it, and where not to"]
            rows = VGroup(*[VGroup(Text(str(i + 1), font_size=30, weight=BOLD, color=C_SH), Text(t, font_size=30)) for i, t in enumerate(items)])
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

        def event(x, year, name, color):
            d = Dot([x, 2.2, 0], color=color, radius=0.1)
            return VGroup(d, Text(str(year), font_size=26, weight=BOLD, color=color).next_to(d, UP, buff=0.18),
                          Text(name, font_size=22, color=color).next_to(d, DOWN, buff=0.2))

        rng = np.random.default_rng(4)
        with self.say("hist_1"):
            self.play(Create(axis), FadeIn(event(-5.0, 1995, "random cuts", C_LSH)), run_time=0.9)
            pts = [np.array([2.3 * np.cos(t) * r, -0.6 + 1.35 * np.sin(t) * r, 0]) for t, r in zip(np.arange(10) * TAU / 10, rng.uniform(0.6, 1, 10))]
            dots = VGroup(*[Dot(p, radius=0.13, color=C_ITEM) for p in pts])
            edges = VGroup(*[Line(pts[i], pts[j], color=GREY_C, stroke_width=2) for i in range(10) for j in range(i) if (i * j + i) % 3 == 0])
            names = Text("Michel Goemans\n& David Williamson", font_size=26, line_spacing=0.8).move_to([-4.6, -0.6, 0])
            self.play(FadeIn(names), Create(edges), FadeIn(dots), run_time=1.4)
        with self.say("hist_2"):
            o = np.array([0, -0.6, 0])
            rays = VGroup(*[Arrow(o, o + 1.45 * (p - o) / np.linalg.norm(p - o), buff=0, color=C_ITEM, stroke_width=5) for p in pts])
            self.play(FadeOut(edges), ReplacementTransform(dots, rays), run_time=1.2)
            t = 0.75  # between two arrows
            d, n = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0])
            cut = DashedLine(o - 2.6 * d, o + 2.6 * d, color=C_MAYBE, stroke_width=6)
            self.play(Create(cut))
            self.play(*[r.animate.set_color(C_BOTH if np.dot(p - o, n) > 0 else C_LSH) for r, p in zip(rays, pts)])
        with self.say("hist_3"):
            self.play(*[FadeOut(m) for m in (names, rays, cut)], run_time=0.4)
            body = VGroup(Text("Moses Charikar", font_size=34), pill("“Similarity Estimation Techniques from Rounding Algorithms”", C_SH, 26)).arrange(DOWN, buff=0.45).move_to(DOWN * 0.4)
            self.play(FadeIn(event(-1.7, 2002, "SimHash", C_SH)), FadeIn(body, shift=UP * 0.2))
        with self.say("hist_4"):
            self.play(FadeOut(body), run_time=0.4)
            pages = VGroup(*[file_icon(BLUE_D, None, 0.6) for _ in range(24)]).arrange_in_grid(3, 8, buff=0.2)
            tx = VGroup(Text("8 billion web pages", font_size=32), Text("64 bits per page", font_size=32, weight=BOLD, color=C_SH)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
            body = VGroup(pages, tx).arrange(RIGHT, buff=0.9).move_to(DOWN * 0.6)
            self.play(FadeIn(event(1.7, 2007, "Google's crawler", C_BOTH)), FadeIn(body[0]))
            self.play(FadeIn(tx[0]))
            self.play(FadeIn(tx[1]))
        with self.say("hist_5"):
            self.play(FadeOut(body), run_time=0.4)
            vals = VGroup(*[Text(v, font=MONO, font_size=28, color=C_ITEM) for v in ("0.12", "−0.58", "0.33", "0.07", "−0.41", "…")]).arrange(RIGHT, buff=0.4).move_to(UP * 0.1)
            bs = VGroup(*[bit(int("−" not in v.text), 0.55, font_size=26).move_to([v.get_center()[0], -1.1, 0]) for v in vals[:-1]])
            self.play(FadeIn(event(5.0, "today", "AI search", C_ITEM)), FadeIn(vals))
            self.play(LaggedStart(*[FadeIn(b, shift=DOWN * 0.3) for b in bs], lag_ratio=0.15))
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "A hash that keeps things close")
        a, b = sentence(TEXT_A, "jumps", C_A, 28), sentence(TEXT_B, "leaps", C_B, 28)
        a.move_to(UP * 3.2)
        b.move_to(UP * 2.55)
        with self.say("id_1"):
            self.play(FadeIn(a, shift=RIGHT * 0.2))
            self.play(FadeIn(b, shift=RIGHT * 0.2))
            self.play(Indicate(a[4], color=C_A), Indicate(b[4], color=C_B))

        def block(name, fa, fb, y, on):
            t = Text(name, font_size=28, weight=BOLD, color=on).move_to([-5.45, y + 0.65, 0], aligned_edge=LEFT)
            rs = VGroup(*[bits(f, 0.29, 0.05, on, None).move_to([0, y + dy, 0]) for f, dy in ((fa, 0.15), (fb, -0.2))])
            for r, c, l in zip(rs, (C_A, C_B), "AB"):
                r.add(Text(l, font_size=22, weight=BOLD, color=c).next_to(r, LEFT, buff=0.2))
            marks = VGroup(*[Line(UP * 0.1, DOWN * 0.1, color=C_MAYBE, stroke_width=6).move_to([rs[0][i].get_center()[0], y - 0.55, 0]) for i in range(32) if fa[i] != fb[i]])
            return t, rs, marks

        t1, r1, m1 = block("Ordinary hash", ORD_A, ORD_B, 0.95, GREY_B)
        t2, r2, m2 = block("SimHash", SIM_A, SIM_B, -1.2, C_SH)
        with self.say("id_2"):
            self.play(FadeIn(t1))
            for r in r1:
                self.play(LaggedStart(*[FadeIn(x) for x in r], lag_ratio=0.03), run_time=1)
        c1 = Text("17 of 32 differ", font_size=28, weight=BOLD, color=C_FP).move_to([5.45, 1.6, 0], aligned_edge=RIGHT)
        c2 = Text("6 of 32 differ", font_size=28, weight=BOLD, color=C_NO).move_to([5.45, -0.55, 0], aligned_edge=RIGHT)
        with self.say("id_3"):
            self.play(LaggedStart(*[FadeIn(m, scale=0.4) for m in m1], lag_ratio=0.08), run_time=1.6)
            self.play(FadeIn(c1))
        with self.say("id_4"):
            self.play(FadeIn(t2), *[LaggedStart(*[FadeIn(x) for x in r], lag_ratio=0.03) for r in r2], run_time=1.4)
            self.play(LaggedStart(*[FadeIn(m, scale=0.4) for m in m2], lag_ratio=0.2), run_time=1.2)
            self.play(FadeIn(c2))
        with self.say("id_5"):
            self.clear_all(0.4)
            self.play(Write(heading("Hamming distance", C_SH)))
            x, y = bits(FP_A, 0.75, 0.15, font_size=34).move_to(UP * 1.6), bits(FP_B, 0.75, 0.15, font_size=34).move_to(UP * 0.55)
            self.play(FadeIn(x), FadeIn(y))
            self.play(*[Create(SurroundingRectangle(VGroup(x[i], y[i]), color=C_MAYBE, buff=0.07, stroke_width=6)) for i in FLIPPED])
            res = Text("2 positions differ: distance 2", font_size=36, weight=BOLD, color=C_MAYBE).move_to(DOWN * 0.7)
            self.play(FadeIn(res))
        with self.say("id_6"):
            chips = VGroup(pill("XOR: mark the differences", C_ITEM, 28), pill("count the ones", C_BOTH, 28)).arrange(RIGHT, buff=0.6).move_to(DOWN * 1.8)
            self.play(FadeIn(chips[0], shift=UP * 0.2))
            self.play(FadeIn(chips[1], shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S04Votes(NarratedScene):
    def construct(self):
        self.section_title(3, "The fingerprint is a vote")
        xs = [-2.0 + 0.85 * i for i in range(8)]
        ys = [2.65 - 0.47 * i for i in range(8)]
        yt, yf = -1.42, -2.1
        with self.say("vo_1"):
            boxes = VGroup(*[Square(0.8, stroke_color=C_SH, stroke_width=4) for _ in range(8)]).arrange(RIGHT, buff=0.2).move_to(UP * 0.5)
            qs = VGroup(*[Text("?", font_size=36, color=C_SH).move_to(b) for b in boxes])
            self.play(LaggedStart(*[FadeIn(VGroup(b, q), scale=0.6) for b, q in zip(boxes, qs)], lag_ratio=0.1))
        s = sentence(TEXT_A, "jumps", C_A, 30).move_to(UP * 3.3)
        cards = [card(x, C_A if "jumps" in x else GREY_B, 2.5, 0.4, 20).move_to([-4.6, y, 0]) for x, y in zip(SA, ys)]
        with self.say("vo_2"):
            self.play(FadeOut(boxes), FadeOut(qs), FadeIn(s))
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.3) for c in cards], lag_ratio=0.2), run_time=2.4)

        def bit_row(x, y):
            return VGroup(*[bit(b, 0.38, C_BOTH, 20).move_to([cx, y, 0]) for b, cx in zip(hash_bits(x), xs)])

        def vote_row(x, y):
            return VGroup(*[Text("+1" if b else "−1", font=MONO, font_size=22, weight=BOLD, color=C_NO if b else C_FP).move_to([cx, y, 0]) for b, cx in zip(hash_bits(x), xs)])

        with self.say("vo_3"):
            rows = [bit_row(x, y) for x, y in zip(SA, ys)]
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in rows], lag_ratio=0.2), run_time=2.4)
        with self.say("vo_4"):
            votes = [vote_row(x, y) for x, y in zip(SA, ys)]
            self.play(LaggedStart(*[ReplacementTransform(r, v) for r, v in zip(rows, votes)], lag_ratio=0.12), run_time=2)

        def total(v, i):
            return Text(f"{'+' if v > 0 else '−'}{abs(v)}", font=MONO, font_size=28, weight=BOLD, color=C_NO if v > 0 else C_FP).move_to([xs[i], yt, 0])

        with self.say("vo_5"):
            line = Line([xs[0] - 0.4, -1.03, 0], [xs[-1] + 0.4, -1.03, 0], color=C_DIM)
            lt = Text("total", font_size=26, color=C_DIM).move_to([-4.6, yt, 0])
            col = SurroundingRectangle(VGroup(*[v[0] for v in votes]), color=C_MAYBE, buff=0.08)
            tots = [total(v, i) for i, v in enumerate(TOT_A)]
            self.play(Create(line), FadeIn(lt), Create(col))
            self.play(TransformFromCopy(VGroup(*[v[0] for v in votes]), tots[0]))
            self.wait(2)
            self.play(FadeOut(col), LaggedStart(*[FadeIn(t, shift=DOWN * 0.3) for t in tots[1:]], lag_ratio=0.15), run_time=1.6)
        with self.say("vo_6"):
            lf = Text("above zero?", font_size=26, color=C_DIM).move_to([-4.6, yf, 0])
            fp = [bit(b, 0.52, font_size=26).move_to([x, yf, 0]) for b, x in zip(FP_A, xs)]
            self.play(FadeIn(lf))
            self.play(LaggedStart(*[TransformFromCopy(t, b) for t, b in zip(tots, fp)], lag_ratio=0.2), run_time=2.4)
        with self.say("vo_7"):
            r = SurroundingRectangle(VGroup(*fp), color=C_SH, buff=0.1)
            self.play(Create(r), FadeOut(lf), FadeIn(ls := Text("SimHash", font_size=30, weight=BOLD, color=C_SH).move_to([-4.6, yf, 0])))
        with self.say("vo_8"):
            sb = sentence(TEXT_B, "leaps", C_B, 30).move_to(s)
            idx = [i for i, x in enumerate(SB) if x in NEW]
            self.play(FadeOut(r), FadeOut(s), FadeIn(sb))
            nc = [card(SB[i], C_B, 2.5, 0.4, 20).move_to([-4.6, ys[i], 0]) for i in idx]
            nv = [vote_row(SB[i], ys[i]) for i in idx]
            self.play(*[FadeOut(cards[i], shift=LEFT * 0.4) for i in idx], *[FadeOut(votes[i]) for i in idx],
                      *[m.animate.set_opacity(0.4) for i in range(8) if i not in idx for m in (cards[i], votes[i])])
            self.play(*[FadeIn(c, shift=RIGHT * 0.4) for c in nc], *[FadeIn(v) for v in nv])
        with self.say("vo_9"):
            nt = [total(v, i) for i, v in enumerate(TOT_B)]
            self.play(*[FadeOut(t, shift=UP * 0.2) for t in tots], *[FadeIn(t, shift=UP * 0.2) for t in nt])
            nf = [bit(FP_B[i], 0.52, font_size=26).move_to(fp[i]) for i in FLIPPED]
            self.play(*[Indicate(nt[i], color=C_MAYBE, scale_factor=1.4) for i in FLIPPED])
            self.play(*[FadeOut(fp[i]) for i in FLIPPED], *[FadeIn(b) for b in nf])
            self.play(*[Create(SurroundingRectangle(VGroup(nt[i], fp[i]), color=C_MAYBE, buff=0.08)) for i in FLIPPED])
        with self.say("vo_10"):
            self.clear_all(0.4)
            # A clear win survives a couple of changed votes; a close one may not.
            for x0, name, before, after, c in ((-3.4, "clear win", 7, 5, C_NO), (3.4, "close vote", 5, 3, C_MAYBE)):
                self.play(FadeIn(Text(name, font_size=32, weight=BOLD, color=c).move_to([x0, 2.6, 0])), run_time=0.4)
                sq = VGroup(*[Square(0.5, stroke_width=0, fill_color=C_NO if i < before else C_FP, fill_opacity=0.85) for i in range(8)]).arrange(RIGHT, buff=0.1).move_to([x0, 1.4, 0])
                res = bit(1, 0.8, font_size=36).move_to([x0, -0.7, 0])
                ar = Arrow([x0, 0.95, 0], [x0, -0.15, 0], buff=0, color=C_DIM)
                self.play(FadeIn(sq), GrowArrow(ar), FadeIn(res), run_time=0.7)
                self.play(*[sq[i].animate.set_fill(C_FP) for i in range(after, before)], run_time=0.8)
                if after <= 4:
                    self.play(FadeOut(res), FadeIn(bit(0, 0.8, font_size=36).move_to(res)), run_time=0.5)
                lab = "still 1" if after > 4 else "flips to 0"
                self.play(FadeIn(Text(lab, font_size=28, color=c).move_to([x0, -1.6, 0])), run_time=0.5)
        self.clear_all()


# ======================================================================
class S05Angle(NarratedScene):
    def construct(self):
        self.section_title(4, "Why it works: angles")
        with self.say("an_1"):
            for y, c, t in ((1.6, C_A, 0.35), (-0.8, C_B, 0.65)):
                f = file_icon(c, None, 1.7).move_to([-3.2, y, 0])
                o = np.array([1.6, y - 0.5, 0])
                self.play(FadeIn(f), GrowArrow(Arrow([-2.2, y, 0], [0.6, y, 0], buff=0, color=C_DIM, stroke_width=4)), run_time=0.7)
                self.play(GrowArrow(ray(t, c, 2.2, o)), run_time=0.7)
        with self.say("an_2"):
            self.clear_all(0.4)
            o = np.array([-2.0, -1.7, 0])
            ax1, ax2 = Arrow(o, o + RIGHT * 5, buff=0, color=C_DIM, stroke_width=4, max_tip_length_to_length_ratio=0.05), Arrow(o, o + UP * 4.4, buff=0, color=C_DIM, stroke_width=4, max_tip_length_to_length_ratio=0.05)
            l1 = Text("“quick brown”", font_size=26, color=C_DIM).next_to(ax1, RIGHT, buff=0.15)
            l2 = Text("“lazy dog”", font_size=26, color=C_DIM).next_to(ax2, LEFT, buff=0.2).shift(UP * 1.4)
            self.play(GrowArrow(ax1), GrowArrow(ax2), FadeIn(l1), FadeIn(l2))
            end = lambda x, y: o + np.array([1.25 * x, 1.25 * y, 0])
            v = Arrow(o, end(1, 1), buff=0, color=C_A, stroke_width=8)
            lab = Text("once each", font_size=26, color=C_A).next_to(end(1, 1), RIGHT, buff=0.2)
            self.play(GrowArrow(v), FadeIn(lab))
            self.wait(1)
            lab2 = Text("“quick brown” three times", font_size=26, color=C_A).next_to(end(3, 1), UP, buff=0.2)
            self.play(Transform(v, Arrow(o, end(3, 1), buff=0, color=C_A, stroke_width=8)), FadeOut(lab), FadeIn(lab2), run_time=1.3)
        # The two sentences, drawn with their true angle.
        O = np.array([-2.6, 0.4, 0])
        ta, tb = 0.15, 0.15 + THETA * DEGREES
        va, vb = ray(ta, C_A, 2.9, O), ray(tb, C_B, 2.9, O)
        la, lb = [Text(n, font_size=34, weight=BOLD, color=c).move_to(O + 3.2 * np.array([np.cos(t), np.sin(t), 0])) for n, c, t in (("A", C_A, ta), ("B", C_B, tb))]
        with self.say("an_3"):
            self.clear_all(0.4)
            self.play(GrowArrow(va), GrowArrow(vb), FadeIn(la), FadeIn(lb))
        arc = Arc(radius=1.0, start_angle=ta, angle=tb - ta, arc_center=O, color=C_MAYBE, stroke_width=6)
        mid = (ta + tb) / 2
        deg = Text("41°", font_size=30, weight=BOLD, color=C_MAYBE).move_to(O + 1.5 * np.array([np.cos(mid), np.sin(mid), 0]))
        with self.say("an_4"):
            self.play(Create(arc), FadeIn(deg))
        rad = 2.75

        def cut(t, color, width=5, r=rad):
            d = np.array([np.cos(t), np.sin(t), 0])
            return Line(O - r * d, O + r * d, color=color, stroke_width=width)

        def side(t, v):  # which side of the line at angle t is the arrow at angle v on?
            return int(np.sin(v - t) > 0)

        def readout(t):
            g = VGroup()
            for n, c, v, y in (("A", C_A, ta, 1.3), ("B", C_B, tb, 0.4)):
                g.add(VGroup(Text(n, font_size=36, weight=BOLD, color=c), bit(side(t, v), 0.7, font_size=32)).arrange(RIGHT, buff=0.4).move_to([3.6, y, 0]))
            return g

        t0, t1 = 2.2, mid + 0.08
        with self.say("an_5"):
            c0 = cut(t0, C_DIM)
            self.play(Create(c0))
            ro = readout(t0)
            self.play(FadeIn(ro))
        with self.say("an_6"):
            s = Text("same bit", font_size=34, weight=BOLD, color=C_NO).move_to([3.6, -0.6, 0])
            self.play(c0.animate.set_color(C_NO), FadeIn(s))
        with self.say("an_7"):
            self.play(*[FadeOut(m) for m in (ro, s)], Transform(c0, cut(t1, C_FP)), FadeOut(deg), run_time=1)
            ro = readout(t1)
            s = Text("different bits", font_size=34, weight=BOLD, color=C_FP).move_to([3.6, -0.6, 0])
            self.play(FadeIn(ro), FadeIn(s))
        with self.say("an_8"):
            self.play(FadeOut(ro), FadeOut(s))
            cols = VGroup(*[VGroup(*[Text("+1" if hash_bits(x)[i] else "−1", font=MONO, font_size=20, color=C_NO if hash_bits(x)[i] else C_FP) for x in SA]).arrange(DOWN, buff=0.14) for i in (0,)])
            col = VGroup(SurroundingRectangle(cols[0], color=C_MAYBE, buff=0.15), cols[0]).move_to([2.4, 0.5, 0])
            ar = Arrow([3.0, 0.5, 0], [4.2, 0.5, 0], buff=0, color=C_DIM)
            mini = DashedLine([4.6, -0.3, 0], [5.8, 1.3, 0], color=C_MAYBE, stroke_width=6)
            self.play(FadeIn(col))
            self.play(GrowArrow(ar), Create(mini))
        with self.say("an_9"):
            self.play(*[FadeOut(m) for m in (col, ar, mini, c0)], run_time=0.4)
            fan = VGroup()
            for k in range(36):
                t = (k + 0.5) * PI / 36
                fan.add(cut(t, C_FP if side(t, ta) != side(t, tb) else GREY_C, 3))
            self.play(LaggedStart(*[Create(f) for f in fan], lag_ratio=0.05), run_time=2.2)
            self.add(va, vb)
            f = VGroup(Text("chance of a different bit", font_size=30), MathTex(r"= \frac{\text{angle}}{180^\circ}", font_size=52)).arrange(DOWN, buff=0.4).move_to([3.9, 0.6, 0])
            self.play(Write(f))
        with self.say("an_10"):
            self.clear_all(0.4)
            x, y = bits(FP_A, 0.62, 0.12, font_size=28).move_to(UP * 2.5), bits(FP_B, 0.62, 0.12, font_size=28).move_to(UP * 1.65)
            self.play(FadeIn(x), FadeIn(y))
            self.play(*[Create(SurroundingRectangle(VGroup(x[i], y[i]), color=C_MAYBE, buff=0.06)) for i in FLIPPED])
            m = MathTex(r"\frac{2}{8} \times 180^\circ = ", r"45^\circ", font_size=52).move_to(UP * 0.1)
            m[1].set_color(C_SH)
            self.play(Write(m))
            self.play(FadeIn(Text("true angle: 41°", font_size=32, color=C_NO).move_to(DOWN * 1.2)))
        with self.say("an_11"):
            self.clear_all(0.4)
            o = np.array([-4.6, -1.2, 0])
            self.play(GrowArrow(ray(0, C_A, 2.9, o)), GrowArrow(ray(PI / 2, GREY_B, 2.9, o)), Create(RightAngle(Line(o, o + RIGHT), Line(o, o + UP), length=0.4, color=C_MAYBE, stroke_width=5)),
                      FadeIn(Text("A", font_size=34, weight=BOLD, color=C_A).move_to(o + RIGHT * 3.2)), FadeIn(Text("C", font_size=34, weight=BOLD, color=GREY_B).move_to(o + UP * 3.2)))
            x, y = bits(FP_A, 0.6, 0.1, font_size=26).move_to([2.7, 1.4, 0]), bits(FP_C, 0.6, 0.1, font_size=26).move_to([2.7, 0.6, 0])
            self.play(FadeIn(x), FadeIn(y))
            self.play(*[Create(SurroundingRectangle(VGroup(x[i], y[i]), color=C_MAYBE, buff=0.045)) for i in range(8) if FP_A[i] != FP_C[i]])
            self.play(FadeIn(Text("4 of 8 differ", font_size=34, weight=BOLD, color=C_MAYBE).move_to([2.7, -0.5, 0])))
        with self.say("an_12"):
            self.clear_all(0.4)
            ttl, rs = bar_chart("Typical error for our two sentences", [(f"{n} bits", typical_error(n), C_SH, f"about {round(typical_error(n) / 5) * 5}°") for n in (8, 64, 256)], scale=0.25, top=1.3, dy=1.15)
            self.play(FadeIn(ttl), grow_bar(rs[0]))
            self.play(grow_bar(rs[1]))
            self.play(grow_bar(rs[2]))
        self.clear_all()


# ======================================================================
def blocks64(values, y, on=C_SH, w=0.155):
    """64 small bits in four blocks of 16."""
    g = VGroup(*[bits(values[16 * k:16 * k + 16], w, 0.03, on, None) for k in range(4)]).arrange(RIGHT, buff=0.3)
    return g.move_to([0, y, 0])


class S06Search(NarratedScene):
    def construct(self):
        self.section_title(5, "Searching billions of pages")
        with self.say("se_1"):
            new = file_icon(C_MAYBE, "new page", 1.8).move_to([-4.8, 0.5, 0])
            pile = VGroup(*[file_icon(BLUE_D, None, 0.6) for _ in range(60)]).arrange_in_grid(6, 10, buff=0.14).move_to([2.6, 0.8, 0])
            self.play(FadeIn(new, shift=RIGHT * 0.4))
            self.play(LaggedStart(*[FadeIn(p) for p in pile], lag_ratio=0.02), FadeIn(Text("8 billion pages", font_size=30, color=C_ITEM).next_to(pile, DOWN, buff=0.3)))
            self.play(GrowArrow(Arrow([-3.7, 0.7, 0], [-0.9, 0.7, 0], buff=0, color=C_DIM)), FadeIn(Text("seen before?", font_size=28, color=C_MAYBE).move_to([-2.35, 1.15, 0])))
        with self.say("se_2"):
            self.clear_all(0.4)
            eq = VGroup(Text("8 billion", font_size=42, color=C_ITEM), Text("×", font_size=42), Text("8 bytes", font_size=42, color=C_SH), Text("=", font_size=42), Text("64 GB", font_size=54, weight=BOLD, color=C_MAYBE)).arrange(RIGHT, buff=0.35).move_to(UP * 0.6)
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.2) for e in eq], lag_ratio=0.3), run_time=2)
        r1, r2 = blocks64(LONG, 2.2), blocks64(LONG2, 1.65)
        flat = lambda r: [b for k in r for b in k]
        marks = VGroup(*[SurroundingRectangle(VGroup(flat(r1)[i], flat(r2)[i]), color=C_MAYBE, buff=0.05, stroke_width=5) for i in EDITS])
        with self.say("se_3"):
            self.clear_all(0.4)
            self.play(FadeIn(r1), FadeIn(r2))
            self.play(LaggedStart(*[Create(m) for m in marks], lag_ratio=0.3))
            rule = Text("at most 3 of 64 differ: near copies", font_size=34, weight=BOLD, color=C_NO).move_to(UP * 0.4)
            self.play(FadeIn(rule))
        with self.say("se_4"):
            slow = Text("check all 8 billion?  Too slow.", font_size=32, color=C_FP).move_to(DOWN * 0.5)
            sort = Text("sort the list?  Only helps if the front matches.", font_size=32, color=C_FP).move_to(DOWN * 1.3)
            self.play(FadeIn(slow))
            self.wait(1.5)
            self.play(FadeIn(sort))
        frames = VGroup(*[SurroundingRectangle(VGroup(r1[k], r2[k]), color=C_LSH, buff=0.11, stroke_width=4) for k in range(4)])
        with self.say("se_5"):
            self.play(*[FadeOut(m) for m in (rule, slow, sort)], run_time=0.4)
            names = VGroup(*[Text(f"block {k + 1}", font_size=26, color=C_LSH).next_to(frames[k], UP, buff=0.15) for k in range(4)])
            self.play(LaggedStart(*[AnimationGroup(Create(f), FadeIn(n)) for f, n in zip(frames, names)], lag_ratio=0.3))
        with self.say("se_6"):
            for k in range(4):
                hit = k in {i // 16 for i in EDITS}
                m = (cross_mark(scale=0.9) if hit else check_mark(scale=0.9)).move_to([frames[k].get_center()[0], 0.75, 0])
                self.play(FadeIn(m, scale=0.5), run_time=0.45)
            self.play(frames[2].animate.set_color(C_NO).set_stroke(width=8))
            self.play(FadeIn(Text("block 3 is identical", font_size=36, weight=BOLD, color=C_NO).move_to(DOWN * 0.4)))
        # Each block of 16 bits is written as four hex digits.
        hexes = lambda v: [f"{int(''.join(map(str, v[16 * k:16 * k + 16])), 2):04x}" for k in range(4)]
        q, stored = hexes(LONG2), hexes(LONG)
        rng = np.random.default_rng(7)
        rnd = lambda: [f"{int(x):04x}" for x in rng.integers(0, 65536, 4)]
        colors = [C_A, C_BOTH, C_LSH, C_MH]
        with self.say("se_7"):
            self.clear_all(0.4)
            for k in range(4):
                x = -5.1 + 3.4 * k
                order = [k] + [j for j in range(4) if j != k]
                pages = sorted([rnd() for _ in range(5)] + [stored], key=lambda p: p[k])
                g = VGroup(*[VGroup(*[Text(p[j], font=MONO, font_size=17, weight=BOLD if j == k else NORMAL, color=colors[j]).set_opacity(1 if j == k else 0.5) for j in order]).arrange(RIGHT, buff=0.12) for p in pages]).arrange(DOWN, buff=0.25)
                box = SurroundingRectangle(g, color=GREY_C, buff=0.18, corner_radius=0.1)
                t = Text(f"sorted by block {k + 1}", font_size=22, color=colors[k])
                VGroup(box, g).move_to([x, 0.3, 0])
                t.next_to(box, UP, buff=0.2)
                self.play(FadeIn(VGroup(box, g, t), shift=UP * 0.2), run_time=0.8)
        with self.say("se_8"):
            self.clear_all(0.4)

            def entry(p, y, fs=30):
                return VGroup(*[Text(p[j], font=MONO, font_size=fs, weight=BOLD if j == 2 else NORMAL, color=colors[j]).move_to([-2.4 + 1.6 * i, y, 0]) for i, j in enumerate((2, 0, 1, 3))])

            qr = entry(q, 2.9)
            ql = Text("new page", font_size=26, color=C_MAYBE).move_to([-4.9, 2.9, 0])
            other = rnd()
            other[2] = stored[2]
            pages = sorted([rnd() for _ in range(5)] + [other, stored], key=lambda p: (p[2], p is stored))
            rows = [entry(p, 1.8 - 0.55 * i) for i, p in enumerate(pages)]
            self.play(FadeIn(ql), FadeIn(qr))
            self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.08))
            hit = [i for i, p in enumerate(pages) if p[2] == q[2]]
            sel = SurroundingRectangle(VGroup(*[rows[i] for i in hit]), color=C_MAYBE, buff=0.12)
            self.play(Create(sel), *[rows[i].animate.set_opacity(0.25) for i in range(len(pages)) if i not in hit])
            for i in hit:
                ok = pages[i] is stored
                m = (check_mark(scale=0.7) if ok else cross_mark(scale=0.6)).move_to([3.4, rows[i].get_center()[1], 0])
                self.play(FadeIn(m, scale=0.5), run_time=0.6)
                if ok:
                    self.play(FadeIn(Text("near copy", font_size=28, weight=BOLD, color=C_NO).next_to(m, RIGHT, buff=0.25)))
        with self.say("se_9"):
            self.clear_all(0.4)
            ttl = Text("Entries to check in each copy", font_size=36, weight=BOLD).move_to(UP * 2.7)

            def result(y, name, sub, n, c):
                return VGroup(VGroup(Text(name, font_size=34, weight=BOLD), Text(sub, font_size=24, color=C_DIM)).arrange(DOWN, buff=0.15).move_to([-3.2, y, 0]),
                              Arrow([-0.9, y, 0], [0.7, y, 0], buff=0, color=C_DIM), Text(n, font_size=46, weight=BOLD, color=c).move_to([3.3, y, 0]))

            self.play(FadeIn(ttl), FadeIn(result(1.2, "4 copies", "16 bits must match", "≈ 260,000", C_FP)))
        with self.say("se_10"):
            self.play(FadeIn(result(-0.7, "20 copies", "about 32 bits must match", "≈ 8", C_NO), shift=UP * 0.2))
        self.clear_all()


# ======================================================================
class S07Variants(NarratedScene):
    def construct(self):
        self.section_title(6, "Improvements and relatives")
        words = [("the", 0.15), ("over", 0.4), ("dog", 1.1), ("jumps", 1.6), ("fox", 2.0)]

        def bars(ws, c):
            g = VGroup()
            for i, (w, v) in enumerate(ws):
                x = -4.0 + 2.0 * i
                b = Rectangle(width=1.1, height=v * 1.4, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([x, -1.2, 0], aligned_edge=DOWN)
                g.add(b)
            return g

        with self.say("v_1"):
            self.play(FadeIn(heading("Weights", C_SH)))
            labs = VGroup(*[Text(w, font_size=30).move_to([-4.0 + 2.0 * i, -1.6, 0]) for i, (w, _) in enumerate(words)])
            b1 = bars([(w, 1) for w, _ in words], GREY_B)
            vt = Text("size of the vote", font_size=26, color=C_DIM).move_to(UP * 2.4)
            self.play(FadeIn(labs), FadeIn(vt), *[GrowFromEdge(b, DOWN) for b in b1])
        with self.say("v_2"):
            self.play(Transform(b1, bars(words, C_SH)), run_time=1.6)
        with self.say("v_3"):
            self.play(*[FadeOut(m) for m in (labs, b1, vt)], run_time=0.4)
            # The same five votes, first counted equally, then weighted: the result changes.
            for y, name, vals, c in ((1.3, "basic", ["+1", "−1", "+1", "−1", "+1"], GREY_B), (-0.4, "weighted", ["+0.1", "−0.3", "+0.8", "−1.4", "+0.2"], C_SH)):
                tot = round(sum(float(v.replace("−", "-")) for v in vals), 1)
                col = lambda v: C_NO if v > 0 else C_FP
                row = VGroup(*[Text(v, font=MONO, font_size=30, weight=BOLD, color=C_FP if "−" in v else C_NO).move_to([-3.0 + 1.25 * i, y, 0]) for i, v in enumerate(vals)])
                res = Text(f"= {'+' if tot > 0 else '−'}{abs(tot):g}", font=MONO, font_size=30, weight=BOLD, color=col(tot)).move_to([3.0, y, 0], aligned_edge=LEFT)
                self.play(FadeIn(Text(name, font_size=30, color=c).move_to([-5.2, y, 0])), FadeIn(row), run_time=0.7)
                self.play(FadeIn(res), FadeIn(bit(int(tot > 0), 0.6, font_size=28).move_to([5.5, y, 0])), run_time=0.7)
        with self.say("v_4"):
            self.clear_all(0.4)
            self.play(FadeIn(heading("Cross-polytope hashing", C_LSH)))
            o = np.array([-2.6, 0.2, 0])
            axes = VGroup(*[Arrow(o, o + 2.1 * d, buff=0, color=C_DIM, stroke_width=5) for d in (RIGHT, UP, LEFT, DOWN)])
            nms = VGroup(*[Text(n, font_size=26, color=C_DIM).move_to(o + 2.4 * d) for n, d in (("1", RIGHT), ("2", UP), ("3", LEFT), ("4", DOWN))])
            v = ray(0.45, C_A, 1.8, o)
            self.play(FadeIn(axes), FadeIn(nms), GrowArrow(v))
            self.play(Rotate(v, 1.4, about_point=o), run_time=1.4)
            self.play(axes[1].animate.set_color(C_LSH), nms[1].animate.set_color(C_LSH).scale(1.4), FadeIn(Text("closest axis: 2", font_size=36, weight=BOLD, color=C_LSH).move_to([3.3, 1.2, 0])))
        with self.say("v_5"):
            self.play(FadeIn(Text("up to 10× faster", font_size=40, weight=BOLD, color=C_NO).move_to([3.3, 0.0, 0])))
            self.play(FadeIn(Text("on large collections", font_size=28, color=C_DIM).move_to([3.3, -0.7, 0])))
        vals = [0.12, -0.58, 0.33, 0.07, -0.41, 0.90, -0.05, 0.26]
        with self.say("v_6"):
            self.clear_all(0.4)
            self.play(FadeIn(heading("Embeddings", C_ITEM)))
            f = file_icon(C_A, None, 1.3).move_to([-4.6, 1.5, 0])
            box = labeled_box("language model", None, C_ITEM, 3.8, 1.0, 28).move_to([0, 1.5, 0])
            self.play(FadeIn(f), GrowArrow(Arrow([-3.8, 1.5, 0], [-2.1, 1.5, 0], buff=0, color=C_DIM)), FadeIn(box))
            ns = VGroup(*[Text(f"{v:.2f}".replace("-", "−"), font=MONO, font_size=26, color=C_ITEM).move_to([-4.9 + 1.4 * i, -0.2, 0]) for i, v in enumerate(vals)])
            self.play(GrowArrow(Arrow([0, 0.95, 0], [0, 0.15, 0], buff=0, color=C_DIM)), LaggedStart(*[FadeIn(n, shift=DOWN * 0.3) for n in ns], lag_ratio=0.1))
        with self.say("v_7"):
            bs = [bit(int(v > 0), 0.55, font_size=26).move_to([-4.9 + 1.4 * i, -1.05, 0]) for i, v in enumerate(vals)]
            self.play(LaggedStart(*[TransformFromCopy(n, b) for n, b in zip(ns, bs)], lag_ratio=0.12), run_time=1.6)
            self.play(FadeIn(VGroup(Text("32× smaller", font_size=34, weight=BOLD, color=C_SH), Text("≈ 92% of the quality", font_size=34, weight=BOLD, color=C_NO)).arrange(RIGHT, buff=1.0).move_to(DOWN * 2.05)))
        self.clear_all()


# ======================================================================
class S08Versus(NarratedScene):
    def construct(self):
        self.section_title(7, "SimHash or MinHash?")
        hs = Text("SimHash", font_size=44, weight=BOLD, color=C_SH).move_to([-3.4, 2.9, 0])
        hm = Text("MinHash", font_size=44, weight=BOLD, color=C_MH).move_to([3.4, 2.9, 0])
        div = Line([0, 3.2, 0], [0, -2.3, 0], color=C_DIM, stroke_width=2)
        with self.say("ve_1"):
            self.play(FadeIn(hs, shift=RIGHT * 0.3), FadeIn(hm, shift=LEFT * 0.3), Create(div))
        with self.say("ve_2"):
            sets = VGroup(Circle(0.75, color=C_A, fill_opacity=0.3).move_to([2.95, 1.35, 0]), Circle(0.75, color=C_B, fill_opacity=0.3).move_to([3.85, 1.35, 0]))
            self.play(FadeIn(sets), FadeIn(Text("shared pieces", font_size=28).move_to([3.4, 0.2, 0])))
            self.wait(1.5)
            o = np.array([-4.4, 0.75, 0])
            self.play(GrowArrow(ray(0.1, C_A, 2, o)), GrowArrow(ray(0.7, C_B, 2, o)), FadeIn(Text("same direction", font_size=28).move_to([-3.4, 0.2, 0])))
        with self.say("ve_3"):
            self.play(FadeIn(Text("8 bytes", font_size=36, weight=BOLD, color=C_SH).move_to([-3.4, -0.65, 0])))
            self.play(FadeIn(Text("800 bytes", font_size=36, weight=BOLD, color=C_MH).move_to([3.4, -0.65, 0])))
        with self.say("ve_4"):
            self.play(FadeIn(pill("best for close copies", C_SH, 28).move_to([-3.4, -1.7, 0])))
            self.play(FadeIn(pill("also for partly alike", C_MH, 28).move_to([3.4, -1.7, 0])))
        with self.say("ve_5"):
            self.clear_all(0.4)
            g = VGroup(Text("Monika Henzinger, 2006", font_size=36), Text("1.6 billion web pages", font_size=46, weight=BOLD, color=C_ITEM)).arrange(DOWN, buff=0.5).move_to(UP * 0.6)
            self.play(FadeIn(g[0]))
            self.play(FadeIn(g[1], shift=UP * 0.2))
        with self.say("ve_6"):
            self.clear_all(0.4)
            ttl, rs = bar_chart("Reported pairs that were truly near copies", [("SimHash", 50, C_SH, "50%"), ("MinHash approach", 38, C_MH, "38%"), ("both together", 79, C_NO, "79%")], scale=0.085, x0=-2.4, top=1.3, dy=1.2)
            self.play(FadeIn(ttl), grow_bar(rs[0]))
            self.play(grow_bar(rs[1]))
        with self.say("ve_7"):
            self.play(grow_bar(rs[2]))
        self.clear_all()


# ======================================================================
class S09ProsCons(NarratedScene):
    def construct(self):
        self.section_title(8, "Pros and cons")
        pros = ["Tiny: 8 bytes per page", "Fast to build and compare", "Supports weights"]
        cons = ["Only a rough estimate", "Searching far matches is hard", "Weak on short texts"]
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
            g = VGroup(*[file_icon(GREY_C, None, 1.0) for _ in range(24)]).arrange_in_grid(3, 8, buff=0.45).move_to(UP * 0.5)
            self.play(LaggedStart(*[FadeIn(f) for f in g], lag_ratio=0.03))
            self.play(LaggedStart(*[Transform(f, bits(np.random.default_rng(i).integers(0, 2, 8), 0.1, 0.02, font_size=None).move_to(f)) for i, f in enumerate(g)], lag_ratio=0.03), run_time=2)
        with self.say("u_2"):
            self.clear_all(0.4)
            for k, (x, ad, date) in enumerate(((-3.2, C_LSH, "Monday"), (3.2, C_BOTH, "Tuesday"))):
                page = RoundedRectangle(corner_radius=0.12, width=4.6, height=4.0, stroke_color=C_DIM).move_to([x, 0.8, 0])
                lines = VGroup(*[Line(LEFT * 1.3, RIGHT * 1.3, color=GREY_B, stroke_width=5) for _ in range(6)]).arrange(DOWN, buff=0.3).move_to([x - 0.7, 0.4, 0])
                adb = VGroup(Rectangle(width=1.1, height=1.9, stroke_width=0, fill_color=ad, fill_opacity=0.8), Text("ad", font_size=24))
                adb.move_to([x + 1.55, 0.4, 0])
                d = Text(date, font_size=24, color=C_MAYBE).move_to([x, 2.4, 0])
                self.play(FadeIn(VGroup(page, lines, adb, d)), run_time=0.8)
            self.play(FadeIn(Text("near copy: skip it", font_size=34, weight=BOLD, color=C_SH).move_to(DOWN * 1.9)))
        with self.say("u_3"):
            self.clear_all(0.4)
            self.play(FadeIn(Text("Saved versions of one page", font_size=36, weight=BOLD).move_to(UP * 2.9)))
            base = LONG[:16]
            flips = [(), (3,), (3, 11), (0, 3, 4, 6, 9, 12, 14)]
            vs = [[b ^ (i in f) for i, b in enumerate(base)] for f in flips]
            prev = None
            for k, v in enumerate(vs):
                x = -4.8 + 3.2 * k
                f = file_icon(BLUE_D, None, 1.5).move_to([x, 1.4, 0])
                b = VGroup(*[bit(q, 0.3, font_size=None) for q in v]).arrange_in_grid(4, 4, buff=0.05).move_to([x, -0.4, 0])
                self.play(FadeIn(f), FadeIn(b), run_time=0.6)
                if prev is not None:
                    n = distance(prev, v)
                    big = n > 3
                    self.play(FadeIn(Text("big change" if big else "small change", font_size=24, weight=BOLD, color=C_FP if big else C_NO).move_to([x - 1.6, -1.7, 0])), run_time=0.5)
                prev = v
        with self.say("u_4"):
            self.clear_all(0.4)
            cols = [C_A, C_B, C_BOTH, C_MH, C_LSH]
            pat = [0, 1, 0, 2, 3, 1, 4, 0, 2, 3, 3, 4]
            g = VGroup(*[file_icon(cols[i], None, 1.2) for i in pat]).arrange_in_grid(2, 6, buff=0.55).move_to(UP * 0.7)
            self.play(LaggedStart(*[FadeIn(f) for f in g], lag_ratio=0.05))
            first = [pat.index(c) for c in range(5)]
            self.play(LaggedStart(*[FadeOut(g[i], scale=0.4) for i in range(12) if i not in first], lag_ratio=0.1))
            self.play(*[g[i].animate.move_to([-4 + 2 * k, 0.7, 0]) for k, i in enumerate(first)])
        with self.say("u_5"):
            self.clear_all(0.4)
            pic = VGroup(Rectangle(width=1.6, height=1.2, color=C_ITEM), Polygon([-0.7, -0.5, 0], [-0.1, 0.25, 0], [0.45, -0.5, 0], color=C_BOTH, fill_opacity=0.6), Circle(0.15, color=C_MAYBE, fill_opacity=1).move_to([0.45, 0.3, 0]))
            wave = VGroup(*[Line(DOWN * h, UP * h, color=C_MH, stroke_width=8) for h in (0.2, 0.5, 0.35, 0.65, 0.3, 0.55, 0.2)]).arrange(RIGHT, buff=0.14)
            for k, (m, n) in enumerate(((pic, "images"), (wave, "songs"), (person_icon(C_LSH, 2.0), "shoppers"))):
                x = -4.2 + 4.2 * k
                m.move_to([x, 1.7, 0])
                self.play(FadeIn(m), FadeIn(Text(n, font_size=28).move_to([x, 0.55, 0])), run_time=0.6)
                self.play(GrowArrow(Arrow([x, 0.2, 0], [x, -0.6, 0], buff=0, color=C_DIM)), FadeIn(bits([(FP_A, FP_B, FP_C)[k][i] for i in range(8)], 0.36, 0.05, font_size=18).move_to([x, -1.1, 0])), run_time=0.6)
        self.clear_all()


# ======================================================================
class S11NotUse(NarratedScene):
    def construct(self):
        self.section_title(10, "When not to use it")
        items = [("Only exact copies", "an ordinary hash"), ("Short texts", "compare the words"),
                 ("Only loosely alike", "MinHash with LSH"), ("Same meaning, other words", "embeddings"),
                 ("Exact angle, few items", "just calculate it")]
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
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_SH)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))
        xs = [-1.4 + 0.8 * i for i in range(8)]
        with self.say("s_2"):
            g = VGroup()
            for k, x in enumerate(SA[:4]):
                y = 2.1 - 0.6 * k
                g.add(VGroup(card(x, C_A).move_to([-4.0, y, 0]), *[Text("+1" if b else "−1", font=MONO, font_size=24, weight=BOLD, color=C_NO if b else C_FP).move_to([cx, y, 0]) for b, cx in zip(hash_bits(x), xs)]))
            g.add(Text("⋮", font_size=36, color=C_DIM).move_to([-4.0, -0.25, 0]))
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in g], lag_ratio=0.25), run_time=2)
        with self.say("s_3"):
            t = VGroup(*[Text(f"{'+' if v > 0 else '−'}{abs(v)}", font=MONO, font_size=28, weight=BOLD, color=C_NO if v > 0 else C_FP).move_to([x, -0.9, 0]) for v, x in zip(TOT_A, xs)])
            b = VGroup(*[bit(v, 0.55, font_size=26).move_to([x, -1.7, 0]) for v, x in zip(FP_A, xs)])
            l = VGroup(Text("total", font_size=28, color=C_DIM).move_to([-4.0, -0.9, 0]), Text("SimHash", font_size=30, weight=BOLD, color=C_SH).move_to([-4.0, -1.7, 0]))
            self.play(FadeIn(l[0]), FadeIn(t, shift=DOWN * 0.2))
            self.play(FadeIn(l[1]), *[TransformFromCopy(p, q) for p, q in zip(t, b)])
        with self.say("s_4"):
            self.play(*[FadeOut(m) for m in (g, t, b, l)], run_time=0.4)
            o = np.array([-5.4, -0.9, 0])
            arr = VGroup(ray(0.1, C_A, 3, o), ray(0.1 + THETA * DEGREES, C_B, 3, o), Arc(radius=1.1, start_angle=0.1, angle=THETA * DEGREES, arc_center=o, color=C_MAYBE, stroke_width=6))
            rs = VGroup(bits(FP_A, 0.55, 0.08), bits(FP_B, 0.55, 0.08)).arrange(DOWN, buff=0.2).move_to([2.7, 0.9, 0])
            mk = VGroup(*[SurroundingRectangle(VGroup(rs[0][i], rs[1][i]), color=C_MAYBE, buff=0.05) for i in FLIPPED])
            t = Text("2 of 8 differ: about 45°", font_size=32, weight=BOLD, color=C_MAYBE).move_to([2.7, -0.6, 0])
            self.play(FadeIn(rs), Create(mk))
            self.play(FadeIn(arr), FadeIn(t))
        with self.say("s_5"):
            self.play(*[FadeOut(m) for m in (arr, rs, mk, t)], run_time=0.4)
            r1, r2 = blocks64(LONG, 1.2), blocks64(LONG2, 0.65)
            fr = VGroup(*[SurroundingRectangle(VGroup(r1[k], r2[k]), color=C_NO if k == 2 else GREY_C, buff=0.11, stroke_width=8 if k == 2 else 3) for k in range(4)])
            self.play(FadeIn(r1), FadeIn(r2))
            self.play(Create(fr))
            self.play(FadeIn(Text("one block always matches", font_size=34, weight=BOLD, color=C_NO).move_to(DOWN * 0.7)))
        with self.say("s_6"):
            self.clear_all(0.4)
            for k, (a, b, c) in enumerate([("exact copies", "an ordinary hash", GREY_B), ("partly alike", "MinHash", C_MH), ("close copies, tiny space", "SimHash", C_SH)]):
                y = 1.7 - 1.2 * k
                p = pill(a, c, font_size=30)
                p.move_to([-0.6 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=34, weight=BOLD, color=c).move_to([0.0, y, 0], aligned_edge=LEFT)))
        with self.say("s_7"):
            self.clear_all(0.4)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)), FadeIn(bits(FP_A, 0.6, 0.12, font_size=28).move_to(DOWN * 0.9)))
        self.wait(1)
        self.clear_all()
