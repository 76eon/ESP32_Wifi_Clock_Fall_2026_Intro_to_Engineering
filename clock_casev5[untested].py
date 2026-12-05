import math
import cadquery as cq
from cadquery import exporters

# ------------------------------------------------------------
# All dimensions in mm
# ------------------------------------------------------------

# Enlarged case to clear plate corners

CASE_L, CASE_W, CASE_D = 113.16, 70.76, 27.95

# Slightly smaller corner radius for more usable interior space

CORNER_R = 10.0

WALL = 3.0
 
# ------------------------------------------------------------
# OLED
# ------------------------------------------------------------

OLED_X, OLED_Y = 0.0, 0.0

POCKET_W, POCKET_H, POCKET_D = 32.0, 32.0, 4.0

FLOOR_T = 4.0

# OLED cable slot for the Dupont connector
# SLOT_W runs along X, SLOT_H runs along Y

SLOT_W = 12.0
SLOT_H = 4.2

SLOT_DY = 10.0

FRONT_T = POCKET_D + FLOOR_T

# SSD1306 mounting pattern

OLED_HOLE_X = 23.5
OLED_HOLE_Y = 23.5

OLED_STANDOFF_D = 8.0
OLED_STANDOFF_H = 4.0

# Blind screw pilot holes (open on the pocket side, closed on the
# inside face). Sized for M2 self-tapping screws into PETG.
# Depth must stay below FLOOR_T so the hole never breaks through.

OLED_PILOT_D = 1.8
OLED_PILOT_DEPTH = 3.0

# ------------------------------------------------------------
# Datum
# ------------------------------------------------------------
# PCB_T and PCB_GAP are kept ONLY because they define the Z_FRONT
# datum below. Removing them would shift every Z coordinate.

PCB_T = 1.6
PCB_GAP = 3.0

# ------------------------------------------------------------
# ESP32 DevKit V1 (mounted directly to the enclosure floor)
# ------------------------------------------------------------
# Board frame: 28 mm wide x 55 mm long, USB connector on a short end.
# Board hole spacing: ESP_HOLE_X = 23.0 across the width,
#                     ESP_HOLE_Y = 50.0 along the length.
# Orientation in the case: board LENGTH runs along case X, with the
# USB end against the LEFT (-X) wall. So the 50 mm spacing is laid
# out along case X and the 23 mm spacing along case Y.

ESP_BOARD_L = 55.0
ESP_BOARD_W = 28.0

ESP_HOLE_X = 23.0
ESP_HOLE_Y = 50.0

ESP_BOSS_D = 7.0
ESP_BOSS_H = 5.0
ESP_PILOT_D = 2.7
ESP_PILOT_DEPTH = 6.0

ESP_PCB_T = 1.6        # ESP32 PCB thickness
ESP_CONN_H = 3.0       # USB connector height above PCB top
ESP_STACK_H = 5.0      # tallest part above PCB top (for depth report)

# Gap from the board's USB end to the inner left wall.
ESP_EDGE_GAP = 0.8

# Vertical position of the board centre line (lower-left placement).
# Kept at -14.0 so the upper bosses and the board edge stay well
# clear of the OLED pin slot / Dupont connector.
ESP_Y = -14.0

# Minimum clearance wanted between any ESP32 boss and the OLED
# cable slot, for the Dupont housing and its wire bend.
ESP_SLOT_CLEAR = 6.0

# ------------------------------------------------------------
# USB opening in LEFT wall
# ------------------------------------------------------------

USB_W = 14.0           # along Y
USB_H = 8.0            # along Z

# ------------------------------------------------------------
# Derived
# ------------------------------------------------------------

Z_FRONT = -(PCB_T + PCB_GAP + FRONT_T)

Z_INNER = Z_FRONT + FRONT_T

Z_BACK = Z_FRONT + CASE_D

# Interior half extents / radius

IN_HX = CASE_L / 2 - WALL
IN_HY = CASE_W / 2 - WALL
IN_R = CORNER_R - WALL

