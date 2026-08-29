"""Full-length grounded film: title → problem (Pareto/Matrix in charts.py) → platform →
7× capability spotlights (problem→solution→technical) → economics → close.
Render a scene:  manim -qh src/film.py Cap1
All content from content.build_content() (grounded). € withheld (directional).
"""
from __future__ import annotations
import os, sys, pathlib, re
from manim import *
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from content import build_content, wrap
from opener import build_opener

C = build_content()
OP = build_opener(C)

BG = "#0b0e12"; INK = "#e8eef5"; MUTE = "#8a97a6"; GRID = "#1b2230"
RED = "#e8413a"; AMBER = "#f2c14e"; TEAL = "#36c2a6"; BLUE = "#4d8bd6"; CARD = "#11161e"


def header(idx, name):
    tag = Text(f"CAPABILITY {idx} / {len(C['caps'])}", weight=BOLD, color=TEAL).scale(0.30)
    nm = Text(name, weight=BOLD, color=INK).scale(0.52)
    g = VGroup(tag, nm).arrange(DOWN, aligned_edge=LEFT, buff=0.10).to_corner(UL, buff=0.55)
    return g

def band_label(txt, color):
    return Text(txt, weight=BOLD, color=color).scale(0.26)

def chip(txt, color=BLUE):
    t = Text(txt, color=INK).scale(0.26)
    box = SurroundingRectangle(t, color=color, fill_color=CARD, fill_opacity=0.9,
                               buff=0.13, corner_radius=0.09, stroke_width=1.4)
    return VGroup(box, t)

def clean_sla(target):
    target = re.sub(r"^\d+\s*(?=[<>])", "", target).split("(")[0].strip()
    return target

def footer(txt):
    return Text(txt, color=MUTE).scale(0.24).to_corner(DL, buff=0.4)


class CapabilitySpotlight(Scene):
    IDX = 1
    def construct(self):
        self.camera.background_color = BG
        cap = C["caps"][self.IDX - 1]
        freq = cap["problem"]["freq"]
        self.play(FadeIn(header(cap["idx"], cap["name"]), shift=0.2 * DOWN), run_time=0.7)

        LX = -6.4          # left narrative column anchor
        # ── PROBLEM ────────────────────────────────────────────────
        py = 1.95
        plab = band_label("THE PROBLEM", RED).move_to([LX + 0.95, py + 0.6, 0])
        vt = ValueTracker(0)
        num = always_redraw(lambda: Text(str(int(vt.get_value())), weight=BOLD, color=RED).scale(0.9)
                            .move_to([LX + 0.45, py, 0]))
        nlab = Text("reviews", color=MUTE).scale(0.28).move_to([LX + 0.45, py - 0.62, 0])
        quote = Text(f'“{wrap(cap["problem"]["quote"], 30)}”', slant=ITALIC, color="#d7e0ea").scale(0.32)
        quote.next_to([LX + 1.25, py + 0.45, 0], DR, buff=0.05).align_to([LX + 1.25, py + 0.45, 0], UL)
        self.play(FadeIn(plab, shift=0.1 * RIGHT)); self.add(num)
        self.play(vt.animate.set_value(freq), FadeIn(nlab), FadeIn(quote, shift=0.2 * RIGHT), run_time=1.3)

        arr1 = Arrow([LX + 0.45, py - 0.95, 0], [LX + 0.45, py - 1.45, 0], color=GRID,
                     buff=0.05, stroke_width=4, max_tip_length_to_length_ratio=0.5)
        self.play(GrowArrow(arr1), run_time=0.35)

        # ── SOLUTION ───────────────────────────────────────────────
        sy = -0.1
        slab = band_label("THE SOLUTION", TEAL).move_to([LX + 0.95, sy + 0.55, 0])
        sol = Text(wrap(cap["solution"], 46), color=INK).scale(0.33)
        sol.next_to([LX + 0.1, sy + 0.22, 0], DR, buff=0.05).align_to([LX + 0.1, sy + 0.22, 0], UL)
        solbar = Line([LX - 0.05, sy + 0.55, 0], [LX - 0.05, sy - 0.55, 0], color=TEAL, stroke_width=4)
        self.play(FadeIn(slab, shift=0.1 * RIGHT))
        self.play(Create(solbar), FadeIn(sol, shift=0.2 * RIGHT), run_time=0.8)

        arr2 = Arrow([LX + 0.45, sy - 0.78, 0], [LX + 0.45, sy - 1.28, 0], color=GRID,
                     buff=0.05, stroke_width=4, max_tip_length_to_length_ratio=0.5)
        self.play(GrowArrow(arr2), run_time=0.35)

        # ── HOW IT WORKS ───────────────────────────────────────────
        ty = -2.0
        tlab = band_label("HOW IT WORKS", BLUE).move_to([LX + 0.95, ty + 0.5, 0])
        spoken = Text(wrap(cap["tech"]["spoken"], 44), color="#c2cdd9").scale(0.28)
        spoken.next_to([LX + 0.1, ty + 0.2, 0], DR, buff=0.05).align_to([LX + 0.1, ty + 0.2, 0], UL)
        self.play(FadeIn(tlab, shift=0.1 * RIGHT), FadeIn(spoken), run_time=0.7)

        # ── RIGHT technical card (shared spine + SLAs) ─────────────
        chips = VGroup(*[chip(u, TEAL).scale(0.86) for u in cap["tech"]["uses"]]).arrange(DOWN, buff=0.16)
        ctitle = Text("RIDES ON THE SHARED SPINE", weight=BOLD, color=TEAL).scale(0.25)
        parts = [ctitle, chips]
        if cap["tech"]["slas"]:
            div = Line(LEFT * 1.4, RIGHT * 1.4, color=GRID, stroke_width=1.5)
            sver = Text("ENGINEERED BUDGETS", weight=BOLD, color=BLUE).scale(0.23)
            sbadges = VGroup(*[chip(f"SLA   {v}", BLUE).scale(0.86) for v in cap["tech"]["slas"]]) \
                .arrange(DOWN, buff=0.14)
            parts += [div, sver, sbadges]
        inner = VGroup(*parts).arrange(DOWN, buff=0.26)
        cardbg = SurroundingRectangle(inner, color=GRID, fill_color=CARD, fill_opacity=0.92,
                                      buff=0.4, corner_radius=0.16, stroke_width=1.5)
        techcard = VGroup(cardbg, inner).to_edge(RIGHT, buff=0.5).set_y(-0.15)
        self.play(FadeIn(cardbg, scale=0.96), FadeIn(ctitle), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(c, shift=0.15 * LEFT) for c in chips], lag_ratio=0.18), run_time=0.9)
        if cap["tech"]["slas"]:
            self.play(FadeIn(div), FadeIn(sver),
                      LaggedStart(*[GrowFromCenter(s) for s in sbadges], lag_ratio=0.2), run_time=0.8)

        self.play(FadeIn(footer(
            f"grounded in {freq} reviews + technical design · source: factory-graph diagnosis"),
            shift=0.1 * UP), run_time=0.5)
        self.wait(1.4)


