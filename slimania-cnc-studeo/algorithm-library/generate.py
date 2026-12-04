import math
from pathlib import Path

try:
    import ezdxf
except ImportError:
    print("Missing package: ezdxf. Run run.bat again to install it.")
    raise SystemExit(1)

OUTPUT = Path(__file__).resolve().parent / "output"
TAU = 2.0 * math.pi


def add_closed_polyline(msp, points, layer="ORNAMENT"):
    msp.add_lwpolyline(points, close=True, dxfattribs={"layer": layer})


def regular_polygon(cx, cy, radius, sides, rotation=0.0):
    return [
        (
            cx + radius * math.cos(rotation + TAU * i / sides),
            cy + radius * math.sin(rotation + TAU * i / sides),
        )
        for i in range(sides)
    ]


def star_polygon(cx, cy, outer_radius, inner_ratio, points, rotation=0.0):
    coords = []
    for i in range(points * 2):
        radius = outer_radius if i % 2 == 0 else outer_radius * inner_ratio
        angle = rotation + math.pi * i / points
        coords.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return coords


def add_rosette(msp, cx, cy, radius, points):
    # Concentric geometric construction: outer star, inner star, and polygon rings.
    add_closed_polyline(msp, star_polygon(cx, cy, radius, 0.48, points, math.pi / 2))
    add_closed_polyline(msp, regular_polygon(cx, cy, radius * 0.69, points, math.pi / points))
    add_closed_polyline(msp, star_polygon(cx, cy, radius * 0.48, 0.52, points, math.pi / 2))
    add_closed_polyline(msp, regular_polygon(cx, cy, radius * 0.25, points, math.pi / points))

    # Radial construction lines between the inner and outer rings.
    for i in range(points * 2):
        angle = math.pi / 2 + math.pi * i / points
        r1, r2 = radius * 0.48, radius * 0.69
        p1 = (cx + r1 * math.cos(angle), cy + r1 * math.sin(angle))
        p2 = (cx + r2 * math.cos(angle), cy + r2 * math.sin(angle))
        msp.add_line(p1, p2, dxfattribs={"layer": "ORNAMENT"})


def make_design(width, height, points, margin, filename):
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()

    doc.layers.new("ORNAMENT", dxfattribs={"color": 7})
    doc.layers.new("BORDER", dxfattribs={"color": 8})

    # Panel boundary is placed on a separate layer for easy selection in Aspire.
    add_closed_polyline(
        msp,
        [(0, 0), (width, 0), (width, height), (0, height)],
        layer="BORDER",
    )

    cx, cy = width / 2.0, height / 2.0
    usable_radius = min(width, height) / 2.0 - margin
    if usable_radius <= 0:
        raise ValueError("Margin is too large for this panel.")

    add_rosette(msp, cx, cy, usable_radius, points)

    # Four corner medallions, scaled to fit inside the panel.
    corner_radius = usable_radius * 0.19
    offset_x = width * 0.22
    offset_y = height * 0.22
    for dx in (-offset_x, offset_x):
        for dy in (-offset_y, offset_y):
            add_rosette(msp, cx + dx, cy + dy, corner_radius, points)

    OUTPUT.mkdir(exist_ok=True)
    path = OUTPUT / filename
    doc.saveas(path)
    return path


def ask_number(prompt, default):
    raw = input(f"{prompt} [{default}]: ").strip()
    return float(raw) if raw else float(default)


def main():
    print("\nAYOUB CNC — SLIMANIA ALGORITHM GENERATOR")
    print("----------------------------------------")
    print("1) 8-fold rosette")
    print("2) 10-fold rosette")
    print("3) 12-fold rosette")
    choice = input("Choose pattern (1-3) [1]: ").strip() or "1"
    points = {"1": 8, "2": 10, "3": 12}.get(choice)
    if points is None:
        print("Invalid choice.")
        return

    width = ask_number("Panel width in mm", 1000)
    height = ask_number("Panel height in mm", 2000)
    margin = ask_number("Safety margin in mm", 35)
    if width <= 0 or height <= 0 or margin < 0:
        print("Dimensions must be positive and margin cannot be negative.")
        return

    filename = f"slimania_{points}fold_{int(width)}x{int(height)}mm.dxf"
    try:
        result = make_design(width, height, points, margin, filename)
    except Exception as exc:
        print(f"Could not generate DXF: {exc}")
        return

    print(f"\nDXF created: {result}")
    print("Open it in Aspire, check dimensions, then simulate toolpaths before cutting.")


if __name__ == "__main__":
    main()
