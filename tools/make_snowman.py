"""Flat chocolate snowman (one layer) for the LuckyBot on the Ender-3 V2 Neo.

Kept under ~80 s of drawing, because the flow drops after ~2 min.
Three stacked rings (each drawn twice, the second 1.2 mm inside), stick arms
drawn out and back, a top hat, and small dots for eyes and buttons.
E is NEGATIVE (plunger down) and relative (M83): send as-is, no InvertExtrusion.
Usage: python make_snowman.py [out.gcode] [height_mm] [flow] [speed_mm_s] [z_extra] [cx] [cy] [--png]
"""
import math, sys

a = [x for x in sys.argv if x != "--png"]
OUT = a[1] if len(a) > 1 else "snowman.gcode"
H = float(a[2]) if len(a) > 2 else 60.0
FLOW = float(a[3]) if len(a) > 3 else 6.0
F_PRINT = int(float(a[4]) * 60) if len(a) > 4 else 600
Z_EXTRA = float(a[5]) if len(a) > 5 else -0.7
CX = float(a[6]) if len(a) > 6 else 110.0
CY = float(a[7]) if len(a) > 7 else 75.0          # bottom of the snowman; it grows toward +Y
LAYER, W = 0.5, 0.84
Z_PRINT = LAYER + Z_EXTRA
PLUNGER_AREA = math.pi * 10.5 ** 2
E_PER_MM = FLOW * W * LAYER / PLUNGER_AREA
PRIME, F_TRAVEL, SEG = 1.5, 3000, 1.0
s = H / 60.0

out, e_total, dist_total, last = [], 0.0, 0.0, [None]
def g(t): out.append(t)
def P(p): return CX + p[0] * s, CY + p[1] * s
def travel(p):
    g(f"G1 Z{Z_PRINT + 1:.2f} F600")
    x, y = P(p); g(f"G0 X{x:.3f} Y{y:.3f} F{F_TRAVEL}"); last[0] = (x, y)
    g(f"G1 Z{Z_PRINT:.2f} F300")
def draw(p):
    global e_total, dist_total
    x, y = P(p); d = math.dist(last[0], (x, y)); e = d * E_PER_MM
    e_total += e; dist_total += d
    g(f"G1 X{x:.3f} Y{y:.3f} E{-e:.5f} F{F_PRINT}"); last[0] = (x, y)
def ring(c, r, start=-90):
    """circle of radius r around c, starting and ending at angle `start` (deg)."""
    n = max(12, int(2 * math.pi * r * s / SEG))
    for i in range(1, n + 1):
        t = math.radians(start + 360 * i / n)
        draw((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
def double_ring(c, r, start=-90):
    t = math.radians(start)
    travel((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
    ring(c, r, start)
    ri = r - 1.2 / s
    draw((c[0] + ri * math.cos(t), c[1] + ri * math.sin(t)))
    ring(c, ri, start)
def dot(c, r=1.0):
    travel((c[0] + r, c[1])); ring(c, r, 0)

# body (design units = mm at H=60)
BOT, MID, HEAD = ((0, 13), 13), ((0, 33), 9), ((0, 46.5), 6)

g(f"; chocolate snowman H={H} mm, flow {FLOW}, speed {F_PRINT/60:.0f}, z_extra {Z_EXTRA}, E NEGATIVE = plunger down")
g("M302 P1 ; cold extrusion allowed")
g("M92 E750 ; LuckyBot E-steps")
g("M107")
g("G28")
g("M420 S1 ; bed mesh")
g("G90")
g("M83 ; relative E")
g("G1 Z5 F600")
# short prime line beside the snowman
travel((-32, 5)); g(f"G1 E{-PRIME:.2f} F60 ; prime pressure"); g("G4 S2")
draw((-32, 45))
# rings, bottom to top
double_ring(*BOT)
double_ring(*MID)
double_ring(*HEAD)
# arms: from the middle ring out to a forked hand, drawn out and back
for side in (1, -1):
    sh = (side * 8.0, 35.5); hand = (side * 21.0, 42.0)
    travel(sh); draw(hand)
    for f in ((side * 24.0, 45.0), (side * 24.5, 41.0)):
        draw(f); draw(hand)
    draw(sh)
# top hat: brim, then the crown as one closed line
hat_y = HEAD[0][1] + HEAD[1] - 0.5
travel((-8, hat_y)); draw((8, hat_y)); draw((-8, hat_y))
travel((-4.5, hat_y)); draw((-4.5, hat_y + 8)); draw((4.5, hat_y + 8)); draw((4.5, hat_y))
# eyes and buttons
for c in [(-2.2, 48), (2.2, 48), (0, 37), (0, 32), (0, 27)]:
    dot(c)
g("G1 E0.50 F120 ; release plunger pressure")
g("G91"); g("G1 Z10 F600"); g("G90")
g("G0 X0 Y211 F3000 ; present")
g("M400")
g(f"; line {dist_total:.0f} mm, ~{dist_total / (F_PRINT / 60):.0f} s drawing, plunger ~{e_total + PRIME:.2f} mm")
open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(OUT, len(out), "lines,", round(dist_total), "mm of line, ~",
      round(dist_total / (F_PRINT / 60)), "s drawing, plunger", round(e_total + PRIME, 2), "mm")

if "--png" in sys.argv:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    segs, cur = [], None
    for t in out:
        if t.startswith(("G0 X", "G1 X")):
            p = [float(w[1:]) for w in t.split() if w[0] in "XY"]
            if t.startswith("G1") and cur: segs.append((cur, p))
            cur = p
    fig, ax = plt.subplots(figsize=(5, 6))
    for (x1, y1), (x2, y2) in segs:
        ax.plot([x1, x2], [y1, y2], color="#5a3825", lw=2.2, solid_capstyle="round")
    ax.set_aspect("equal"); ax.set_title(OUT); ax.grid(alpha=.2)
    fig.savefig(OUT.replace(".gcode", ".png"), dpi=110, bbox_inches="tight")
