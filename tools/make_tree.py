"""Flat chocolate Christmas tree (one layer) for the LuckyBot on the Ender-3 V2 Neo.

Short on purpose: the flow drops after ~2 min, so the whole tree is drawn in
about a minute. Outline traced twice, then a horizontal zigzag fill inside.
E is NEGATIVE (plunger down) and relative (M83): send as-is, no InvertExtrusion.
Usage: python make_tree.py [out.gcode] [height_mm] [flow] [speed_mm_s] [fill_gap_mm] [z_extra] [cx] [cy]
"""
import math, sys

a = sys.argv
OUT = a[1] if len(a) > 1 else "tree.gcode"
H = float(a[2]) if len(a) > 2 else 56.0
FLOW = float(a[3]) if len(a) > 3 else 6.0
F_PRINT = int(float(a[4]) * 60) if len(a) > 4 else 480
GAP = float(a[5]) if len(a) > 5 else 2.5
Z_EXTRA = float(a[6]) if len(a) > 6 else -0.7     # same height as the 12-18 discs
CX = float(a[7]) if len(a) > 7 else 110.0
CY = float(a[8]) if len(a) > 8 else 80.0          # trunk base; tree grows toward +Y
LAYER, W = 0.5, 0.84
Z_PRINT = LAYER + Z_EXTRA
PLUNGER_AREA = math.pi * 10.5 ** 2
E_PER_MM = FLOW * W * LAYER / PLUNGER_AREA
PRIME = 1.5
F_TRAVEL = 3000

s = H / 56.0
half = [(4, 0), (4, 6), (23, 6), (9, 22), (18, 22), (6, 38), (13, 38), (0, 56)]
half = [(x * s, y * s) for x, y in half]
poly = [(-x, y) for x, y in half] + [(x, y) for x, y in reversed(half[:-1])]

def span(y):
    """x interval of the tree at height y (tree is a single interval per row)."""
    xs = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if y1 == y2: continue
        if min(y1, y2) <= y < max(y1, y2):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return min(xs), max(xs)

out, e_total, dist_total, last = [], 0.0, 0.0, [None]
def g(t): out.append(t)
def P(p): return CX + p[0], CY + p[1]
def travel(p):
    x, y = P(p); g(f"G0 X{x:.3f} Y{y:.3f} F{F_TRAVEL}"); last[0] = (x, y)
def draw(p):
    global e_total, dist_total
    x, y = P(p); d = math.dist(last[0], (x, y)); e = d * E_PER_MM
    e_total += e; dist_total += d
    g(f"G1 X{x:.3f} Y{y:.3f} E{-e:.5f} F{F_PRINT}"); last[0] = (x, y)

g(f"; chocolate tree H={H} mm, flow {FLOW}, speed {F_PRINT/60:.0f}, fill gap {GAP}, z_extra {Z_EXTRA}, E NEGATIVE = plunger down")
g("M302 P1 ; cold extrusion allowed")
g("M92 E750 ; LuckyBot E-steps")
g("M107")
g("G28")
g("M420 S1 ; bed mesh")
g("G90")
g("M83 ; relative E")
g("G1 Z5 F600")
# short prime line beside the tree to build pressure
travel((-35 * s, 0)); g(f"G1 Z{Z_PRINT:.2f} F300")
g(f"G1 E{-PRIME:.2f} F60 ; prime pressure"); g("G4 S2")
draw((-35 * s, 40 * s))
g(f"G1 Z{Z_PRINT + 1:.2f} F600")
# outline twice, starting at the trunk bottom-left
travel(poly[0]); g(f"G1 Z{Z_PRINT:.2f} F300")
for _ in range(2):
    for p in poly[1:] + poly[:1]:
        draw(p)
# zigzag fill, inset by one line width from the outline
y, side, pts = 6 * s + 1.5, 0, []  # skip the trunk
while y < H - 3 * GAP:
    l, r = span(y)
    l, r = l + W, r - W
    if r - l > W:
        pts += [(l, y), (r, y)] if side == 0 else [(r, y), (l, y)]
        side ^= 1
    y += GAP
g(f"G1 Z{Z_PRINT + 1:.2f} F600"); travel(pts[0]); g(f"G1 Z{Z_PRINT:.2f} F300")
for p in pts[1:]:
    draw(p)
g("G1 E0.50 F120 ; release plunger pressure")
g("G91"); g("G1 Z10 F600"); g("G90")
g("G0 X0 Y211 F3000 ; present")
g("M400")
g(f"; line {dist_total:.0f} mm, ~{dist_total / (F_PRINT / 60):.0f} s drawing, plunger ~{e_total + PRIME:.2f} mm")
open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(OUT, len(out), "lines,", round(dist_total), "mm of line, ~",
      round(dist_total / (F_PRINT / 60)), "s drawing, plunger", round(e_total + PRIME, 2), "mm")

if "--png" in a:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    xs, ys, segs, cur = [], [], [], None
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
