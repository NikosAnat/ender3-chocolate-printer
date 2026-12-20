"""Generate a simple 2D chocolate disc for the LuckyBot on the Ender-3 V2 Neo.

E is written NEGATIVE (plunger down) and relative (M83), so this file is sent
as-is (Pronterface / SD card); it does NOT go through InvertExtrusion.
Usage: python make_disc.py [diameter_mm] [out.gcode] [z_extra_mm] [flow_mult] [prime_mm] [speed_mm_s] [flow_end] [cx] [cy]
"""
import math, sys

D = float(sys.argv[1]) if len(sys.argv) > 1 else 40.0
OUT = sys.argv[2] if len(sys.argv) > 2 else f"disc_{int(D)}mm.gcode"
CX = float(sys.argv[8]) if len(sys.argv) > 8 else 110.0  # disc centre, default bed centre
CY = float(sys.argv[9]) if len(sys.argv) > 9 else 105.0  # (usable Y 0..211)
Z_EXTRA = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0  # raise needle if it scrapes
LAYER = 0.5                      # first-layer height (manual: frame 0.5)
Z_PRINT = LAYER + Z_EXTRA
W = 0.84                         # line width = needle
PLUNGER_AREA = math.pi * 10.5 ** 2   # Ø21 tube
FLOW = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0   # flow multiplier
PRIME = float(sys.argv[5]) if len(sys.argv) > 5 else 0.3  # plunger mm before skirt
FLOW_END = float(sys.argv[7]) if len(sys.argv) > 7 else FLOW  # flow at spiral centre (ramp)
E_BASE = W * LAYER / PLUNGER_AREA
E_PER_MM = FLOW * E_BASE  # plunger mm per mm of line (updated along the spiral)
F_PRINT = int(float(sys.argv[6]) * 60) if len(sys.argv) > 6 else 900  # mm/s arg, default 15
F_TRAVEL = 3000
SEG = 1.0                        # mm per arc segment

out, e_total = [], 0.0
def g(s): out.append(s)
def move_to(x, y, f=F_PRINT, extrude=True, last=[None]):
    global e_total
    if extrude and last[0]:
        d = math.dist(last[0], (x, y)); e = d * E_PER_MM; e_total += e
        g(f"G1 X{x:.3f} Y{y:.3f} E{-e:.5f} F{f}")
    else:
        g(f"G0 X{x:.3f} Y{y:.3f} F{f}")
    last[0] = (x, y)
def circle(r):
    n = max(16, int(2 * math.pi * r / SEG))
    for i in range(1, n + 1):
        a = 2 * math.pi * i / n
        move_to(CX + r * math.cos(a), CY + r * math.sin(a))

R = D / 2 - W / 2
g(f"; chocolate disc D={D} mm, layer {LAYER}, z_extra {Z_EXTRA}, flow {FLOW}, prime {PRIME}, flow_end {FLOW_END}, speed {F_PRINT/60:.0f}, width {W}, E NEGATIVE = plunger down")
g("M302 P1 ; cold extrusion allowed")
g("M92 E750 ; LuckyBot E-steps")
g("M107")
g("G28")
g("M420 S1 ; bed mesh")
g("G90")
g("M83 ; relative E")
g("G1 Z5 F600")
# skirt ring, 6 mm outside the disc: builds pressure before the real print
rs = R + 6
move_to(CX + rs, CY, F_TRAVEL, extrude=False)
g(f"G1 Z{Z_PRINT:.2f} F300")
g(f"G1 E{-PRIME:.2f} F60 ; prime pressure")
g("G4 S2")
circle(rs); circle(rs)
g(f"G1 Z{Z_PRINT + 1:.2f} F600")
move_to(CX + R, CY, F_TRAVEL, extrude=False)
g(f"G1 Z{Z_PRINT:.2f} F300")
# outer wall then an inward Archimedean spiral (one continuous line, no stops)
circle(R)
a, r = 0.0, R
while r > W / 2:
    E_PER_MM = (FLOW + (FLOW_END - FLOW) * (1 - r / R)) * E_BASE
    da = SEG / max(r, 1.0)
    a += da; r -= W * da / (2 * math.pi)
    move_to(CX + r * math.cos(a), CY + r * math.sin(a))
g("G1 E0.50 F120 ; release plunger pressure")
g("G91")
g("G1 Z10 F600")
g("G90")
g("G0 X0 Y211 F3000 ; present")
g("M400")
g(f"; plunger travel ~{e_total:.2f} mm = ~{e_total * PLUNGER_AREA / 1000:.2f} ml")
open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(OUT, len(out), "lines, plunger", round(e_total, 2), "mm,",
      round(e_total * PLUNGER_AREA / 1000, 2), "ml")
