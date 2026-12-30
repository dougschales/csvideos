"""Xor filters: history, how they work, their variants, and when to use them.

Render one scene:   uv run manim -ql scenes.py S01Intro
Render everything:  uv run python build.py
"""

import random

from manim import *

from common import *

# ---------------------------------------------------------------- example data
# The worked example: 9 slots in three parts of 3, with 4-bit fingerprints.
N_SLOTS, BITS = 9, 4
MEMBERS = ["cat", "dog", "owl", "fox", "bat", "hen"]
SLOTS = {"cat": (0, 3, 6), "dog": (1, 4, 7), "owl": (1, 4, 8), "fox": (2, 5, 7), "bat": (2, 3, 7), "hen": (1, 5, 8),
         "rat": (1, 5, 7), "gnu": (0, 5, 7)}  # rat and gnu are never inserted
FP = {"cat": 0b0110, "dog": 0b1010, "owl": 0b0011, "fox": 0b1101, "bat": 0b0101, "hen": 0b1100,
      "rat": 0b1110, "gnu": 0b0111}
# An unlucky choice of hash functions for the same animals: peeling gets stuck.
BAD_SLOTS = {"cat": (0, 3, 7), "dog": (0, 4, 6), "owl": (1, 4, 7), "fox": (1, 5, 8), "bat": (2, 4, 8), "hen": (2, 5, 7)}
COLOR = {"cat": BLUE_C, "dog": GREEN_C, "owl": GOLD_C, "fox": ORANGE, "bat": PURPLE_B, "hen": TEAL_C,
         "rat": BLUE_C, "gnu": BLUE_C}


def bits(x, n=BITS):
    return format(x, f"0{n}b")


def tt(x, n=BITS):
    """A bit string as LaTeX."""
    return rf"\mathtt{{{bits(x, n)}}}"


def peel(slots, members):
    """Repeatedly remove an item that has a slot to itself. Returns (order of (item, slot), items left)."""
    left, order = list(members), []
    while True:
        for s in range(N_SLOTS):
            users = [i for i in left if s in slots[i]]
            if len(users) == 1:
                order.append((users[0], s))
                left.remove(users[0])
                break
        else:
            return order, left


def fill(order):
    """Assign the slots in reverse peeling order."""
    table = [0] * N_SLOTS
    for item, s in reversed(order):
        assert table[s] == 0
        table[s] = FP[item] ^ lookup(table, item)
    return table


def lookup(table, item):
    a, b, c = SLOTS[item]
    return table[a] ^ table[b] ^ table[c]


ORDER, _left = peel(SLOTS, MEMBERS)
TABLE = fill(ORDER)
FILL_ORDER = ORDER[::-1]

# Sanity checks for the numbers spoken in the narration.
assert not _left and ORDER == [("cat", 0), ("bat", 3), ("fox", 2), ("hen", 5), ("dog", 7), ("owl", 1)]
assert TABLE[1] == 0b0011 and TABLE[7] == 0b1001 and [s for s in range(N_SLOTS) if TABLE[s] == 0] == [4, 6, 8]
assert all(lookup(TABLE, i) == FP[i] for i in MEMBERS)
assert lookup(TABLE, "rat") == 0b0101 != FP["rat"] and lookup(TABLE, "gnu") == FP["gnu"]
BAD_ORDER, BAD_LEFT = peel(BAD_SLOTS, MEMBERS)
assert BAD_LEFT == ["owl", "fox", "bat", "hen"]
# "each animal writes to a slot that nobody before it has used"
assert all(s not in SLOTS[j] for k, (_, s) in enumerate(FILL_ORDER) for j, _ in FILL_ORDER[:k])

# A real (small) 3-wise binary fuse peeling, for the "burning fuse" animation.
SEGS, SEG_SIZE, FUSE_ITEMS = 32, 128, 3200


def fuse_rounds(seed=288):
    """Peel all available items round by round. Returns (first segment, round) for every item."""
    rnd = random.Random(seed)
    items = []
    for _ in range(FUSE_ITEMS):
        s = rnd.randrange(SEGS - 2)
        items.append((s, [(s + d) * SEG_SIZE + rnd.randrange(SEG_SIZE) for d in range(3)]))
    users = [set() for _ in range(SEGS * SEG_SIZE)]
    for k, (_, ss) in enumerate(items):
        for s in ss:
            users[s].add(k)
    done, r = {}, 0
    while len(done) < len(items):
        now = {next(iter(u)) for u in users if len(u) == 1}
        assert now, "fuse example got stuck: pick another seed"
        for k in now:
            done[k] = r
            for s in items[k][1]:
                users[s].discard(k)
        r += 1
    return [(items[k][0], done[k]) for k in range(len(items))]


# ======================================================================
class S01Intro(NarratedScene):
    def construct(self):
        title = Text("Xor Filters", font_size=80, weight=BOLD)
        sub = Text("One fingerprint, spread across three slots", font_size=32, color=C_DIM).next_to(title, DOWN, buff=0.4)
        signs = VGroup(*[xor_sign(0.4) for _ in range(3)]).arrange(RIGHT, buff=0.9).next_to(sub, DOWN, buff=0.8)
        self.play(Write(title), FadeIn(sub, shift=UP * 0.2), run_time=1.5)
        self.play(LaggedStart(*[Create(m) for m in signs], lag_ratio=0.3), run_time=1.5)
        self.wait(1)
        self.play(FadeOut(VGroup(title, sub, signs)))

        with self.say("intro_1"):
            items = VGroup(*[pill(s, C_ITEM) for s in ("cat", "dog", "owl")]).arrange(DOWN, buff=0.45)
            fps = VGroup(*[fp_label(s, C_CUCKOO) for s in ("A7", "3C", "88")]).arrange(DOWN, buff=0.57)
            VGroup(items, fps).arrange(RIGHT, buff=2.6).move_to(UP * 0.3)
            for f, p in zip(fps, items):
                f.set_y(p.get_y())
            arr = VGroup(*[Arrow(p.get_right(), f.get_left(), color=C_DIM, buff=0.2) for p, f in zip(items, fps)])
            hd = Text("cuckoo filter: one fingerprint each", font_size=30, color=C_CUCKOO).move_to(UP * 2.5)
            self.play(FadeIn(hd), LaggedStartMap(FadeIn, items, shift=RIGHT * 0.2, lag_ratio=0.2))
            self.play(LaggedStart(*[GrowArrow(m) for m in arr], lag_ratio=0.2), LaggedStartMap(FadeIn, fps, lag_ratio=0.2))

        with self.say("intro_2"):
            self.clear_all(0.4)
            fp = fp_label(bits(FP["cat"]), C_MAYBE, 34, 1.6, 0.66).move_to(UP * 2.0)
            fl = Text("cat's fingerprint", font_size=26, color=C_MAYBE).next_to(fp, RIGHT, buff=0.4)
            a, b, c = SLOTS["cat"]
            shares = VGroup(*[fp_label(bits(TABLE[s]), C_XOR, 34, 1.6, 0.66) for s in (a, b, c)]).arrange(RIGHT, buff=1.4)
            shares.move_to(DOWN * 0.6)
            pls = VGroup(*[xor_sign(0.22, C_DIM, 4).move_to((shares[k].get_center() + shares[k + 1].get_center()) / 2)
                           for k in range(2)])
            sl = Text("three slots", font_size=26, color=C_XOR).next_to(shares, DOWN, buff=0.45)
            self.play(FadeIn(fp), FadeIn(fl))
            self.play(*[TransformFromCopy(fp, s) for s in shares], run_time=1.5)
            self.play(FadeIn(pls), FadeIn(sl))

        with self.say("intro_3"):
            self.clear_all(0.4)
            nm = Text("The xor filter", font_size=60, weight=BOLD, color=C_XOR).move_to(UP * 1.6)
            tr = VGroup(bullet_row("smaller than a Bloom filter", True, 32), bullet_row("very fast", True, 32),
                        bullet_row("the set can't change", False, 32))
            tr.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(DOWN * 0.7)
            self.play(Write(nm))
            for t in tr:
                self.play(FadeIn(t, shift=RIGHT * 0.3), run_time=0.8)

        with self.say("intro_4"):
            self.clear_all(0.4)
            topics = ["A little history", "How it works", "How accurate, how small, how fast", "Variants",
                      "Pros and cons", "Where to use it, and where not to"]
            rows = VGroup(*[
                VGroup(Text(f"{i + 1}", font_size=28, color=C_XOR, weight=BOLD),
                       Text(s, font_size=30)).arrange(RIGHT, buff=0.3)
                for i, s in enumerate(topics)]).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(UP * 0.2)
            self.play(LaggedStartMap(FadeIn, rows, shift=RIGHT * 0.3, lag_ratio=0.35, run_time=2.5))
        self.clear_all()


