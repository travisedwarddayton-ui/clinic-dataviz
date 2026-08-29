"""Ultra-quality animated data-analytics charts for a clinic's problem definition.
General: all data from diagnosis.json via data.py. Render e.g.:
    manim -qh src/charts.py PainPareto
Scenes: PainPareto (frequency), PriorityMatrix (frequency x severity), SeverityShare.
"""
from __future__ import annotations
import os, sys, pathlib
from manim import *

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import load_dataset

DIAG = os.getenv("DATAVIZ_DIAGNOSIS",
                 "/mnt/projects/dev/factory-graph/runs/validation/teknon_cache/diagnosis.json")
CLIENT = os.getenv("DATAVIZ_CLIENT", "Centro Médico Teknon")
REVIEWS = int(os.getenv("DATAVIZ_REVIEWS", "630"))
NOUN = os.getenv("DATAVIZ_NOUN", "patient")  # audience noun: "patient" (clinic) | "customer" (any business)
DATA = load_dataset(DIAG)

# ── palette (premium dark analytics) ─────────────────────────────────────────
BG = "#0b0e12"
INK = "#e8eef5"
MUTE = "#8a97a6"
GRID = "#1b2230"
LO = "#f2c14e"   # lower-severity amber
HI = "#e8413a"   # higher-severity red
ACCENT = "#36c2a6"

def sev_color(sev: float):
    lo, hi = DATA["sev_min"], DATA["sev_max"]
    a = 0.0 if hi <= lo else (sev - lo) / (hi - lo)
    return interpolate_color(ManimColor(LO), ManimColor(HI), a)

def title_block(client, subtitle):
    t = Text(client, weight=BOLD, color=INK).scale(0.62)
    s = Text(subtitle, color=MUTE).scale(0.34)
    t.to_corner(UL, buff=0.6)
    s.next_to(t, DOWN, aligned_edge=LEFT, buff=0.18)
    return VGroup(t, s)

def footer(txt):
    return Text(txt, color=MUTE).scale(0.26).to_corner(DL, buff=0.45)


