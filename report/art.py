"""Draw the two register placements at their final printed size, in points."""
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
WIDTH = 512
INK, TRACE = "#101010", "#B4101C"
BANK = 23


def start(count, height):
    global canvas, H
    H = height
    canvas = Canvas(str(ROOT / f"pipe{count}.pdf"), pagesize=(WIDTH, H))
    canvas.setTitle(f"{count}-stage carry-select datapath")
    canvas.setLineCap(0)


def wire(*points, color=INK, width=.62):
    canvas.setStrokeColor(HexColor(color))
    canvas.setLineWidth(width)
    path = canvas.beginPath()
    path.moveTo(points[0], H - points[1])
    for x, y in zip(points[2::2], points[3::2]):
        path.lineTo(x, H - y)
    canvas.drawPath(path)


def cross(x, end, y, color=INK):
    """A gap at each crossing distinguishes it from a branch."""
    pad = 1 if end > x else -1
    if abs(x - end) > 2:
        wire(x + pad, y, end - pad, y, color="#FFFFFF", width=2.9)
    wire(x, y, end, y, color=color, width=1.28 if color == TRACE else .62)


def dot(x, y, color=INK, radius=1.0):
    canvas.setFillColor(HexColor(color))
    canvas.circle(x, H - y, radius, stroke=0, fill=1)


def box(x, y, width, height, color=INK):
    canvas.setLineWidth(1.35 if color == TRACE else .8)
    canvas.setStrokeColor(HexColor(color))
    canvas.rect(x, H - y - height, width, height)


def label(x, y, name, size=9.3, bold=False, color=INK):
    font = "Helvetica-Bold" if bold else "Helvetica"
    main, _, sub = name.partition("_")
    parts = [(main, size, 0), (sub, size * .74, size * .22)]
    x -= sum(stringWidth(t, font, s) for t, s, d in parts) / 2
    for t, s, d in parts:
        if t:
            canvas.setFillColor(HexColor(color))
            canvas.setFont(font, s)
            canvas.drawString(x, H - y - size * .31 - d, t)
            x += stringWidth(t, font, s)


def bank(y, name):
    box(9, y, 494, BANK)
    label(47, y + BANK / 2, name, 10.3, True)
    for dy, left, right in [(6.1, "CLK", "VCC"), (16.9, "RST", "VSS")]:
        wire(0, y + dy, 9, y + dy)
        wire(503, y + dy, WIDTH, y + dy)
        label(21, y + dy, left, 8)
        label(492, y + dy, right, 8)


def pin(x, y, name, top, color=INK):
    dot(x, y, color)
    label(x, y + (5.6 if top else -6.1), name, 8.6 if ":" in name else 9.1, color == TRACE, color)


def external(y, top):
    names = (["C_in"] + [f"{p}_{i}" for p in "BA" for i in range(8)]
             if top else [f"S_{i}" for i in range(8)] + ["C_out"])
    for i, name in enumerate(names):
        x = 69 + i * (25 if top else 50)
        pin(x, y, name, top)
        end = y + (-5 if top else 5)
        wire(x, y, x, end)
        dot(x, end, radius=.85)


def bypass(x, src, dest, name):
    pin(x, src, name, False)
    wire(x, src, x, dest)
    pin(x, dest, name, True)


def common_inputs(src, dest, pairs):
    for i, (x, other) in enumerate(pairs):
        y = src + 4 + 5 * i
        wire(other, y, other, dest)
        dot(other, dest)
    for i, (x, other) in enumerate(pairs):
        y = src + 4 + 5 * i
        cross(x, other, y)
        dot(x, y, radius=1.4)


CENTERS = [224, 282, 340, 398, 456]