# 7 concrete capability scenes
for _i in range(1, len(C["caps"]) + 1):
    globals()[f"Cap{_i}"] = type(f"Cap{_i}", (CapabilitySpotlight,), {"IDX": _i})


class OpenerCard(Scene):
    """Constant thesis hook (same every case-study) + data-driven 'today's case-study' lead-in."""
    def construct(self):
        self.camera.background_color = BG
        kicker = Text("THE THESIS", weight=BOLD, color=TEAL).scale(0.30)
        # constant thesis — highlight the call to action ("let's connect")
        thesis = Text(wrap(OP["thesis"], 56), color=INK, t2c={"let's connect": TEAL}).scale(0.42)
        rule = Line(LEFT * 5.2, RIGHT * 5.2, color=GRID, stroke_width=1.5)
        lead = Text(wrap(OP["lead"], 78), color="#aeb9c6").scale(0.30)
        g = VGroup(kicker, thesis, rule, lead).arrange(DOWN, buff=0.36).move_to(ORIGIN)
        g.scale_to_fit_height(min(g.height, 7.0))
        self.play(FadeIn(kicker, shift=0.2 * DOWN), run_time=0.6)
        self.play(Write(thesis), run_time=1.8)
        self.play(Create(rule), run_time=0.4)
        self.play(FadeIn(lead, shift=0.15 * UP), run_time=1.0)
        self.wait(2.2)


class TitleCard(Scene):
    def construct(self):
        self.camera.background_color = BG
        kicker = Text("AI OPERATIONS DIAGNOSTIC", weight=BOLD, color=TEAL).scale(0.34)
        name = Text(C["platform_name"], weight=BOLD, color=INK).scale(1.5)
        sub = Text(f"{C['client']}", color="#cdd8e3").scale(0.5)
        line = Text(f"{C['reviews']} patient reviews · {C['diag']['total_freq']} cited problems · "
                    f"{len(C['caps'])} engineered capabilities", color=MUTE).scale(0.34)
        g = VGroup(kicker, name, sub, line).arrange(DOWN, buff=0.32)
        self.play(FadeIn(kicker, shift=0.2 * DOWN), run_time=0.6)
        self.play(Write(name), run_time=1.1)
        self.play(FadeIn(sub, shift=0.1 * UP), FadeIn(line, shift=0.1 * UP), run_time=0.8)
        self.wait(1.6)