# ======================================================================
class S02History(NarratedScene):
    def construct(self):
        self.section_title(1, "A little history")
        line = Line(LEFT * 6.4, RIGHT * 6.4, color=C_DIM, stroke_width=3).move_to(UP * 2.0)
        years = [("1996", "peeling"), ("2004", "Bloomier"), ("2008", "theory"),
                 ("2020", "xor filter"), ("2022", "binary fuse")]
        marks = VGroup()
        for k, (y, n) in enumerate(years):
            col = {"xor filter": C_XOR, "binary fuse": C_FUSE}.get(n, C_DIM)
            d = Dot(line.point_from_proportion((k + 0.5) / 5), color=col, radius=0.09)
            marks.add(VGroup(d, Text(y, font_size=24, color=col, weight=BOLD).next_to(d, UP, buff=0.18),
                             Text(n, font_size=20, color=col).next_to(d, DOWN, buff=0.18)))
        stage = DOWN * 0.7

        with self.say("hist_1"):
            self.play(Create(line), run_time=0.8)
            keys = VGroup(*[Dot(radius=0.13, color=C_ITEM) for _ in range(6)]).arrange(DOWN, buff=0.22)
            slots = VGroup(*[Square(0.42, stroke_color=C_FILTER, fill_color=C_FILTER, fill_opacity=0.12)
                             for _ in range(6)]).arrange(DOWN, buff=0.06)
            VGroup(keys, slots).arrange(RIGHT, buff=3.0).move_to(stage + LEFT * 1.2)
            perm = [3, 0, 5, 1, 4, 2]
            ln = VGroup(*[Line(keys[i].get_right(), slots[p].get_left(), stroke_color=C_DIM, stroke_width=3)
                          for i, p in enumerate(perm)])
            tx = Text("perfect hashing:\none key, one slot,\nno collisions", font_size=28, line_spacing=1.1)
            tx.next_to(slots, RIGHT, buff=0.8)
            body = VGroup(keys, slots, ln, tx)
            self.play(FadeIn(keys), FadeIn(slots))
            self.play(LaggedStartMap(Create, ln, lag_ratio=0.15), FadeIn(tx))

        with self.say("hist_2"):
            self.play(FadeOut(body), FadeIn(marks[0], shift=UP * 0.2), run_time=0.6)
            body = VGroup(Text("Majewski, Wormald, Havas & Czech", font_size=32),
                          pill("“A Family of Perfect Hashing Methods”", C_DIM, font_size=28),
                          Text("the trick: peeling", font_size=32, color=C_XOR)).arrange(DOWN, buff=0.45).move_to(stage)
            self.play(FadeIn(body[:2], shift=UP * 0.2))
            self.play(FadeIn(body[2], scale=1.2))

        with self.say("hist_3"):
            self.play(FadeOut(body), FadeIn(marks[1], shift=UP * 0.2), run_time=0.6)
            body = VGroup(Text("The Bloomier Filter", font_size=36, weight=BOLD),
                          Text("Chazelle, Kilian, Rubinfeld, Tal", font_size=24, color=C_DIM),
                          VGroup(pill("key", C_ITEM), Arrow(LEFT * 0.5, RIGHT * 0.5, color=C_DIM),
                                 pill("value", C_FILTER)).arrange(RIGHT, buff=0.2)).arrange(DOWN, buff=0.35).move_to(stage)
            self.play(FadeIn(body, shift=UP * 0.2))

        with self.say("hist_4"):
            self.play(FadeOut(body), FadeIn(marks[2], shift=UP * 0.2), run_time=0.6)
            body = VGroup(Text("Martin Dietzfelbinger  &  Rasmus Pagh", font_size=32),
                          pill("“Succinct Data Structures for Retrieval\nand Approximate Membership”", C_DIM, font_size=26),
                          Text("on paper only", font_size=28, color=C_MAYBE)).arrange(DOWN, buff=0.45).move_to(stage)
            self.play(FadeIn(body[:2], shift=UP * 0.2))
            self.play(FadeIn(body[2]))

        with self.say("hist_5"):
            self.play(FadeOut(body), FadeIn(marks[3], shift=UP * 0.2), run_time=0.6)
            ppl = VGroup(*[VGroup(person_icon(C_XOR), Text(n, font_size=26)).arrange(DOWN, buff=0.14)
                           for n in ("Thomas Mueller Graf", "Daniel Lemire")]).arrange(RIGHT, buff=1.8)
            body = VGroup(ppl, pill("“Xor Filters: Faster and Smaller\nThan Bloom and Cuckoo Filters”", C_XOR, font_size=28))
            body.arrange(DOWN, buff=0.45).move_to(stage)
            self.play(LaggedStartMap(FadeIn, ppl, shift=UP * 0.2, lag_ratio=0.3))
            self.play(FadeIn(body[1], shift=UP * 0.2))

        with self.say("hist_6"):
            new = pill("“Binary Fuse Filters:\nFast and Smaller Than Xor Filters”", C_FUSE, font_size=28).move_to(body[1])
            self.play(FadeIn(marks[4], shift=UP * 0.2))
            self.play(FadeOut(body[1], shift=UP * 0.3), FadeIn(new, shift=UP * 0.3))
        self.clear_all()


# ======================================================================
class S03Idea(NarratedScene):
    def construct(self):
        self.section_title(2, "The big idea")

        with self.say("id_1"):
            tab = VGroup(*[MathTex(s, font_size=54) for s in
                           (r"0 \oplus 0 = 0", r"1 \oplus 1 = 0", r"0 \oplus 1 = 1", r"1 \oplus 0 = 1")])
            tab.arrange_in_grid(2, 2, buff=(2.2, 0.7), flow_order="dr").move_to(UP * 0.3)
            for k in (0, 1):
                tab[k][0][-1].set_color(C_DIM)
            for k in (2, 3):
                tab[k][0][-1].set_color(C_MAYBE)
            h1 = Text("equal → 0", font_size=28, color=C_DIM).next_to(tab[:2], UP, buff=0.5)
            h2 = Text("different → 1", font_size=28, color=C_MAYBE).next_to(tab[2:], UP, buff=0.5)
            self.play(FadeIn(h1), LaggedStartMap(FadeIn, tab[:2], lag_ratio=0.3))
            self.play(FadeIn(h2), LaggedStartMap(FadeIn, tab[2:], lag_ratio=0.3))

        with self.say("id_2"):
            self.clear_all(0.4)
            assert 0b0110 ^ 0b1011 == 0b1101 and 0b1101 ^ 0b1011 == 0b0110
            ex = Text("0110\n1011\n1101", font=MONO, font_size=40, line_spacing=1.1).move_to(LEFT * 3.2 + UP * 0.5)
            rule = Line(LEFT * 0.8, RIGHT * 0.8, color=C_DIM).move_to(ex).shift(DOWN * 0.31)
            sg = xor_sign(0.2, C_XOR, 4).next_to(ex, LEFT, buff=0.35)
            can = MathTex(r"x \oplus a \oplus a = x", font_size=60, color=C_XOR).move_to(RIGHT * 2.6 + UP * 0.5)
            self.play(FadeIn(ex[:8]), FadeIn(sg))
            self.play(Create(rule), FadeIn(ex[8:]))
            self.play(Write(can))

        with self.say("id_3"):
            self.clear_all(0.4)
            a, b, t = 0b0110, 0b1011, 0b0101
            want = a ^ b ^ t
            row = VGroup(fp_label(bits(a), C_FILTER, 34, 1.6, 0.7), xor_sign(0.2, C_DIM, 4),
                         fp_label(bits(b), C_FILTER, 34, 1.6, 0.7), xor_sign(0.2, C_DIM, 4),
                         fp_label("?", C_XOR, 34, 1.6, 0.7), Text("=", font_size=36, color=C_DIM),
                         fp_label(bits(t), C_MAYBE, 34, 1.6, 0.7)).arrange(RIGHT, buff=0.3).move_to(UP * 1.0)
            fx = Text("fixed", font_size=24, color=C_DIM).next_to(VGroup(row[0], row[2]), DOWN, buff=0.3)
            tg = Text("target", font_size=24, color=C_MAYBE).next_to(row[6], DOWN, buff=0.3)
            self.play(FadeIn(row), FadeIn(fx), FadeIn(tg))
            sol = MathTex(rf"? = {tt(t)} \oplus {tt(a)} \oplus {tt(b)} = {tt(want)}", font_size=48).move_to(DOWN * 1.0)
            self.play(Write(sol))
            self.play(Transform(row[4], fp_label(bits(want), C_XOR, 34, 1.6, 0.7).move_to(row[4])),
                      Circumscribe(row[4], color=C_XOR))

        tb = ThirdsTable().move_to(DOWN * 0.2)
        with self.say("id_4"):
            self.clear_all(0.4)
            brs = VGroup(*[Brace(tb.part(k), UP, color=C_DIM) for k in range(3)])
            bls = VGroup(*[Text(f"part {k + 1}", font_size=24, color=C_DIM).next_to(brs[k], UP, buff=0.12) for k in range(3)])
            self.play(LaggedStart(*[FadeIn(tb.part(k), shift=UP * 0.2) for k in range(3)], lag_ratio=0.3), FadeIn(tb.idx))
            self.play(FadeIn(brs), FadeIn(bls))
            demo = tb.value_text(4, 0b1011)
            self.play(FadeIn(demo, scale=1.4))
            self.play(Indicate(demo, color=C_XOR))

        ss = SLOTS["cat"]
        with self.say("id_5"):
            self.play(FadeOut(VGroup(brs, bls, demo)), run_time=0.4)
            it = pill("cat", COLOR["cat"], font_size=30).move_to(UP * 2.5)
            arr = VGroup(*[Arrow(it.get_bottom(), tb.cells[s].get_top(), buff=0.08, color=COLOR["cat"], stroke_width=4) for s in ss])
            hs = VGroup(*[Text(f"hash {k + 1}", font_size=22, color=C_DIM).next_to(arr[k].get_center(), d, buff=0.18)
                          for k, d in enumerate((UL, RIGHT, UR))])
            self.play(FadeIn(it))
            for k in range(3):
                self.play(GrowArrow(arr[k]), FadeIn(hs[k]), tb.cells[ss[k]].animate.set_fill(COLOR["cat"], 0.45), run_time=0.7)

        with self.say("id_6"):
            goal = VGroup(MathTex(rf"\text{{slot }}{ss[0]} \oplus \text{{slot }}{ss[1]} \oplus \text{{slot }}{ss[2]} =", font_size=44),
                          fp_label(bits(FP["cat"]), C_MAYBE, 28, 1.25, 0.52)).arrange(RIGHT, buff=0.25).move_to(DOWN * 1.65)
            gl = Text("cat's fingerprint", font_size=24, color=C_MAYBE).next_to(goal, RIGHT, buff=0.3)
            VGroup(goal, gl).set_x(0)
            self.play(FadeIn(goal[1], shift=UP * 0.2), FadeIn(gl))
            self.play(Write(goal[0]))

        with self.say("id_7"):
            self.play(FadeOut(goal), FadeOut(gl), run_time=0.4)
            steps = VGroup(*[pill(s, c, font_size=26) for s, c in
                             (("read 3 slots", C_FILTER), ("XOR", C_XOR), ("same as the fingerprint?", C_MAYBE))])
            steps.arrange(RIGHT, buff=0.9).move_to(DOWN * 1.65)
            ars = VGroup(*[Arrow(steps[k].get_right(), steps[k + 1].get_left(), buff=0.1, color=C_DIM) for k in range(2)])
            self.play(FadeIn(steps[0]))
            self.play(GrowArrow(ars[0]), FadeIn(steps[1]))
            self.play(GrowArrow(ars[1]), FadeIn(steps[2]))

        with self.say("id_8"):
            self.play(FadeOut(VGroup(steps, ars, hs, it, arr)), tb.cells.animate.set_fill(C_FILTER, 0.12), run_time=0.5)
            two = ("owl", "hen")
            ps = {n: pill(n, COLOR[n], font_size=30).move_to([x, 2.4, 0]) for n, x in zip(two, (-1.6, 1.6))}
            ls = VGroup(*[Line(ps[n].get_bottom(), tb.cells[s].get_top(), stroke_color=COLOR[n], stroke_width=4)
                          for n in two for s in SLOTS[n]])
            self.play(*[FadeIn(p) for p in ps.values()], Create(ls))
            shared = [s for s in SLOTS["owl"] if s in SLOTS["hen"]]
            assert shared == [1, 8]
            box = VGroup(*[SurroundingRectangle(tb.cells[s], color=C_FP, buff=0.04, stroke_width=5) for s in shared])
            lb = Text("shared slots", font_size=30, color=C_FP).move_to(DOWN * 1.6)
            self.play(Create(box), FadeIn(lb))
        self.clear_all()