class PainPareto(Scene):
    def construct(self):
        self.camera.background_color = BG
        pains = DATA["pains"]
        head = title_block(CLIENT,
            f"Problem definition — {DATA['total_freq']} of {REVIEWS} {NOUN} reviews cite "
            f"{DATA['n_pains']} recurring failures")
        self.play(FadeIn(head, shift=0.2*DOWN), run_time=0.8)

        x0 = -2.7                      # bar left edge
        bar_max = 5.1                  # max bar length (units) — leaves room for the priority card
        scale = bar_max / DATA["freq_max"]
        top_y, bot_y = 1.9, -2.7
        rows = len(pains)
        ys = [top_y - (top_y - bot_y) * i / (rows - 1) for i in range(rows)]

        # faint baseline axis
        axis = Line([x0, top_y + 0.5, 0], [x0, bot_y - 0.5, 0], color=GRID, stroke_width=2)
        self.play(Create(axis), run_time=0.5)

        trackers, bars, nums, labels = [], [], [], []
        for p, y in zip(pains, ys):
            vt = ValueTracker(0.0)
            col = sev_color(p["sev"])
            bar = always_redraw(lambda vt=vt, y=y, col=col: RoundedRectangle(
                width=max(0.02, vt.get_value() * scale), height=0.40, corner_radius=0.05,
                fill_color=col, fill_opacity=1.0, stroke_width=0
            ).move_to([x0 + max(0.02, vt.get_value() * scale) / 2, y, 0]))
            num = always_redraw(lambda vt=vt, y=y: Text(str(int(round(vt.get_value()))),
                weight=BOLD, color=INK).scale(0.40)
                .move_to([x0 + max(0.02, vt.get_value() * scale) + 0.40, y, 0]))
            lab = Text(p["short"], color="#c7d2dd").scale(0.33)
            lab.move_to([x0 - 0.25, y, 0]).align_to([x0 - 0.25, y, 0], RIGHT)
            trackers.append(vt); bars.append(bar); nums.append(num); labels.append(lab)

        self.play(LaggedStart(*[FadeIn(l, shift=0.15*RIGHT) for l in labels],
                              lag_ratio=0.08, run_time=1.2))
        self.add(*bars, *nums)
        self.play(LaggedStart(*[vt.animate.set_value(p["freq"])
                                for vt, p in zip(trackers, pains)],
                              lag_ratio=0.12, run_time=2.6, rate_func=rate_functions.ease_out_cubic))
        self.wait(0.2)

        # emphasise the #1 pain with a priority insight card (fills the top-right space)
        top_bar = bars[0]
        glow = SurroundingRectangle(top_bar, color=HI, buff=0.06, stroke_width=2.5,
                                    corner_radius=0.06)
        top3 = sum(p["freq"] for p in pains[:3]); share = top3 / DATA["total_freq"]
        card_lines = VGroup(
            Text("PRIORITY", weight=BOLD, color=HI).scale(0.26),
            Text(pains[0]["short"], weight=BOLD, color=INK).scale(0.34),
            Text("most frequent + most severe", color=MUTE).scale(0.25),
            Text(f"top {len(pains)} pains = {share:.0%} of all complaints", color=ACCENT).scale(0.25),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        card_bg = SurroundingRectangle(card_lines, color=GRID, fill_color="#11161e",
                                       fill_opacity=0.85, buff=0.28, corner_radius=0.12, stroke_width=1.5)
        card = VGroup(card_bg, card_lines).to_corner(UR, buff=0.55).shift(DOWN * 0.35)
        self.play(Create(glow), run_time=0.6)
        self.play(FadeIn(card, shift=0.2 * LEFT), run_time=0.7)

        self.play(FadeIn(footer(
            f"coverage {DATA['coverage']:.0%} of reviews · bars graded by severity (amber→red) · "
            f"source: {NOUN} reviews → factory-graph diagnosis"), shift=0.1*UP), run_time=0.6)
        self.wait(1.6)


class PriorityMatrix(Scene):
    """Frequency x severity bubble plot — the 'what to fix first' view. Bubble = evidence volume."""
    def construct(self):
        self.camera.background_color = BG
        pains = DATA["pains"]
        head = title_block(CLIENT, "Priority matrix — frequency × severity  "
                           f"(bubble size = volume of {NOUN} evidence)")
        self.play(FadeIn(head, shift=0.2*DOWN), run_time=0.8)

        L, R, B, T = -4.4, 5.2, -2.7, 2.2          # plot frame
        fmax = DATA["freq_max"]; smin, smax = DATA["sev_min"], DATA["sev_max"]
        padx, pady = 0.5, 0.4
        def fx(f): return L + padx + (R - L - 2*padx) * (f / fmax)
        def fy(s): return B + pady + (T - B - 2*pady) * ((s - smin) / (smax - smin) if smax > smin else .5)
        nqmax = max(p["n_quotes"] for p in pains)

        xax = Line([L, B, 0], [R, B, 0], color=GRID, stroke_width=2.5)
        yax = Line([L, B, 0], [L, T, 0], color=GRID, stroke_width=2.5)
        xlab = Text("more frequent →", color=MUTE).scale(0.30).next_to(xax, DOWN, buff=0.2).align_to(xax, RIGHT)
        ylab = Text("more severe →", color=MUTE).scale(0.30).rotate(PI/2).next_to(yax, LEFT, buff=0.2).align_to(yax, UP)
        self.play(Create(xax), Create(yax), FadeIn(xlab), FadeIn(ylab), run_time=0.8)

        # quadrant guides at medians + "fix first" zone
        mfx, mfy = fx(30), fy(0.64)
        vmed = DashedLine([mfx, B, 0], [mfx, T, 0], color="#222c3a", stroke_width=1.5)
        hmed = DashedLine([L, mfy, 0], [R, mfy, 0], color="#222c3a", stroke_width=1.5)
        zone = Rectangle(width=R-mfx, height=T-mfy, stroke_width=0,
                         fill_color=HI, fill_opacity=0.06).move_to([(mfx+R)/2, (mfy+T)/2, 0])
        ztag = Text("FIX FIRST", weight=BOLD, color=HI).scale(0.30).move_to([(mfx+R)/2, T-0.25, 0])
        self.play(Create(vmed), Create(hmed), FadeIn(zone), FadeIn(ztag), run_time=0.8)

        import numpy as np
        cx, cy = (L + R) / 2, (B + T) / 2
        bubbles, labels = [], []
        for p in pains:
            px, py = fx(p["freq"]), fy(p["sev"])
            r = 0.13 + 0.42 * (p["n_quotes"] / nqmax) ** 0.5
            c = Circle(radius=r, color=sev_color(p["sev"]), fill_opacity=0.82,
                       stroke_color=INK, stroke_width=1.2).move_to([px, py, 0])
            # radial-outward label placement (de-clutters the central cluster); right-edge points
            # get pushed up so the label stays in frame.
            d = np.array([px - cx, py - cy, 0.0])
            d = np.array([0.0, 1.0, 0.0]) if np.linalg.norm(d) < 0.1 else d / np.linalg.norm(d)
            if px > R - 1.6:
                d = np.array([-0.3, 1.0, 0.0]); d /= np.linalg.norm(d)
            lab = Text(p["short"], color="#cdd8e3").scale(0.245).next_to(c, d, buff=0.12)
            bubbles.append(c); labels.append(lab)
        self.play(LaggedStart(*[AnimationGroup(GrowFromCenter(b), FadeIn(l))
                                for b, l in zip(bubbles, labels)],
                              lag_ratio=0.14, run_time=2.6))
        self.play(Indicate(bubbles[0], scale_factor=1.18, color=HI), run_time=0.9)
        self.play(FadeIn(footer(
            "each bubble = one problem · position = frequency × severity · size = " + NOUN + " quotes · "
            "source: factory-graph diagnosis"), shift=0.1*UP), run_time=0.6)
        self.wait(1.6)