class PlatformArchitecture(Scene):
    """The shared spine (substrate services) with the capability modules riding on it."""
    def construct(self):
        self.camera.background_color = BG
        title = VGroup(
            Text("ONE PLATFORM, ONE SPINE", weight=BOLD, color=TEAL).scale(0.30),
            Text(f"{C['platform_name']} — every capability on a shared foundation", weight=BOLD,
                 color=INK).scale(0.46),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).to_corner(UL, buff=0.55)
        self.play(FadeIn(title, shift=0.2 * DOWN), run_time=0.7)

        # capability modules row (top)
        mods = C["modules"]
        mboxes = VGroup(*[chip(m.replace(" System", "").replace(" Program", "")
                              .replace(" Engine", "").replace(" Hub", ""), TEAL).scale(0.78)
                          for m in mods]).arrange(RIGHT, buff=0.18)
        mboxes.scale_to_fit_width(12.6).to_edge(UP, buff=2.0)
        # shared spine (bottom) — substrate services
        sboxes = VGroup(*[chip(s, BLUE).scale(0.82) for s in C["substrate"]]).arrange(RIGHT, buff=0.2)
        sboxes.scale_to_fit_width(12.6).to_edge(DOWN, buff=1.4)
        spine = SurroundingRectangle(sboxes, color=BLUE, fill_color="#0e1620", fill_opacity=0.5,
                                     buff=0.3, corner_radius=0.14, stroke_width=2)
        spine_lab = Text("shared spine", color=BLUE).scale(0.26).next_to(spine, UP, buff=0.12).align_to(spine, LEFT)

        self.play(LaggedStart(*[FadeIn(m, shift=0.1 * DOWN) for m in mboxes], lag_ratio=0.1), run_time=1.2)
        self.play(Create(spine), FadeIn(spine_lab), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(s, shift=0.1 * UP) for s in sboxes], lag_ratio=0.1), run_time=1.2)
        # connectors
        conns = VGroup(*[Line(m.get_bottom(), [m.get_bottom()[0], spine.get_top()[1], 0],
                              color=GRID, stroke_width=2) for m in mboxes])
        self.play(LaggedStart(*[Create(c) for c in conns], lag_ratio=0.08), run_time=1.0)
        self.play(FadeIn(footer("no silos · one source of truth · source: platform design"),
                         shift=0.1 * UP), run_time=0.5)
        self.wait(1.4)


class EconomicsScene(Scene):
    def construct(self):
        self.camera.background_color = BG
        title = VGroup(
            Text("WHAT IT'S WORTH (HONESTLY)", weight=BOLD, color=TEAL).scale(0.30),
            Text("+25% appointment attendance — built from two proven levers", weight=BOLD,
                 color=INK).scale(0.44),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).to_corner(UL, buff=0.55)
        self.play(FadeIn(title, shift=0.2 * DOWN), run_time=0.7)

        levers = C["eco"]["levers"]
        cards = []
        for lv in levers:
            pct = f"{lv['value']*100:.0f}%"
            v = Text(pct, weight=BOLD, color=AMBER).scale(1.2)
            nm = Text(wrap(lv["name"], 22), color=INK).scale(0.32)
            cf = Text(f"confidence: {lv['conf']}", color=MUTE).scale(0.24)
            body = VGroup(v, nm, cf).arrange(DOWN, buff=0.18)
            box = SurroundingRectangle(body, color=GRID, fill_color=CARD, fill_opacity=0.9,
                                       buff=0.4, corner_radius=0.14, stroke_width=1.5)
            cards.append(VGroup(box, body))
        cg = VGroup(*cards).arrange(RIGHT, buff=0.7).shift(DOWN * 0.3)
        self.play(LaggedStart(*[FadeIn(c, shift=0.2 * UP) for c in cards], lag_ratio=0.3), run_time=1.2)

        eq = Text("→  +25% attendance uplift", weight=BOLD, color=TEAL).scale(0.5)
        eq.next_to(cg, DOWN, buff=0.55)
        self.play(Write(eq), run_time=0.9)
        self.play(FadeIn(footer("€ withheld — directional until the clinic's real volume & pricing · "
                                "source: meta-analysis + Catalan baseline"), shift=0.1 * UP), run_time=0.5)
        self.wait(1.5)


class CloseCard(Scene):
    def construct(self):
        self.camera.background_color = BG
        line1 = Text("The AI supports.", weight=BOLD, color=MUTE).scale(0.8)
        line2 = Text("The clinician decides.", weight=BOLD, color=INK).scale(0.8)
        g = VGroup(line1, line2).arrange(DOWN, buff=0.3)
        inv = Text("that line is non-negotiable", slant=ITALIC, color=TEAL).scale(0.4)
        inv.next_to(g, DOWN, buff=0.6)
        self.play(FadeIn(line1, shift=0.2 * UP), run_time=0.7)
        self.play(FadeIn(line2, shift=0.2 * UP), run_time=0.7)
        self.play(Write(inv), run_time=0.9)
        self.wait(1.8)