# ======================================================================
GRAPH_AT = LEFT * 1.55 + UP * 0.6
STACK_X, STACK_Y0, STACK_DY = 5.0, -1.55, 0.58


def stack_entry(name, slot, k):
    """Entry number k (0 = bottom) of the stack."""
    e = pill(f"{name} · slot {slot}", COLOR[name], font_size=22, fill_opacity=0.3)
    e[0].stretch_to_fit_width(2.05).stretch_to_fit_height(0.5)
    return e.move_to([STACK_X, STACK_Y0 + k * STACK_DY, 0])


def stack_frame():
    w, y0, y1 = 1.18, STACK_Y0 - 0.33, STACK_Y0 + 5.7 * STACK_DY
    walls = VMobject(stroke_color=C_DIM, stroke_width=4).set_points_as_corners(
        [[STACK_X - w, y1, 0], [STACK_X - w, y0, 0], [STACK_X + w, y0, 0], [STACK_X + w, y1, 0]])
    return VGroup(walls, Text("stack", font_size=26, color=C_DIM).move_to([STACK_X, y1 + 0.35, 0]))


class S04Peeling(NarratedScene):
    def peel_item(self, g, counts, name, slot, present, k, run_time=1.0):
        """Move `name` to the stack, erase its lines and refresh the counts."""
        entry = stack_entry(name, slot, k)
        rest = [n for n in present if n != name]
        changed = {s: g.count_text(s, rest) for s in g.slots_of[name]}
        self.play(FadeOut(g.lines[name]), ReplacementTransform(g.items[name], entry),
                  *[FadeOut(counts[s], shift=DOWN * 0.2) for s in changed],
                  *[FadeIn(t, shift=DOWN * 0.2) for t in changed.values()], run_time=run_time)
        counts.update(changed)
        self.stacked.add(entry)
        return rest

    def ring(self, g, slot):
        cell = g.table.cells[slot]
        return RoundedRectangle(corner_radius=0.12, width=0.96, height=1.72, stroke_color=C_MAYBE, stroke_width=5).move_to(
            cell.get_center() + DOWN * 0.45)

    def construct(self):
        self.section_title(3, "Peeling")
        g = SlotGraph({n: SLOTS[n] for n in MEMBERS}, COLOR).shift(GRAPH_AT + UP * (-0.95))
        self.stacked = VGroup()

        with self.say("pl_1"):
            self.play(LaggedStartMap(FadeIn, VGroup(*g.items.values()), shift=DOWN * 0.2, lag_ratio=0.15), FadeIn(g.table))
            self.play(LaggedStart(*[Create(l) for l in g.lines.values()], lag_ratio=0.3), run_time=2.5)

        present = list(MEMBERS)
        with self.say("pl_2"):
            counts = {s: g.count_text(s, present) for s in range(N_SLOTS)}
            self.play(LaggedStart(*[FadeIn(counts[s], shift=UP * 0.2) for s in counts], lag_ratio=0.15))
            hint = Text("animals per slot", font_size=26, color=C_DIM).next_to(VGroup(*counts.values()), DOWN, buff=0.3)
            self.play(FadeIn(hint))

        with self.say("pl_3"):
            rg = self.ring(g, 0)
            self.play(FadeOut(hint), Create(rg))
            others = [l for n, l in g.lines.items() if n != "cat"]
            self.play(*[l.animate.set_stroke(opacity=0.2) for l in others])
            self.play(Indicate(g.items["cat"], color=C_MAYBE))

        with self.say("pl_4"):
            a, b, c = SLOTS["cat"]
            assert a == 0
            eq = MathTex(rf"\text{{slot }}{a}", "=", r"\text{cat's fingerprint}", rf"\oplus\ \text{{slot }}{b} \oplus \text{{slot }}{c}",
                         font_size=42).next_to(g.table, DOWN, buff=0.95)
            eq[0].set_color(C_MAYBE)
            eq[2].set_color(COLOR["cat"])
            self.play(Write(eq))

        with self.say("pl_5"):
            self.play(FadeOut(eq), *[l.animate.set_stroke(opacity=1) for l in others], FadeIn(stack_frame()), run_time=0.7)
            present = self.peel_item(g, counts, "cat", 0, present, 0, 1.5)
            self.play(FadeOut(rg), run_time=0.3)

        with self.say("pl_6"):
            rg = self.ring(g, 3)
            assert ORDER[1] == ("bat", 3)
            self.play(Create(rg))
            self.play(Indicate(g.items["bat"], color=C_MAYBE))
            present = self.peel_item(g, counts, "bat", 3, present, 1, 1.2)
            self.play(FadeOut(rg), run_time=0.3)

        with self.say("pl_7"):
            for k in range(2, len(ORDER)):
                n, s = ORDER[k]
                rg = self.ring(g, s)
                self.play(Create(rg), run_time=0.5)
                present = self.peel_item(g, counts, n, s, present, k, 0.9)
                self.play(FadeOut(rg), run_time=0.2)

        with self.say("pl_8"):
            self.play(*[g.table.cells[s].animate.set_fill(COLOR[n], 0.45) for n, s in ORDER],
                      *[FadeOut(t) for t in counts.values()], run_time=0.8)
            tags = VGroup(*[Text(n, font_size=24, color=COLOR[n]).move_to(g.table.cells[s]) for n, s in ORDER])
            self.play(LaggedStart(*[TransformFromCopy(self.stacked[k][1], tags[k]) for k in range(len(ORDER))], lag_ratio=0.15))

        with self.say("pl_9"):
            self.clear_all(0.4)
            g = SlotGraph({n: BAD_SLOTS[n] for n in MEMBERS}, COLOR).shift(GRAPH_AT + UP * (-0.95))
            gone = [n for n in MEMBERS if n not in BAD_LEFT]
            self.stacked = VGroup()
            present = list(MEMBERS)
            counts = {s: g.count_text(s, present) for s in range(N_SLOTS)}
            self.play(FadeIn(g), *[FadeIn(t) for t in counts.values()], FadeIn(stack_frame()), run_time=0.7)
            for k, (n, s) in enumerate(BAD_ORDER):
                present = self.peel_item(g, counts, n, s, present, k, 0.8)
            assert present == BAD_LEFT and len(gone) == 2 and all(g.count(s, present) != 1 for s in range(N_SLOTS))
            used = [s for s in range(N_SLOTS) if g.count(s, present)]
            self.play(*[Indicate(counts[s], color=C_FP, scale_factor=1.5) for s in used])
            st = Text("stuck!", font_size=40, weight=BOLD, color=C_FP).next_to(g.table, DOWN, buff=0.85)
            self.play(FadeIn(st, scale=1.4))

        with self.say("pl_10"):
            self.play(FadeOut(st), *[FadeOut(t) for t in counts.values()], *[FadeOut(g.lines[n]) for n in present],
                      *[FadeOut(g.items[n]) for n in present], FadeOut(self.stacked), run_time=0.6)
            g2 = SlotGraph({n: SLOTS[n] for n in MEMBERS}, COLOR).move_to(g, aligned_edge=DOWN)
            g2.shift(g.table.get_center() - g2.table.get_center())
            nw = Text("new hash functions", font_size=30, color=C_NO).next_to(g.table, DOWN, buff=0.6)
            self.play(LaggedStartMap(FadeIn, VGroup(*g2.items.values()), lag_ratio=0.1), FadeIn(nw))
            self.play(LaggedStart(*[Create(l) for l in g2.lines.values()], lag_ratio=0.15), run_time=1.2)

        with self.say("pl_11"):
            self.clear_all(0.4)
            c = 0.42
            full = VGroup(*[Square(c, stroke_color=C_FILTER, stroke_width=2, fill_color=C_FILTER, fill_opacity=0.55) for _ in range(20)])
            full.arrange(RIGHT, buff=0)
            spare = VGroup(*[Square(c, stroke_color=C_XOR, stroke_width=2, fill_color=C_XOR, fill_opacity=0.25) for _ in range(5)])
            spare[4].stretch_to_fit_width(c * 0.6)  # 20 slots x 1.23 = 24.6
            spare.arrange(RIGHT, buff=0).next_to(full, RIGHT, buff=0)
            VGroup(full, spare).move_to(UP * 0.9)
            b1 = Brace(full, UP, color=C_FILTER)
            t1 = Text("one slot per item", font_size=28, color=C_FILTER).next_to(b1, UP, buff=0.15)
            b2 = Brace(spare, UP, color=C_XOR)
            t2 = Text("+23%", font_size=32, weight=BOLD, color=C_XOR).next_to(b2, UP, buff=0.15)
            self.play(FadeIn(full), GrowFromCenter(b1), FadeIn(t1))
            self.play(FadeIn(spare, shift=LEFT * 0.2), GrowFromCenter(b2), FadeIn(t2))
            ok = bullet_row("peeling rarely fails", True, 30).move_to(DOWN * 0.6)
            self.play(FadeIn(ok))

        with self.say("pl_12"):
            no = bullet_row("less room: large sets get stuck", False, 30).next_to(ok, DOWN, buff=0.4, aligned_edge=LEFT)
            self.play(spare.animate.set_opacity(0.08), FadeIn(no))
            self.play(spare.animate.set_stroke(opacity=1).set_fill(opacity=0.25), Circumscribe(t2, color=C_XOR))
        self.clear_all()


