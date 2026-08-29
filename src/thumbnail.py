"""Grounded YouTube thumbnail (1280x720) in the clinic-dataviz data-viz aesthetic — a still frame.
Everything is pulled from build_content() so it generalises to ANY clinic; nothing hardcoded,
nothing invented. Render:  manim -s -r 1280,720 src/thumbnail.py Thumbnail --media_dir out/media
"""
from __future__ import annotations
import os, sys, pathlib
from manim import *
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from content import build_content

C = build_content()

BG = "#0a0d11"; INK = "#f2f6fb"; MUTE = "#8a97a6"; GRID = "#1b2230"
RED = "#ff4d45"; AMBER = "#f2c14e"; TEAL = "#3ad9b7"; BLUE = "#4d8bd6"; CARD = "#11161e"


def glow(mobj, color, layers=10, spread=0.10, opacity=0.05):
    """Cheap soft-glow: stack scaled, low-opacity copies behind a mobject. Sexified accent."""
    g = VGroup()
    for i in range(layers, 0, -1):
        c = mobj.copy().set_stroke(width=0).set_fill(color, opacity=opacity)
        c.scale(1 + spread * i / layers)
        g.add(c)
    return g


class Thumbnail(Scene):
    def construct(self):
        self.camera.background_color = BG
        FW = config.frame_width
        # vertical gradient wash + subtle vignette
        wash = Rectangle(width=FW + 1, height=config.frame_height + 1,
                         stroke_width=0).set_fill(color=["#101826", "#0a0d11"], opacity=1)
        wash.set_sheen_direction(UP)
        self.add(wash)
        # faint grid lines for the "diagnostic" feel
        grid = VGroup(*[Line([x, -4, 0], [x, 4, 0], color=GRID, stroke_width=1, stroke_opacity=0.35)
                        for x in range(-7, 8)])
        self.add(grid)

        diag = C["diag"]
        n_pains = diag["n_pains"]
        pains = diag["pains"][:6]
        fmax = diag["freq_max"] or 1
        up = C["eco"]["uplift"]
        up_pct = f"+{up*100:.0f}%" if up <= 1 else f"+{up:.0f}%"

        # ── LEFT: headline block ───────────────────────────────────
        kicker = Text("AI OPERATIONS DIAGNOSTIC", weight=BOLD, color=TEAL).scale(0.40)
        h1 = Text(f"{n_pains} PROBLEMS.", weight=BOLD, color=INK).scale(1.55)
        h2 = Text("1 PLATFORM.", weight=BOLD, color=TEAL).scale(1.55)
        head = VGroup(kicker, h1, h2).arrange(DOWN, aligned_edge=LEFT, buff=0.26)
        # platform chip
        pname = Text(C["platform_name"], weight=BOLD, color=INK).scale(0.55)
        chipbox = SurroundingRectangle(pname, color=TEAL, fill_color=CARD, fill_opacity=0.95,
                                       buff=0.22, corner_radius=0.14, stroke_width=2)
        chip = VGroup(chipbox, pname)
        sub = Text(f"grounded in {C['reviews']} patient reviews", color=MUTE).scale(0.42)
        left = VGroup(head, chip, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        left.to_edge(LEFT, buff=0.7).to_edge(UP, buff=0.7)

        # ── RIGHT: pareto bars + uplift badge ──────────────────────
        BARW, GAP, MAXH = 0.52, 0.30, 3.0
        bars = VGroup()
        for i, p in enumerate(pains):
            h = max(0.25, MAXH * p["freq"] / fmax)
            col = interpolate_color(ManimColor(RED), ManimColor(AMBER), i / max(1, len(pains) - 1))
            bar = Rectangle(width=BARW, height=h, stroke_width=0).set_fill(col, opacity=1)
            cap = RoundedRectangle(width=BARW, height=0.12, corner_radius=0.06,
                                   stroke_width=0).set_fill(col, opacity=1).move_to(bar.get_top())
            num = Text(str(p["freq"]), weight=BOLD, color=INK).scale(0.30).next_to(bar, UP, buff=0.10)
            bars.add(VGroup(bar, cap, num).align_to(ORIGIN, DOWN))
        bars.arrange(RIGHT, buff=GAP, aligned_edge=DOWN)
        baseline = Line(bars.get_corner(DL) + LEFT * 0.1, bars.get_corner(DR) + RIGHT * 0.1,
                        color=GRID, stroke_width=2)
        barblk = VGroup(bars, baseline)
        barblk.to_edge(RIGHT, buff=0.9).to_edge(UP, buff=1.2)

        # uplift badge with glow
        badge_val = Text(up_pct, weight=BOLD, color=TEAL).scale(1.9)
        badge_lab = Text("appointment attendance", color=INK).scale(0.42)
        badge = VGroup(badge_val, badge_lab).arrange(DOWN, buff=0.12)
        badge.to_edge(RIGHT, buff=1.0).to_edge(DOWN, buff=0.85)
        self.add(glow(badge_val, TEAL, layers=12, spread=0.16, opacity=0.045))

        # accent underline beneath headline
        accent = Line(left.get_corner(DL) + DOWN * 0.05, left.get_corner(DL) + RIGHT * 3.2 + DOWN * 0.05,
                      color=TEAL, stroke_width=6)

        self.add(left, accent, barblk, badge)
