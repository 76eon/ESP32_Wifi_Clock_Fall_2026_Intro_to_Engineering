import math
import cadquery as cq
from cadquery import exporters

# ------------------------------------------------------------
# All dimensions in mm
# Must match the case script.
# ------------------------------------------------------------

CASE_L, CASE_W = 113.16, 70.76
CORNER_R = 10.0
WALL = 3.0

IN_R = CORNER_R - WALL

# ------------------------------------------------------------
# Locating lip (goes down into the case opening)
# ------------------------------------------------------------

LIP_H = 4.0
LIP_WALL = 2.0
FIT_CLEAR = 0.2        # per side, friction fit for PETG

# ------------------------------------------------------------
# Hood (tapered cap, trapezoid side profile)
# ------------------------------------------------------------
# Z = 0 is the case back rim. The hood rises from there.
# Print orientation: flat TOP face down on the bed, lip pointing
# up. No supports needed: every wall leans outward as it goes up.

HOOD_H = 24.0          # total height above the case rim
TOP_T = 2.5            # thickness of the flat top
HOOD_WALL = 3.0        # side wall thickness (measured at the top)
TAPER = 14.0           # how far each side leans in over the full height

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def rrect(l, w, r, z0, h):

    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .rect(l, w)
        .extrude(h)
        .edges("|Z")
        .fillet(r)
    )

def rr_sketch(l, w, r):

    r = max(min(r, l / 2 - 0.5, w / 2 - 0.5), 0.5)

    return cq.Sketch().rect(l, w).vertices().fillet(r)

def loft_rr(l0, w0, r0, l1, w1, r1, z0, h):

    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .placeSketch(
            rr_sketch(l0, w0, r0),
            rr_sketch(l1, w1, r1).moved(cq.Location(cq.Vector(0, 0, h)))
        )
        .loft(combine=True)
    )

# ------------------------------------------------------------
# Derived
# ------------------------------------------------------------

LIP_OUT_L = CASE_L - 2 * WALL - 2 * FIT_CLEAR
LIP_OUT_W = CASE_W - 2 * WALL - 2 * FIT_CLEAR
LIP_OUT_R = IN_R - FIT_CLEAR

LIP_IN_L = LIP_OUT_L - 2 * LIP_WALL
LIP_IN_W = LIP_OUT_W - 2 * LIP_WALL
LIP_IN_R = max(LIP_OUT_R - LIP_WALL, 1.0)

TOP_L = CASE_L - 2 * TAPER
TOP_W = CASE_W - 2 * TAPER
TOP_R = max(CORNER_R - TAPER * 0.5, 2.0)

# Inner cavity top (at Z = HOOD_H - TOP_T): follow the outer slope
CAV_H = HOOD_H - TOP_T
slope_in = TAPER * CAV_H / HOOD_H
outer_l_at = CASE_L - 2 * slope_in
outer_w_at = CASE_W - 2 * slope_in

CAV_TOP_L = outer_l_at - 2 * HOOD_WALL
CAV_TOP_W = outer_w_at - 2 * HOOD_WALL
CAV_TOP_R = max(TOP_R - HOOD_WALL * 0.5, 1.0)

# ------------------------------------------------------------
# Outer hood and lip
# ------------------------------------------------------------

hood = loft_rr(
    CASE_L, CASE_W, CORNER_R,
    TOP_L, TOP_W, TOP_R,
    0.0, HOOD_H
)

lip_solid = rrect(
    LIP_OUT_L, LIP_OUT_W, LIP_OUT_R, -LIP_H, LIP_H + 0.1
)

backplate = hood.union(lip_solid)

# ------------------------------------------------------------
# Hollow interior (opens straight into the case)
# ------------------------------------------------------------

cavity_lip = rrect(
    LIP_IN_L, LIP_IN_W, LIP_IN_R, -LIP_H - 0.5, LIP_H + 0.5 + 0.1
)

cavity_hood = loft_rr(
    LIP_IN_L, LIP_IN_W, LIP_IN_R,
    CAV_TOP_L, CAV_TOP_W, CAV_TOP_R,
    0.0, CAV_H
)

backplate = backplate.cut(cavity_lip).cut(cavity_hood)

# ------------------------------------------------------------
# Fit report
# ------------------------------------------------------------

print("---- backplate fit report (mm) ----")

print(
    f"lip: {LIP_OUT_L:.2f} x {LIP_OUT_W:.2f}, "
    f"{FIT_CLEAR:.2f} clearance per side, ring {LIP_WALL:.1f} thick"
)

print(
    f"hood: {CASE_L:.1f} x {CASE_W:.1f} at base, "
    f"{TOP_L:.1f} x {TOP_W:.1f} at top, {HOOD_H:.1f} tall"
)

clear = CAV_H

print(
    f"wire room above the case rim: {clear:.1f} "
    f"{'OK (20 mm needed)' if clear >= 20.0 else 'SHORT OF 20 mm'}"
)

print(
    f"inner cavity at top: {CAV_TOP_L:.1f} x {CAV_TOP_W:.1f}"
)

print(
    f"top thickness: {TOP_T:.1f}, side wall at top: {HOOD_WALL:.1f}"
)

# ------------------------------------------------------------
# Export STL
# ------------------------------------------------------------

exporters.export(backplate, "case_backplate.stl")

print("Exported case_backplate.stl")

# ------------------------------------------------------------
# Viewer
# ------------------------------------------------------------

if "show" not in globals():
    from ocp_vscode import show

show(backplate)