# ======================================================================
class S05Filling(NarratedScene):
    def construct(self):
        self.section_title(4, "Filling the table, and lookups")
        tb = ThirdsTable([0] * N_SLOTS).move_to(GRAPH_AT + DOWN * 0.75)
        stack = {n: stack_entry(n, s, k) for k, (n, s) in enumerate(ORDER)}
        frame = stack_frame()
        vals = {s: tb.vals[s] for s in range(N_SLOTS)}
        top = np.array([tb.get_x(), 2.45, 0])
        eq_at = np.array([tb.get_x(), -1.75, 0])
        now = [0] * N_SLOTS  # current table contents

        with self.say("fl_1"):
            self.play(FadeIn(tb), FadeIn(frame), FadeIn(VGroup(*stack.values())))
            up = Arrow([STACK_X - 1.45, STACK_Y0, 0], [STACK_X - 1.45, STACK_Y0 + 5 * STACK_DY, 0], color=C_XOR, buff=0)
            dn = up.copy().rotate(PI)
            self.play(GrowArrow(dn))
            self.play(Indicate(stack[ORDER[-1][0]], color=C_XOR))
            self.play(FadeOut(dn), run_time=0.3)

        def take(name):
            """Pop an item: move it above the table and draw lines to its slots."""
            p = pill(name, COLOR[name], font_size=30).move_to(top)
            fp = VGroup(Text("fingerprint", font_size=24, color=C_DIM), fp_label(bits(FP[name]), COLOR[name], 26, 1.15, 0.46))
            fp.arrange(RIGHT, buff=0.2).next_to(p, RIGHT, buff=0.4)
            ln = VGroup(*[Line(p.get_bottom(), tb.cells[s].get_top(), stroke_color=COLOR[name], stroke_width=4) for s in SLOTS[name]])
            return p, fp, ln

        def solve(name, slot):
            others = [s for s in SLOTS[name] if s != slot]
            res = FP[name] ^ now[others[0]] ^ now[others[1]]
            assert res == TABLE[slot]
            e = MathTex(rf"\text{{slot }}{slot} = ", tt(FP[name]), rf"\oplus {tt(now[others[0]])} \oplus {tt(now[others[1]])} =", tt(res),
                        font_size=42).move_to(eq_at)
            e[1].set_color(COLOR[name])
            e[3].set_color(C_XOR)
            return e, res

        def write(slot, res, e, rt=0.8):
            new = tb.value_text(slot, res)
            self.play(FadeOut(vals[slot]), TransformFromCopy(e[3], new),
                      tb.cells[slot].animate.set_fill(C_XOR, 0.4), run_time=rt)
            vals[slot], now[slot] = new, res

        prev = None
        for cue, name in (("fl_2", "owl"), ("fl_3", "dog")):
            slot = dict(ORDER)[name]
            with self.say(cue):
                p, fp, ln = take(name)
                gone = [FadeOut(prev)] if prev else []
                self.play(*gone, ReplacementTransform(stack[name], p), run_time=0.9)
                box = SurroundingRectangle(tb.cells[slot], color=C_MAYBE, buff=0.05, stroke_width=5)
                self.play(FadeIn(fp), Create(ln))
                self.play(Create(box), run_time=0.5)
                e, res = solve(name, slot)
                self.play(Write(e), run_time=1.5)
                write(slot, res, e)
                prev = VGroup(p, fp, ln, box, e)

        with self.say("fl_4"):
            for name, slot in FILL_ORDER[2:]:
                p, fp, ln = take(name)
                e, res = solve(name, slot)
                box = SurroundingRectangle(tb.cells[slot], color=C_MAYBE, buff=0.05, stroke_width=5)
                self.play(FadeOut(prev), ReplacementTransform(stack[name], p), FadeIn(fp), FadeIn(ln), FadeIn(box), run_time=0.6)
                self.play(FadeIn(e), run_time=0.4)
                write(slot, res, e, 0.6)
                self.wait(0.3)
                prev = VGroup(p, fp, ln, box, e)
            assert now == TABLE

        with self.say("fl_5"):
            self.play(FadeOut(prev), FadeOut(frame), FadeOut(tb.cells), FadeOut(tb.idx),
                      *[FadeOut(v) for v in vals.values()], run_time=0.5)
            cw, ch, x0, y0 = 0.78, 0.52, -2.6, 1.55
            head = VGroup(*[Text(str(s), font_size=22, color=C_DIM).move_to([x0 + s * cw, y0 + 0.5, 0]) for s in range(N_SLOTS)])
            hl = Text("slot", font_size=22, color=C_DIM).move_to([x0 - 1.6, y0 + 0.5, 0])
            grid = VGroup()
            own = VGroup()
            for k, (n, s) in enumerate(FILL_ORDER):
                y = y0 - k * ch
                row = VGroup(Text(f"{k + 1}. {n}", font_size=24, color=COLOR[n]).move_to([x0 - 1.6, y, 0]))
                for j in range(N_SLOTS):
                    row.add(Rectangle(width=cw * 0.92, height=ch * 0.88, stroke_width=0, fill_color=COLOR[n],
                                      fill_opacity=0.75 if j == s else (0.25 if j in SLOTS[n] else 0.04)).move_to([x0 + j * cw, y, 0]))
                own.add(Text("set", font_size=20, weight=BOLD, color=BLACK).move_to(row[1 + s]))
                grid.add(row)
            self.play(FadeIn(head), FadeIn(hl), LaggedStartMap(FadeIn, grid, shift=UP * 0.1, lag_ratio=0.2))
            self.play(FadeIn(own, lag_ratio=0.2))
            k = [n for n, _ in FILL_ORDER].index("bat")
            s = FILL_ORDER[k][1]
            above = SurroundingRectangle(VGroup(*[grid[i][1 + s] for i in range(k)]), color=C_NO, buff=0.03, stroke_width=4)
            al = Text("nobody used it before", font_size=26, color=C_NO).move_to([x0 + 4 * cw, y0 - 6 * ch - 0.15, 0])
            self.play(Create(above), FadeIn(al))
            for k2 in (4 + 1, 1):  # cat, dog
                s2 = FILL_ORDER[k2][1]
                self.play(Transform(above, SurroundingRectangle(VGroup(*[grid[i][1 + s2] for i in range(k2)]), color=C_NO,
                                                                buff=0.03, stroke_width=4)), run_time=0.8)

        full = ThirdsTable(TABLE).move_to(UP * 0.4)
        for s in range(N_SLOTS):
            if TABLE[s]:
                full.cells[s].set_fill(C_XOR, 0.4)
        with self.say("fl_6"):
            self.clear_all(0.4)
            self.play(FadeIn(full))
            ms = VGroup(*[VGroup(pill(n, COLOR[n], font_size=26), check_mark(scale=0.7)).arrange(DOWN, buff=0.2)
                          for n, _ in FILL_ORDER]).arrange(RIGHT, buff=0.6).move_to(DOWN * 1.5)
            self.play(LaggedStartMap(FadeIn, ms, shift=UP * 0.2, lag_ratio=0.2))
            zl = VGroup(*[SurroundingRectangle(full.cells[s], color=C_DIM, buff=0.04, stroke_width=4) for s in (4, 6, 8)])
            zt = Text("left over: 0000", font_size=26, color=C_DIM).move_to(UP * 1.6)
            self.play(Create(zl), FadeIn(zt))

        with self.say("fl_7"):
            self.play(FadeOut(VGroup(ms, zl, zt)), run_time=0.5)
            lab = Text("the whole filter: 9 × 4 = 36 bits", font_size=32, color=C_FILTER).move_to(UP * 1.7)
            self.play(FadeIn(lab), full.cells.animate.set_fill(C_FILTER, 0.12))
            self.play(Circumscribe(full.cells, color=C_XOR))

        shown = [lab]

        def ask(name):
            """Show the lines, the three slots and their XOR for one lookup."""
            card = pill(f"“{name}” ?", C_MAYBE, font_size=30).move_to(UP * 2.75)
            ln = VGroup(*[Line(card.get_bottom(), full.cells[s].get_top(), stroke_color=C_XOR, stroke_width=4) for s in SLOTS[name]])
            sel = [full.cells[s] for s in SLOTS[name]]
            self.play(*[FadeOut(m) for m in shown], FadeIn(card), run_time=0.5)
            self.play(Create(ln), *[m.animate.set_fill(C_XOR, 0.45) for m in sel])
            x = MathTex(r" \oplus ".join(tt(TABLE[s]) for s in SLOTS[name]) + "=", font_size=42)
            res = fp_label(bits(lookup(TABLE, name)), C_XOR, 28, 1.25, 0.5)
            VGroup(x, res).arrange(RIGHT, buff=0.2).move_to(DOWN * 0.95)
            self.play(Write(x), FadeIn(res), run_time=0.9)
            shown[:] = [card, ln, x, res]
            return sel

        def verdict(name, text, color):
            good = lookup(TABLE, name) == FP[name]
            cmp_ = VGroup(Text("fingerprint", font_size=26, color=C_DIM), fp_label(bits(FP[name]), C_ITEM, 28, 1.25, 0.5),
                          (check_mark if good else cross_mark)(color, 0.8)).arrange(RIGHT, buff=0.25)
            p = pill(text, color, font_size=28)
            VGroup(cmp_, p).arrange(RIGHT, buff=0.7).move_to(DOWN * 1.95)
            self.play(FadeIn(cmp_))
            self.play(FadeIn(p, scale=1.2))
            shown.extend([cmp_, p])

        def reset(sel):
            self.play(*[m.animate.set_fill(C_FILTER, 0.12) for m in sel], run_time=0.3)

        with self.say("q_1"):
            sel = ask("cat")
        with self.say("q_2"):
            verdict("cat", "probably yes", C_MAYBE)
        with self.say("q_3"):
            reset(sel)
            sel = ask("rat")
            verdict("rat", "definitely not", C_NO)
        with self.say("q_4"):
            reset(sel)
            sel = ask("gnu")
            verdict("gnu", "probably yes  (false positive)", C_FP)

        with self.say("q_5"):
            reset(sel)
            self.play(*[FadeOut(m) for m in shown], run_time=0.4)
            nf = Text("no false negatives", font_size=36, color=C_NO).move_to(UP * 1.9)
            ms = VGroup(*[VGroup(pill(n, COLOR[n], font_size=26), check_mark(scale=0.7)).arrange(DOWN, buff=0.2)
                          for n in MEMBERS]).arrange(RIGHT, buff=0.6).move_to(DOWN * 1.4)
            self.play(LaggedStartMap(FadeIn, ms, shift=UP * 0.2, lag_ratio=0.15), FadeIn(nf))

        with self.say("q_6"):
            self.clear_all(0.4)
            cpu = labeled_box("processor", None, C_XOR, 2.6, 1.2).move_to(UP * 1.8)
            mem = VGroup(*[Rectangle(width=0.2, height=0.6, stroke_color=C_FILTER, stroke_width=1, fill_color=C_FILTER, fill_opacity=0.12)
                           for _ in range(54)]).arrange(RIGHT, buff=0).move_to(DOWN * 0.9)
            ml = Text("the table, in memory", font_size=26, color=C_DIM).next_to(mem, DOWN, buff=0.3)
            tgt = [7, 25, 46]
            self.play(FadeIn(cpu), FadeIn(mem), FadeIn(ml))
            ar = VGroup(*[Arrow(mem[j].get_top(), cpu.get_bottom() + RIGHT * (k - 1) * 0.7, buff=0.1, color=C_XOR)
                          for k, j in enumerate(tgt)])
            self.play(*[mem[j].animate.set_fill(C_XOR, 1) for j in tgt], run_time=0.5)
            self.play(*[GrowArrow(a) for a in ar])
            st = Text("all three at once", font_size=28, color=C_XOR).next_to(cpu, RIGHT, buff=0.5)
            self.play(FadeIn(st))
        self.clear_all()