def selectors(y, dest, select_x, select_y, traced=False):
    """All four upper sum bits and the carry use the same registered or direct C4."""
    height = 32 if traced else 17
    mid = y + (20 if traced else 8.5)
    rail = y - 6
    color = TRACE if traced else INK
    wire(select_x, select_y, select_x, rail, color=color, width=1.4 if traced else .62)
    taps = [x - 28 for x in CENTERS]
    cross(taps[2], taps[-1], rail)
    cross(select_x, taps[2], rail, color)
    for i, (x, tap) in enumerate(zip(CENTERS, taps)):
        hot = traced and i == 2
        path = TRACE if hot else INK
        box(x - 22, y, 44, height, path)
        label(x, mid, "MUX", 9.7, True, path)
        if i < 4:
            dot(tap, rail, color if i <= 2 else INK, 1.4)
        wire(tap, rail, tap, mid, x - 22, mid, color=path, width=1.4 if hot else .62)
        dot(x - 22, mid, path)
        dot(x, y + height, path)
        wire(x, y + height, x, dest, color=path, width=1.4 if hot else .62)
        pin(x, dest, f"S_{4+i}" if i < 4 else "C_out", True, path)


def five_stage():
    pitch = BANK + 14 + 17 + 8
    banks = [6 + i * pitch + (7 if i else 0) for i in range(6)]
    start(5, banks[-1] + BANK + 6)
    for y, name in zip(banks, ["R_in", "R_1", "R_2", "R_3", "R_4", "R_out"]):
        bank(y, name)
    external(banks[0], True)
    external(banks[-1] + BANK, False)
    # Each column has one arithmetic operation and passes on its earlier sums.
    lanes = [(146, [68, 83, 98]), (284, [212, 230, 248]), (398, [326, 344, 362])]
    for stage in range(4):
        src = banks[stage] + BANK
        dest = banks[stage + 1]
        fy = src + (14 if stage else 21)
        for col, (cx, saved) in enumerate(lanes):
            bit = stage if col == 0 else stage + 4
            branch = "" if col == 0 else f",{col - 1}"
            hot = stage == 2 and col == 1
            path = TRACE if hot else INK
            for j in range(stage):
                bypass(saved[j], src, dest, f"S_{j if not col else j + 4}{branch}")
            box(cx - 27, fy, 54, 17, path)
            label(cx, fy + 8.5, f"FA_{bit}{branch}", 10.5, True, path)
            if col != 2:
                for x, sig in [(cx - 18, "A"), (cx, "B")]:
                    pin(x, src, f"{sig}_{bit}", False)
                    wire(x, src, x, fy)
                    dot(x, fy)
            x = cx + 18
            if stage == 0 and col:
                label(x, fy - 7, str(col - 1), 9)
                wire(x, fy - 3, x, fy)
            else:
                pin(x, src, "C_in" if not bit else f"C_{bit}{branch}", False, path)
                wire(x, src, x, fy, color=path, width=1.4 if hot else .62)
            dot(x, fy, path)
            for x, name, color in [(cx - 18, f"S_{bit}{branch}", path),
                                   (cx + 18, f"C_{bit + 1}{branch}", INK)]:
                dot(x, fy + 17, color)
                wire(x, fy + 17, x, dest, color=color, width=1.4 if color == TRACE else .62)
                pin(x, dest, name, True, color)
        for first, positions in [(1, [68, 83, 98, 113, 181, 196]),
                                 (5, [216, 235, 435, 449, 463, 477])]:
            for i in range(2 * stage, 6):
                bypass(positions[i], src, dest, f"{'AB'[i % 2]}_{first + i // 2}")
        common_inputs(src, fy, [(284, 398), (266, 380)])
        if stage == 2:
            wire(302, src+1, 302, fy-1, color="#FFFFFF", width=3.7)
            wire(302, src, 302, fy, color=TRACE, width=1.4)

    src, dest = banks[4] + BANK, banks[5]
    my = src + 14
    for i, x in enumerate([68, 83, 98, 128]):
        bypass(x, src, dest, f"S_{i}")
    for i, center in enumerate(CENTERS):
        for j in range(2):
            x = center - 10 + j * 20
            pin(x, src, f"S_{4+i},{j}" if i < 4 else f"C_8,{j}", False)
            wire(x, src, x, my)
            dot(x, my)
    pin(164, src, "C_4", False)
    selectors(my, dest, 164, src)
    canvas.showPage()
    canvas.save()