# ESP32 placement

ESP_LEFT_X = -IN_HX + ESP_EDGE_GAP                       # board USB end
ESP_X = ESP_LEFT_X + ESP_BOARD_L / 2                     # board / hole-pattern centre

ESP_HOLES = [
    (
        ESP_X + sx * ESP_HOLE_Y / 2,
        ESP_Y + sy * ESP_HOLE_X / 2
    )
    for sx in (-1, 1)
    for sy in (-1, 1)
]

# Top face of the ESP32 PCB, and USB centre height

Z_ESP_PCB_BOTTOM = Z_INNER + ESP_BOSS_H
Z_ESP_PCB_TOP = Z_ESP_PCB_BOTTOM + ESP_PCB_T
USB_Z = Z_ESP_PCB_TOP + ESP_CONN_H / 2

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

def box(cx, cy, z0, sx, sy, sz):

    return (
        cq.Workplane("XY")
        .box(
            sx,
            sy,
            sz,
            centered=(True, True, False)
        )
        .translate((cx, cy, z0))
    )

def cyl(x, y, z0, d, h):

    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center(x, y)
        .circle(d / 2)
        .extrude(h)
    )

# ------------------------------------------------------------
# Case shell
# ------------------------------------------------------------

shell = rrect(
    CASE_L,
    CASE_W,
    CORNER_R,
    Z_FRONT,
    CASE_D
).cut(
    rrect(
        CASE_L - 2 * WALL,
        CASE_W - 2 * WALL,
        CORNER_R - WALL,
        Z_INNER,
        CASE_D - FRONT_T + 1
    )
)

# ------------------------------------------------------------
# USB opening through LEFT wall (aligned with ESP32 USB connector)
# ------------------------------------------------------------

shell = shell.cut(
    box(
        -CASE_L / 2 + WALL / 2,
        ESP_Y,
        USB_Z - USB_H / 2,
        WALL + 2.0,
        USB_W,
        USB_H
    )
)

# ------------------------------------------------------------
# OLED pocket
# ------------------------------------------------------------

shell = shell.cut(
    box(
        OLED_X,
        OLED_Y,
        Z_FRONT - 1,
        POCKET_W,
        POCKET_H,
        POCKET_D + 1
    )
)

shell = shell.cut(
    box(
        OLED_X,
        OLED_Y + SLOT_DY,
        Z_FRONT - 1,
        SLOT_W,
        SLOT_H,
        FRONT_T + 2
    )
)

# ------------------------------------------------------------
# SSD1306 mounting posts (blind screw pilot holes)
# ------------------------------------------------------------

for sx in (-1, 1):
    for sy in (-1, 1):

        px = OLED_X + sx * OLED_HOLE_X / 2
        py = OLED_Y + sy * OLED_HOLE_Y / 2

        shell = shell.union(
            cyl(
                px,
                py,
                Z_FRONT + POCKET_D,
                OLED_STANDOFF_D,
                OLED_STANDOFF_H
            )
        )

        # Blind pilot: starts at the pocket floor and stops short of
        # the inside face, so nothing shows through on the back.
        shell = shell.cut(
            cyl(
                px,
                py,
                Z_FRONT + POCKET_D - 0.1,
                OLED_PILOT_D,
                OLED_PILOT_DEPTH + 0.1
            )
        )

# ------------------------------------------------------------
# ESP32 DevKit V1 mounting bosses
# ------------------------------------------------------------

for x, y in ESP_HOLES:

    shell = shell.union(
        cyl(
            x,
            y,
            Z_INNER - 0.1,
            ESP_BOSS_D,
            ESP_BOSS_H + 0.1
        )
    )

for x, y in ESP_HOLES:

    shell = shell.cut(
        cyl(
            x,
            y,
            Z_INNER + ESP_BOSS_H - ESP_PILOT_DEPTH,
            ESP_PILOT_D,
            ESP_PILOT_DEPTH + 0.1
        )
    )