# ======================================================================
class S06Math(NarratedScene):
    def bar_chart(self, title, data, unit, scale, top=1.5, dy=1.05):
        """Horizontal bars. Returns (title text, list of (bar, name, value) groups)."""
        ttl = Text(title, font_size=32).to_edge(UP, buff=0.55)
        x0, rows = -2.6, []
        for k, (n, v, col, s) in enumerate(data):
            y = top - k * dy
            b = Rectangle(width=v * scale, height=0.62, stroke_width=0, fill_color=col, fill_opacity=0.85)
            b.move_to([x0, y, 0], aligned_edge=LEFT)
            rows.append(VGroup(b, Text(n, font_size=28).next_to([x0, y, 0], LEFT, buff=0.3),
                               Text(f"{s}{unit}", font_size=28, weight=BOLD, color=col).next_to(b, RIGHT, buff=0.2)))
        return ttl, rows

    def grow(self, row):
        self.play(GrowFromEdge(row[0], LEFT), FadeIn(row[1:]), run_time=0.9)

    def construct(self):
        self.section_title(5, "How accurate, how small, how fast?")

        with self.say("m_1"):
            eps = MathTex(r"\varepsilon = \frac{1}{2^{k}}", font_size=72, color=C_MAYBE).move_to(UP * 1.2)
            rn = Text("k = fingerprint bits", font_size=26, color=C_DIM).next_to(eps, DOWN, buff=0.35)
            self.play(Write(eps), FadeIn(rn))

        with self.say("m_2"):
            rows = VGroup(MathTex(r"k = 4:\quad", r"\tfrac{1}{16}", r"= 6.25\%", font_size=46),
                          MathTex(r"k = 8:\quad", r"\tfrac{1}{256}", r"\approx 0.4\%", font_size=46))
            rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(DOWN * 1.4)
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(FadeIn(rows[1], shift=UP * 0.2))

        assert abs(8 * 1.23 - 9.84) < 1e-9 and round(8 * 1.44, 1) == 11.5
        with self.say("m_3"):
            self.clear_all(0.4)
            calc = MathTex(r"8", r"\times", r"1.23", "=", r"9.84", font_size=72).move_to(UP * 1.0)
            calc[0].set_color(C_FILTER)
            calc[2].set_color(C_XOR)
            l1 = Text("bits per slot", font_size=24, color=C_FILTER).next_to(calc[0], DOWN, buff=0.5).shift(LEFT * 0.7)
            l2 = Text("slots per item", font_size=24, color=C_XOR).next_to(calc[2], DOWN, buff=0.5)
            l3 = Text("bits per item", font_size=24).next_to(calc[4], DOWN, buff=0.5).shift(RIGHT * 0.5)
            self.play(Write(calc))
            self.play(FadeIn(l1), FadeIn(l2), FadeIn(l3))

        ttl, bars = self.bar_chart("Bits per item, at a 0.4% error rate",
                                   [("Bloom", 11.5, C_BLOOM, "11.5"), ("xor", 9.84, C_XOR, "9.8"), ("limit", 8, C_NO, "8")],
                                   "", 0.52)
        with self.say("m_4"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl))
            self.grow(bars[0])
            self.grow(bars[1])
        with self.say("m_5"):
            self.grow(bars[2])
            x = bars[2][0].get_right()[0]
            wall = DashedLine([x, 2.0, 0], [x, -1.1, 0], color=C_NO, stroke_width=4)
            self.play(Create(wall))
            ex = VGroup(Text("+44%", font_size=30, weight=BOLD, color=C_BLOOM), Text("+23%", font_size=30, weight=BOLD, color=C_XOR))
            for e, r in zip(ex, bars):
                e.next_to(r[2], RIGHT, buff=0.6)
            self.play(FadeIn(ex[0], scale=1.3))
            self.play(FadeIn(ex[1], scale=1.3))

        ttl, bars = self.bar_chart("Lookup time per item (authors' test, 10 million items)",
                                   [("xor", 23, C_XOR, "23"), ("cuckoo", 31, C_CUCKOO, "31"), ("Bloom", 40, C_BLOOM, "40")], " ns", 6.0 / 40)
        with self.say("m_6"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl))
            self.grow(bars[0])
        with self.say("m_7"):
            self.grow(bars[2])
            self.grow(bars[1])

        ttl, bars = self.bar_chart("Building time per item (authors' test, 10 million items)",
                                   [("xor", 110, C_XOR, "110"), ("Bloom", 60, C_BLOOM, "60")], " ns", 6.0 / 110)
        with self.say("m_8"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl))
            self.grow(bars[0])
            self.grow(bars[1])
        self.clear_all()