def two_stage():
    mid, out = 127, 326
    start(2, out + BANK + 6)
    for y, name in [(6, "R_in"), (mid, "R_mid"), (out, "R_out")]:
        bank(y, name)
    external(6, True)
    external(out + BANK, False)
    upper = {}
    for stage, src in enumerate([6 + BANK, mid + BANK]):
        fy = src + 37
        bottom = fy + 40
        shared = []
        for col, x in enumerate([97, 236, 374]):
            bit = 2 * stage + (4 if col else 0)
            branch = "" if not col else f",{col - 1}"
            hot = stage == 1 and col == 0
            path = TRACE if hot else INK
            # The first full adder in each pair drives the second directly.
            for j in range(2):
                left = x + 60 * j
                box(left, fy, 42, 40, path)
                label(left+21, fy+20, f"FA_{bit+j}{branch}", 10.5, True, path)
                inputs = [left+10, left+32] if j else [left+7, left+20]
                for px, sig in zip(inputs, "AB"):
                    if col != 2:
                        pin(px, src, f"{sig}_{bit+j}", False)
                        wire(px, src, px, fy)
                    if col == 1:
                        shared.append((px, px + 138))
                    dot(px, fy)
                    label(px, fy+6, sig, 8.4)
                if not j:
                    px = left + 34
                    name = "C_in" if not bit else f"C_{bit}{branch}"
                    if stage == 0 and col:
                        label(px, fy - 8, str(col - 1))
                        wire(px, fy - 3.5, px, fy)
                    else:
                        pin(px, src, name, False, path)
                        wire(px, src, px, fy, color=path, width=1.4 if hot else .62)
                    dot(px, fy, path)
                    label(px, fy+6, "C_in", 8, color=path)
                px = left + 10
                label(px, bottom-6, "S", 8.5)
                dot(px, bottom)
                name = f"S_{bit+j}{branch}"
                if not stage or not col:
                    dest = out if stage else mid
                    wire(px, bottom, px, dest)
                    pin(px, dest, name, True)
                else:
                    upper[name] = (px, bottom)
            wire(x+42, fy+20, x+60, fy+20, color=path, width=1.4 if hot else .62)
            label(x+51, fy+12, f"C_{bit+1}{branch}", 8.3, hot, path)
            px = x + 91
            dot(px, bottom, path)
            label(px, bottom-6, "C_out", 8.1, color=path)
            if not stage:
                wire(px, bottom, px, mid)
                pin(px, mid, f"C_{bit+2}{branch}", True)
            elif col:
                upper[f"C_8{branch}"] = (px, bottom)
        common_inputs(src, fy, list(reversed(shared)))

    # Four two-bit buses carry the unprocessed operand bits across stage one.
    for x, name in [(67,"A_[3:2]"), (88,"B_[3:2]"), (206,"A_[7:6]"), (227,"B_[7:6]")]:
        bypass(x, 6+BANK, mid, name)
        wire(x-3, 80, x+3, 74)
        label(x+4.5, 71, "2", 8)
    for x, i in [(68, 0), (84, 1)]:
        bypass(x, mid + BANK, out, f"S_{i}")
    for col, x in enumerate([207, 345]):
        for j in range(2):
            name = f"S_{4+j},{col}"
            pin(x+18*j, mid+BANK, name, False)
            upper[name] = (x+18*j, mid+BANK)

    # Show the five logical selectors separately so the bit-6 path is explicit.
    my = 278
    paths = []
    for i, center in enumerate(CENTERS):
        for j in range(2):
            name = f"S_{4+i},{j}" if i < 4 else f"C_8,{j}"
            x, y = upper[name]
            port = center - 10 + 20*j
            pin(port, my, name, True)
            paths.append((x, y, 231 + (i*2+j)*3.9, port))
    for x, y, level, port in paths:
        wire(x, y, x, level)
        wire(port, level, port, my)
    for x, y, level, port in paths:
        cross(x, port, level)

    # C4 is the shared select. Only the route to the bit-6 selector uses a heavier line.
    label(178, 247, "C_4", 9.7, True, TRACE)
    selectors(my, out, 188, bottom, traced=True)
    canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    two_stage()
    five_stage()