# ------------------------------------------------------------
# Fit report
# ------------------------------------------------------------

def margin(px, py, hx, hy, r):

    qx = abs(px) - (hx - r)
    qy = abs(py) - (hy - r)

    sdf = (
        math.hypot(max(qx, 0), max(qy, 0))
        + min(max(qx, qy), 0)
        - r
    )

    return -sdf

def rect_gap(px, py, cx, cy, hx, hy):

    dx = max(abs(px - cx) - hx, 0)
    dy = max(abs(py - cy) - hy, 0)

    return math.hypot(dx, dy)

print("---- fit report (mm) ----")

web = FLOOR_T - OLED_PILOT_DEPTH

print(
    f"OLED pilot holes: blind, {OLED_PILOT_DEPTH:.1f} deep, "
    f"{web:+.2f} solid left on inside face "
    f"{'OK' if web >= 0.8 else 'TOO THIN'}"
)

print(
    f"OLED cable slot: {SLOT_W:.2f} x {SLOT_H:.2f}"
)

# Gap between the cable slot and the OLED standoffs
oled_post_gap = min(
    rect_gap(
        OLED_X + sx * OLED_HOLE_X / 2,
        OLED_Y + sy * OLED_HOLE_Y / 2,
        OLED_X,
        OLED_Y + SLOT_DY,
        SLOT_W / 2,
        SLOT_H / 2
    ) - OLED_STANDOFF_D / 2
    for sx in (-1, 1)
    for sy in (-1, 1)
)

print(
    f"OLED cable slot to OLED standoffs: {oled_post_gap:+.2f} "
    f"{'OK' if oled_post_gap >= 0 else 'OVERLAP'}"
)

esp_wall = min(
    margin(x, y, IN_HX, IN_HY, IN_R) - ESP_BOSS_D / 2
    for x, y in ESP_HOLES
)

print(
    f"ESP bosses to wall (min): {esp_wall:+.2f} "
    f"(slightly negative = fused into wall, intended)"
)

board_m = min(
    margin(
        ESP_X + sx * ESP_BOARD_L / 2,
        ESP_Y + sy * ESP_BOARD_W / 2,
        IN_HX,
        IN_HY,
        IN_R
    )
    for sx in (-1, 1)
    for sy in (-1, 1)
)

print(
    f"ESP32 board corners to wall: {board_m:+.2f} "
    f"{'OK' if board_m >= 0 else 'POKES INTO WALL'}"
)

esp_slot = min(
    rect_gap(
        ex,
        ey,
        OLED_X,
        OLED_Y + SLOT_DY,
        SLOT_W / 2,
        SLOT_H / 2
    ) - ESP_BOSS_D / 2
    for ex, ey in ESP_HOLES
)

print(
    f"ESP bosses to OLED cable slot: {esp_slot:+.2f} "
    f"{'OK' if esp_slot >= ESP_SLOT_CLEAR else 'TOO CLOSE FOR DUPONTS'}"
)

board_slot = (OLED_Y + SLOT_DY - SLOT_H / 2) - (ESP_Y + ESP_BOARD_W / 2)

print(
    f"ESP32 board edge to OLED cable slot: {board_slot:+.2f}"
)

print(
    f"ESP32 USB end to inner left wall: {ESP_EDGE_GAP:.2f}, "
    f"USB centre Z={USB_Z:.2f}, Y={ESP_Y:.2f}"
)

need = Z_ESP_PCB_TOP + ESP_STACK_H

print(
    f"depth: ESP32 top at Z={need:.2f}, "
    f"case back edge at Z={Z_BACK:.2f}, "
    f"left over {Z_BACK - need:+.2f}"
)

# ------------------------------------------------------------
# Export STL
# ------------------------------------------------------------



# ------------------------------------------------------------
# Viewer
# ------------------------------------------------------------

if "show" not in globals():
    from ocp_vscode import show

show(shell)