# ======================================================================
class S07Variants(NarratedScene):
    def variant_title(self, name, color=C_XOR):
        return Text(name, font_size=38, weight=BOLD, color=color).to_edge(UP, buff=0.4)

    def strip(self, n=30, w=0.36, color=C_FILTER):
        return VGroup(*[Rectangle(width=w, height=0.6, stroke_color=color, stroke_width=1.5, fill_color=color, fill_opacity=0.1)
                        for _ in range(n)]).arrange(RIGHT, buff=0)

    def construct(self):
        self.section_title(6, "Variants")

        # ---- fingerprint size
        def slot_row(name, n, frac, y):
            bs = VGroup(*[Square(0.32, stroke_color=C_XOR, stroke_width=2, fill_color=C_XOR, fill_opacity=0.4) for _ in range(n)])
            bs.arrange(RIGHT, buff=0.04).move_to([-3.4, y, 0], aligned_edge=LEFT)
            return VGroup(Text(name, font_size=32, weight=BOLD, color=C_XOR).move_to([-4.6, y, 0]), bs,
                          Text(frac, font_size=30, color=C_MAYBE).move_to([4.6, y, 0]))

        with self.say("v_1"):
            t = self.variant_title("Fingerprint size")
            hd = VGroup(Text("bits per slot", font_size=24, color=C_DIM).move_to([-0.55, 1.8, 0]),
                        Text("false positives", font_size=24, color=C_DIM).move_to([4.6, 1.8, 0]))
            r8 = slot_row("xor8", 8, "1 in 256", 0.9)
            self.play(FadeIn(t), FadeIn(hd))
            self.play(FadeIn(r8, shift=RIGHT * 0.2))
        with self.say("v_2"):
            assert 2 ** 16 == 65536
            r16 = slot_row("xor16", 16, "1 in 65,536", -0.4)
            self.play(FadeIn(r16[0]), LaggedStartMap(FadeIn, r16[1], lag_ratio=0.05))
            self.play(FadeIn(r16[2], scale=1.3))

        # ---- xor+   (30 slots, 6 empty = 20%; the paper reports about 19%)
        empty_a = {2, 8, 13, 17, 22, 28}
        empty_b = {12, 21, 22, 25, 27, 29}

        def paint(st, empty):
            for j, m in enumerate(st):
                m.set_fill(GREY_E if j in empty else C_XOR, 0.15 if j in empty else 0.55)
            return st

        with self.say("v_3"):
            self.clear_all(0.4)
            t = self.variant_title("xor+")
            s1 = paint(self.strip(), empty_a).move_to(UP * 1.0)
            zeros = VGroup(*[Text("0", font=MONO, font_size=24, color=C_FP, weight=BOLD).move_to(s1[j]) for j in sorted(empty_a)])
            lab = Text("empty: about 1 slot in 5", font_size=28, color=C_FP).next_to(s1, UP, buff=0.35)
            self.play(FadeIn(t), FadeIn(s1))
            self.play(LaggedStartMap(FadeIn, zeros, scale=1.5, lag_ratio=0.1), FadeIn(lab))

        with self.say("v_4"):
            s2 = paint(self.strip(), empty_b).move_to(s1)
            z2 = VGroup(*[Text("0", font=MONO, font_size=24, color=C_FP, weight=BOLD).move_to(s2[j]) for j in sorted(empty_b)])
            br = Brace(s2[20:], DOWN, color=C_DIM)
            bl = Text("last third", font_size=24, color=C_DIM).next_to(br, DOWN, buff=0.12)
            self.play(FadeOut(lab), Transform(s1, s2), Transform(zeros, z2), run_time=1.3)
            self.play(GrowFromCenter(br), FadeIn(bl))
            keep = [j for j in range(20, 30) if j not in empty_b]
            tail = VGroup(*[s2[j].copy() for j in keep])
            head = s2[:20].copy()
            packed = VGroup(head, tail)
            tail.arrange(RIGHT, buff=0).next_to(head, RIGHT, buff=0)
            packed.shift(DOWN * 2.0)
            self.play(TransformFromCopy(s1[:20], head), *[TransformFromCopy(s1[j], tail[k]) for k, j in enumerate(keep)], run_time=1.3)

        with self.say("v_5"):
            ix = pill("index", C_MAYBE, font_size=24).next_to(packed, RIGHT, buff=0.25)
            self.play(FadeIn(ix, scale=1.3))
            tr = VGroup(bullet_row("9.2 bits, not 9.8", True, 28), bullet_row("slower lookups", False, 28))
            tr.arrange(RIGHT, buff=1.0).move_to(DOWN * 2.05)
            self.play(FadeIn(tr[0], shift=UP * 0.2))
            self.play(FadeIn(tr[1], shift=UP * 0.2))

        # ---- binary fuse
        with self.say("v_6"):
            self.clear_all(0.4)
            t = self.variant_title("Binary fuse filter", C_FUSE)
            s1 = self.strip(36, 0.3).move_to(UP * 0.7)
            for k in range(1, 3):
                s1[12 * k:].shift(RIGHT * 0.2)
            s1.set_x(0)
            for j in (4, 19, 30):
                s1[j].set_fill(C_XOR, 1)
            l1 = Text("xor filter: 3 big parts", font_size=28, color=C_XOR).next_to(s1, UP, buff=0.35)
            self.play(FadeIn(t))
            self.play(FadeIn(s1), FadeIn(l1))

        with self.say("v_7"):
            s2 = self.strip(36, 0.24)
            for k in range(1, 12):
                s2[3 * k:].shift(RIGHT * 0.12)
            s2.move_to(DOWN * 1.1)
            l2 = Text("binary fuse: many small segments", font_size=28, color=C_FUSE).next_to(s2, UP, buff=0.35)
            use = [13, 15, 20]
            assert [j // 3 for j in use] == [4, 5, 6]
            win = SurroundingRectangle(s2[12:21], color=WHITE, buff=0.045, stroke_width=3)
            wl = Text("3 segments in a row", font_size=24).next_to(win, DOWN, buff=0.15)
            self.play(FadeIn(s2), FadeIn(l2))
            self.play(*[s2[j].animate.set_fill(C_FUSE, 1) for j in use], Create(win), FadeIn(wl))
            for shift in (4, -7, 3):
                nxt = [j + 3 * shift for j in use]
                self.play(*[s2[j].animate.set_fill(C_FILTER, 0.1) for j in use if j not in nxt],
                          *[s2[j].animate.set_fill(C_FUSE, 1) for j in nxt],
                          VGroup(win, wl).animate.shift(s2[nxt[0]].get_center() - s2[use[0]].get_center()), run_time=0.8)
                use = nxt

        # Each column is a segment; its height is the number of items that start there and still wait.
        data = fuse_rounds()
        last = max(r for _, r in data)
        cw, base, unit = 0.36, -1.35, 0.022
        cols = SEGS - 2
        x_of = [(-(cols - 1) / 2 + s) * cw for s in range(cols)]

        def left_after(r):
            h = [0] * cols
            for s, rr in data:
                h[s] += rr >= r
            return h

        def column(s, h):
            b = Rectangle(width=cw * 0.82, height=max(h * unit, 0.02), stroke_width=0, fill_color=C_FUSE, fill_opacity=0.8 if h else 0.25)
            return b.move_to([x_of[s], base, 0], aligned_edge=DOWN)

        with self.say("v_8"):
            self.clear_all(0.4)
            t = self.variant_title("Peeling a binary fuse filter", C_FUSE)
            bars = VGroup(*[column(s, h) for s, h in enumerate(left_after(0))])
            ax = Line([x_of[0] - 0.3, base - 0.03, 0], [x_of[-1] + 0.3, base - 0.03, 0], color=C_DIM, stroke_width=3)
            al = Text("table segments", font_size=24, color=C_DIM).next_to(ax, DOWN, buff=0.2)
            yl = Text("items still to peel", font_size=24, color=C_DIM).move_to(UP * 2.25)
            self.play(FadeIn(t), Create(ax), FadeIn(al), FadeIn(yl), LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.03))
            ends = VGroup(Arrow([x_of[0] - 0.7, 1.6, 0], [x_of[1], 0.95, 0], color=C_MAYBE, buff=0),
                          Arrow([x_of[-1] + 0.7, 1.6, 0], [x_of[-2], 0.95, 0], color=C_MAYBE, buff=0))
            self.play(GrowArrow(ends[0]), GrowArrow(ends[1]))
            frames = [round(last * f / 7) for f in range(1, 8)] + [last + 1]
            for r in frames[:2]:
                self.play(*[Transform(bars[s], column(s, h)) for s, h in enumerate(left_after(r))], run_time=0.9)

        with self.say("v_9"):
            self.play(FadeOut(ends), run_time=0.3)
            for r in frames[2:]:
                self.play(*[Transform(bars[s], column(s, h)) for s, h in enumerate(left_after(r))], run_time=0.8, rate_func=linear)
            self.play(FadeIn(check_mark(scale=2).move_to(UP * 0.4)))

        ttl = Text("Extra space above the limit", font_size=34).to_edge(UP, buff=0.55)
        chart = []
        for k, (n, v, col, s) in enumerate([("Bloom", 44, C_BLOOM, "44%"), ("xor", 23, C_XOR, "23%"),
                                            ("binary fuse, 3 slots", 13, C_FUSE, "~13%"), ("binary fuse, 4 slots", 8, C_FUSE, "~8%")]):
            y = 1.7 - k * 0.95
            b = Rectangle(width=v * 7.0 / 44, height=0.58, stroke_width=0, fill_color=col, fill_opacity=0.85)
            b.move_to([-2.3, y, 0], aligned_edge=LEFT)
            chart.append(VGroup(b, Text(n, font_size=26).next_to([-2.3, y, 0], LEFT, buff=0.25),
                                Text(s, font_size=28, weight=BOLD, color=col).next_to(b, RIGHT, buff=0.2)))

        def grow(row):
            self.play(GrowFromEdge(row[0], LEFT), FadeIn(row[1:]), run_time=0.8)

        with self.say("v_10"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl))
            for row in chart[:3]:
                grow(row)

        with self.say("v_11"):
            self.play(*[FadeOut(m) for m in [ttl, *chart[:3]]], run_time=0.4)
            t = self.variant_title("Faster to build", C_FUSE)
            rows = VGroup()
            for name, col, js, y in (("xor", C_XOR, (5, 26, 44), 1.1), ("binary fuse", C_FUSE, (22, 25, 28), -0.7)):
                st = self.strip(50, 0.17).move_to([1.1, y, 0])
                for j in js:
                    st[j].set_fill(col, 1)
                rows.add(VGroup(Text(name, font_size=28, color=col).next_to(st, LEFT, buff=0.35), st))
            n1 = Text("jumps all over memory", font_size=24, color=C_DIM).next_to(rows[0][1], DOWN, buff=0.2)
            n2 = Text("stays in one small area", font_size=24, color=C_DIM).next_to(rows[1][1], DOWN, buff=0.2)
            self.play(FadeIn(t), FadeIn(rows[0]), FadeIn(n1))
            self.play(FadeIn(rows[1]), FadeIn(n2))
            self.play(Create(SurroundingRectangle(rows[1][1][21:30], color=WHITE, buff=0.06, stroke_width=4)))

        with self.say("v_12"):
            self.clear_all(0.4)
            self.play(FadeIn(ttl), *[FadeIn(r) for r in chart[:3]], run_time=0.6)
            grow(chart[3])
            sl = Text("lookups: ~30% longer", font_size=26, color=C_FP).next_to(chart[3][2], RIGHT, buff=0.6)
            self.play(FadeIn(sl))

        with self.say("v_13"):
            self.clear_all(0.4)
            q = VGroup(Text("“… binary fuse filters render xor filters\npractically obsolete.”", font_size=38, line_spacing=1.2),
                       Text("Graf & Lemire, 2022", font_size=26, color=C_DIM)).arrange(DOWN, buff=0.4).move_to(UP * 0.8)
            ex = pill("small sets (under ~10,000 items): xor is still fine", C_XOR, font_size=26).move_to(DOWN * 1.4)
            self.play(FadeIn(q, shift=UP * 0.2))
            self.play(FadeIn(ex, shift=UP * 0.2))

        with self.say("v_14"):
            self.clear_all(0.4)
            fam = VGroup(pill("xor", C_XOR, font_size=34), pill("binary fuse", C_FUSE, font_size=34), pill("Ribbon", C_FILTER, font_size=34))
            fam.arrange(RIGHT, buff=1.0).move_to(UP * 0.7)
            pl = Text("built by peeling", font_size=26, color=C_DIM).next_to(fam[:2], DOWN, buff=0.4)
            rb = Text("another way", font_size=26, color=C_DIM).next_to(fam[2], DOWN, buff=0.4)
            self.play(FadeIn(fam[:2]), FadeIn(pl))
            self.play(FadeIn(fam[2], scale=1.2), FadeIn(rb))
            self.play(FadeIn(Text("coming in another video", font_size=30, color=C_FILTER).move_to(DOWN * 1.4)))
        self.clear_all()


