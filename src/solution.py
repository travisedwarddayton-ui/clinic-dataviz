"""General SOLUTION-architecture scene — reads a factory-graph architecture.json (elements that
each ADDRESS a diagnosed pain) and renders a premium diagram of the solution. No economics, no
fabricated figures; every module is labelled with the grounded pain it fixes. Env-driven like
charts.py — works for ANY client.
    DATAVIZ_ARCH=.../architecture.json DATAVIZ_CLIENT="Lamborghini Miami" \
        manim -qh src/solution.py SolutionArchitecture
"""
from __future__ import annotations
import os, json, pathlib, textwrap
from manim import *

ARCH = os.getenv("DATAVIZ_ARCH",
                 "/mnt/projects/dev/factory-graph/runs/validation/teknon_cache/architecture.json")
CLIENT = os.getenv("DATAVIZ_CLIENT", "Centro Médico Teknon")
LAYER = os.getenv("DATAVIZ_LAYER", "one connected operations layer")

A = json.loads(pathlib.Path(ARCH).read_text())
ELEMS = A["elements"]

BG = "#0b0e12"; INK = "#e8eef5"; MUTE = "#8a97a6"; CARD = "#141b25"
EDGE = "#26465f"; ACCENT = "#36c2a6"; HI = "#e8413a"


def wrap(s, w):
    return "\n".join(textwrap.wrap(s, w))


class SolutionArchitecture(Scene):
    def construct(self):
        self.camera.background_color = BG
        title = Text(CLIENT, weight=BOLD, color=INK).scale(0.62).to_corner(UL, buff=0.6)
        sub = Text(f"The solution — {LAYER} that closes the diagnosed gaps", color=MUTE).scale(0.34)
        sub.next_to(title, DOWN, aligned_edge=LEFT, buff=0.18)
        self.play(FadeIn(title, shift=0.2 * DOWN), FadeIn(sub), run_time=0.6)

        spine = RoundedRectangle(width=11.8, height=0.7, corner_radius=0.12, color=ACCENT,
                                 fill_color=ACCENT, fill_opacity=0.12, stroke_width=2).move_to(1.25 * DOWN)
        spine_lbl = Text("Connected front-desk + service-transparency layer",
                         color=ACCENT).scale(0.32).move_to(spine.get_center())

        n = len(ELEMS)
        xs = [interpolate(-5.0, 5.0, i / (n - 1)) if n > 1 else 0 for i in range(n)]
        cards = []
        for e, x in zip(ELEMS, xs):
            addr = (e.get("addresses") or ["—"])[0]
            card = RoundedRectangle(width=3.4, height=2.0, corner_radius=0.14, color=EDGE,
                                    fill_color=CARD, fill_opacity=1, stroke_width=2).move_to([x, 1.25, 0])
            nm = Text(wrap(e["name"], 22), color=INK, line_spacing=0.7).scale(0.26).move_to(card.get_center() + 0.3 * UP)
            fix = Text("fixes: " + wrap(addr, 28), color=HI, line_spacing=0.7).scale(0.2).next_to(nm, DOWN, buff=0.16)
            conn = Line([x, card.get_bottom()[1], 0], [x, spine.get_top()[1], 0], color=EDGE, stroke_width=2)
            cards.append(VGroup(conn, card, nm, fix))

        self.play(Create(spine), FadeIn(spine_lbl), run_time=0.7)
        for c in cards:
            self.play(Create(c[0]), FadeIn(c[1]), Write(c[2]), FadeIn(c[3]), run_time=0.5)
        foot = Text("source: factory-graph design · each module addresses a grounded customer pain",
                    color=MUTE).scale(0.26).to_corner(DL, buff=0.45)
        self.play(FadeIn(foot), run_time=0.4)
        self.wait(1.3)
