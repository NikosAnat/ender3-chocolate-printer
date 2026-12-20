"""Flat chocolate snowflake (one layer) for the LuckyBot on the Ender-3 V2 Neo.

Kept under ~80 s of drawing, because the flow drops after ~2 min.
One continuous line: a small hexagon at the centre, then each of the 6 arms is
drawn out and back (with two V-branches), so every arm line is doubled.
E is NEGATIVE (plunger down) and relative (M83): send as-is, no InvertExtrusion.
Usage: python make_snowflake.py [out.gcode] [diameter_mm] [flow] [speed_mm_s] [z_extra] [cx] [cy] [--png]
"""
import math, sys

a = [x for x in sys.argv if x != "--png"]
OUT = a[1] if len(a) > 1 else "snowflake.gcode"
D = float(a[2]) if len(a) > 2 else 50.0
FLOW = float(a[3]) if len(a) > 3 else 6.0
F_PRINT = int(float(a[4]) * 60) if len(a) > 4 else 600
Z_EXTRA = float(a[5]) if len(a) > 5 else -0.7
CX = float(a[6]) if len(a) > 6 else 110.0
CY = float(a[7]) if len(a) > 7 else 105.0
LAYER, W = 0.5, 0.84
Z_PRINT = LAYER + Z_EXTRA
PLUNGER_AREA = math.pi * 10.5 ** 2
E_PER_MM = FLOW * W * LAYER / PLUNGER_AREA
PRIME, F_TRAVEL = 1.5, 3000

R = D / 2                    # arm tip radius
HEX = 0.30 * R               # centre hexagon radius (arms start on its corners)
BR = [(0.55 * R, 0.30 * R), (0.78 * R, 0.20 * R)]  # (distance along arm, branch length)
BRANCH_ANGLE = math.radians(55)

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
def polar(r, ang): return (r * math.cos(ang), r * math.sin(ang))

g(f"; chocolate snowflake D={D} mm, flow {FLOW}, speed {F_PRINT/60:.0f}, z_extra {Z_EXTRA}, E NEGATIVE = plunger down")
g("M302 P1 ; cold extrusion allowed")
g("M92 E750 ; LuckyBot E-steps")
g("M107")
g("G28")
g("M420 S1 ; bed mesh")
g("G90")
g("M83 ; relative E")
g("G1 Z5 F600")
# short prime line beside the snowflake
travel((-R - 10, -R * 0.8)); g(f"G1 Z{Z_PRINT:.2f} F300")
g(f"G1 E{-PRIME:.2f} F60 ; prime pressure"); g("G4 S2")
draw((-R - 10, R * 0.8))
g(f"G1 Z{Z_PRINT + 1:.2f} F600")
# centre hexagon, then the arms from its corners
angles = [math.radians(90 + 60 * k) for k in range(6)]
travel(polar(HEX, angles[0])); g(f"G1 Z{Z_PRINT:.2f} F300")
for ang in angles[1:] + angles[:1]:
    draw(polar(HEX, ang))
for ang in angles:
    draw(polar(HEX, ang))                       # walk the hexagon to this corner
    for dist, blen in BR:
        base = polar(dist, ang)
        draw(base)
        for side in (1, -1):
            tip = polar(blen, ang + side * BRANCH_ANGLE)
            draw((base[0] + tip[0], base[1] + tip[1])); draw(base)
    draw(polar(R, ang))                         # arm tip
    draw(polar(HEX, ang))                       # back to the hexagon (doubles the arm)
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
    fig, ax = plt.subplots(figsize=(5, 5))
    for (x1, y1), (x2, y2) in segs:
        ax.plot([x1, x2], [y1, y2], color="#5a3825", lw=2.2, solid_capstyle="round")
    ax.set_aspect("equal"); ax.set_title(OUT); ax.grid(alpha=.2)
    fig.savefig(OUT.replace(".gcode", ".png"), dpi=110, bbox_inches="tight")