# ======================================================================
class S08ProsCons(NarratedScene):
    def construct(self):
        self.section_title(7, "Pros and cons")
        pros = ["Small: less than Bloom, cuckoo", "Fast: always three slots", "Simple lookup code"]
        cons = ["Static: no adds, no deletes", "Needs all items first; slower build", "Memory-hungry while building",
                "Duplicates must be removed"]
        ph = Text("Pros", font_size=40, color=C_NO, weight=BOLD)
        ch = Text("Cons", font_size=40, color=C_FP, weight=BOLD)
        prow = VGroup(*[bullet_row(t, True, font_size=26) for t in pros]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        crow = VGroup(*[bullet_row(t, False, font_size=26) for t in cons]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        pcol = VGroup(ph, prow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ccol = VGroup(ch, crow).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        ccol.move_to(UP * 0.35).align_to(RIGHT * 0.5, LEFT)
        pcol.align_to(LEFT * 6.3, LEFT).align_to(ccol, UP)
        divider = Line(UP * 2.9, DOWN * 2.4, color=C_DIM, stroke_width=2).move_to(RIGHT * 0.05 + UP * 0.25)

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
        self.section_title(8, "Where these filters shine")

        with self.say("u_1"):
            b = pill("build once", C_XOR, font_size=30)
            line = Line(ORIGIN, RIGHT * 7.5, color=C_FILTER, stroke_width=6)
            VGroup(b, line).arrange(RIGHT, buff=0.2).move_to(UP * 0.5)
            lab = Text("look up, look up, look up …", font_size=28, color=C_FILTER).next_to(line, DOWN, buff=0.4)
            self.play(FadeIn(b, scale=1.2))
            self.play(Create(line), FadeIn(lab), run_time=1.5)
            ticks = VGroup(*[Dot(line.point_from_proportion(p), color=C_MAYBE, radius=0.09) for p in np.linspace(0.05, 0.95, 12)])
            self.play(LaggedStartMap(FadeIn, ticks, scale=2, lag_ratio=0.1))

        files = VGroup(*[VGroup(file_icon(BLUE_D, None, 1.4), filter_icon(C_XOR, 0.6, None)).arrange(DOWN, buff=0.3)
                         for _ in range(5)]).arrange(RIGHT, buff=0.9).move_to(DOWN * 0.7)
        with self.say("u_2"):
            self.clear_all(0.4)
            q = pill("who has “cat”?", C_ITEM, font_size=28).move_to(UP * 2.3)
            self.play(LaggedStart(*[FadeIn(f[0]) for f in files], lag_ratio=0.15))
            self.play(LaggedStart(*[FadeIn(f[1], shift=UP * 0.2) for f in files], lag_ratio=0.15), FadeIn(q))
            marks = VGroup(*[(check_mark(C_MAYBE, 0.8) if k == 3 else cross_mark(C_DIM, 0.8)).next_to(f, UP, buff=0.3)
                             for k, f in enumerate(files)])
            self.play(LaggedStartMap(FadeIn, marks, lag_ratio=0.15))
            self.play(*[f[0].animate.set_opacity(0.15) for k, f in enumerate(files) if k != 3])

        def product(name, note, color):
            db = database_icon(color, None, 1.2)
            nm = VGroup(Text(name, font_size=52, weight=BOLD), Text(note, font_size=26, color=C_DIM)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
            return VGroup(db, nm).arrange(RIGHT, buff=0.7).move_to(UP * 1.0)

        with self.say("u_3"):
            self.clear_all(0.4)
            p1 = product("Databend", "cloud data warehouse", BLUE_D)
            sw = VGroup(pill("Bloom", C_BLOOM, font_size=30), Arrow(LEFT * 0.6, RIGHT * 0.6, color=C_DIM),
                        pill("xor", C_XOR, font_size=30)).arrange(RIGHT, buff=0.3).move_to(DOWN * 1.1)
            self.play(FadeIn(p1, shift=UP * 0.2))
            self.play(FadeIn(sw[0]))
            self.play(GrowArrow(sw[1]), FadeIn(sw[2], shift=RIGHT * 0.2))

        with self.say("u_4"):
            self.clear_all(0.4)
            p2 = product("Pebble", "storage engine inside CockroachDB", TEAL_D)
            self.play(FadeIn(p2, shift=UP * 0.2))
            self.play(FadeIn(pill("binary fuse", C_FUSE, font_size=30).move_to(DOWN * 1.1), shift=UP * 0.2))

        with self.say("u_5"):
            self.clear_all(0.4)
            pw = pill("password123", C_ITEM, font_size=28).move_to(LEFT * 4.6 + UP * 0.5)
            fl = filter_icon(C_XOR, 1.4).move_to(LEFT * 0.6 + UP * 0.3)
            db = database_icon(BLUE_D, "full list", 1.1).move_to(RIGHT * 4.4 + UP * 0.3)
            pw.set_y(fl.get_y())
            a1 = Arrow(pw.get_right(), fl.get_left(), color=C_DIM)
            a2 = Arrow(fl.get_right(), db.get_left(), color=C_MAYBE)
            wn = Text("leaked?", font_size=26, color=C_MAYBE).next_to(a2, UP, buff=0.15)
            ck = Text("confirm", font_size=24, color=C_DIM).next_to(a2, DOWN, buff=0.15)
            self.play(FadeIn(pw), FadeIn(fl), GrowArrow(a1))
            self.play(GrowArrow(a2), FadeIn(wn), FadeIn(db), FadeIn(ck))

        with self.say("u_6"):
            self.clear_all(0.4)
            srv = labeled_box("server", "builds the filter", C_FILTER, 3.0, 1.4).move_to(LEFT * 4.5 + UP * 0.4)
            dev = VGroup(*[VGroup(RoundedRectangle(corner_radius=0.08, width=0.55, height=0.95, stroke_color=C_DIM,
                                                   fill_color=C_DIM, fill_opacity=0.15), Dot(radius=0.04, color=C_DIM).shift(DOWN * 0.38))
                           for _ in range(12)]).arrange_in_grid(3, 4, buff=(0.5, 0.35)).move_to(RIGHT * 3.8 + UP * 0.4)
            self.play(FadeIn(srv), FadeIn(dev))
            fi = [filter_icon(C_XOR, 0.4, None).move_to(srv.get_right() + RIGHT * 0.4) for _ in dev]
            self.play(LaggedStart(*[f.animate.move_to(d) for f, d in zip(fi, dev)], lag_ratio=0.08), run_time=2)

        with self.say("u_7"):
            self.clear_all(0.4)
            e = MathTex(r"\text{slot }0 \oplus \text{slot }3 \oplus \text{slot }6 =", font_size=50)
            f = pill("fingerprint", C_MAYBE, font_size=32)
            VGroup(e, f).arrange(RIGHT, buff=0.35).move_to(UP * 0.8)
            v = pill("value", C_FILTER, font_size=32).move_to(f)
            self.play(Write(e), FadeIn(f))
            self.play(FadeOut(f, shift=UP * 0.4), FadeIn(v, shift=UP * 0.4))
            self.play(FadeIn(Text("a map that never stores its keys", font_size=30, color=C_FILTER).move_to(DOWN * 0.9)))
        self.clear_all()


# ======================================================================
class S10NotUse(NarratedScene):
    def construct(self):
        self.section_title(9, "When not to use one")
        items = [("Items keep arriving", "Bloom filter"), ("Items come and go", "cuckoo filter"),
                 ("Short-lived filters", "building may not pay off"), ("Only speed counts", "blocked Bloom filter"),
                 ("Too big to build in memory", "split the set"), ("A wrong “yes” is unacceptable", "use an exact set")]
        rows = VGroup(*[VGroup(cross_mark(scale=0.7), Text(a, font_size=28), Text("→ " + b, font_size=24, color=C_DIM))
                        .arrange(RIGHT, buff=0.3) for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.34)
        col_x = max(r[1].get_right()[0] for r in rows) + 0.4
        for r in rows:
            r[2].move_to(r[1], coor_mask=[0, 1, 0]).align_to([col_x, 0, 0], LEFT)
        rows.move_to(DOWN * 0.1)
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
            ttl = Text("Recap", font_size=56, weight=BOLD, color=C_XOR)
            self.play(Write(ttl))
            self.play(ttl.animate.scale(0.6).to_edge(UP, buff=0.35))

        tb = ThirdsTable(TABLE).move_to(UP * 0.1)
        with self.say("s_2"):
            it = pill("cat", COLOR["cat"], font_size=30).move_to(UP * 2.0)
            ln = VGroup(*[Line(it.get_bottom(), tb.cells[s].get_top(), stroke_color=COLOR["cat"], stroke_width=4) for s in SLOTS["cat"]])
            eq = MathTex(r" \oplus ".join(tt(TABLE[s]) for s in SLOTS["cat"]) + "=" + tt(FP["cat"]), font_size=46, color=C_XOR)
            eq.move_to(DOWN * 1.6)
            self.play(FadeIn(tb), FadeIn(it))
            self.play(Create(ln), *[tb.cells[s].animate.set_fill(COLOR["cat"], 0.45) for s in SLOTS["cat"]])
            self.play(Write(eq))

        with self.say("s_3"):
            self.play(FadeOut(VGroup(tb, it, ln, eq)), run_time=0.4)
            down = VGroup(*[pill(n, COLOR[n], font_size=26) for n, _ in ORDER]).arrange(RIGHT, buff=0.55).move_to(UP * 0.9)
            back = VGroup(*[pill(f"slot {s}", COLOR[n], font_size=22, fill_opacity=0.4) for n, s in ORDER])
            for b, d in zip(back, down):
                b.move_to([d.get_x(), -0.9, 0])
            a1 = Arrow(down.get_left() + UP * 0.65, down.get_right() + UP * 0.65, color=C_XOR, buff=0)
            a2 = Arrow(back.get_right() + DOWN * 0.6, back.get_left() + DOWN * 0.6, color=C_NO, buff=0)
            l1 = Text("peel", font_size=28, color=C_XOR).next_to(a1, LEFT, buff=0.3)
            l2 = Text("fill", font_size=28, color=C_NO).next_to(a2, LEFT, buff=0.3)
            self.play(GrowArrow(a1), FadeIn(l1), LaggedStartMap(FadeIn, down, lag_ratio=0.25), run_time=1.8)
            self.play(GrowArrow(a2), FadeIn(l2), LaggedStart(*[FadeIn(b) for b in reversed(back)], lag_ratio=0.25), run_time=1.8)

        with self.say("s_4"):
            self.play(FadeOut(VGroup(down, back, a1, a2, l1, l2)), run_time=0.4)
            tr = VGroup(bullet_row("quick lookups, little memory", True, 34), bullet_row("the set can't change", False, 34))
            tr.arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to(UP * 0.2)
            self.play(FadeIn(tr[0], shift=UP * 0.2))
            self.play(FadeIn(tr[1], shift=UP * 0.2))

        with self.say("s_5"):
            self.play(FadeOut(tr), run_time=0.4)
            nums = VGroup(*[VGroup(Text(p, font_size=60, weight=BOLD, color=c), Text(n, font_size=26, color=C_DIM)).arrange(DOWN, buff=0.25)
                            for p, n, c in (("23%", "xor", C_XOR), ("13%", "binary fuse, 3 slots", C_FUSE), ("8%", "binary fuse, 4 slots", C_FUSE))])
            nums.arrange(RIGHT, buff=1.2).move_to(UP * 0.4)
            h = Text("extra space", font_size=28, color=C_DIM).next_to(nums, DOWN, buff=0.7)
            self.play(FadeIn(nums[0]), FadeIn(h))
            self.play(FadeIn(nums[1], shift=RIGHT * 0.3))
            self.play(FadeIn(nums[2], shift=RIGHT * 0.3))

        with self.say("s_6"):
            self.clear_all(0.4)
            pairs = [("items keep arriving", "Bloom", C_BLOOM), ("items come and go", "cuckoo", C_CUCKOO),
                     ("the set is fixed", "xor / binary fuse", C_XOR)]
            for k, (a, b, col) in enumerate(pairs):
                y = 1.6 - 1.2 * k
                p = pill(a, col, font_size=30)
                p.move_to([0.2 - p.width / 2, y, 0])
                self.play(FadeIn(p, shift=UP * 0.2), FadeIn(Text("→  " + b, font_size=36, weight=BOLD, color=col)
                                                           .move_to([0.8, y, 0], aligned_edge=LEFT)))

        with self.say("s_7"):
            self.clear_all(0.4)
            sg = VGroup(*[xor_sign(0.4) for _ in range(3)]).arrange(RIGHT, buff=0.9).move_to(DOWN * 1.0)
            self.play(Write(Text("Thanks for watching!", font_size=56, weight=BOLD).move_to(UP * 0.6)),
                      LaggedStart(*[Create(m) for m in sg], lag_ratio=0.3))
        self.wait(1)
        self.clear_all()
