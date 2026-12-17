"""Check the extracted five-stage voltage sweep and the reported power."""
from pathlib import Path
import csv
from math import isclose

root = Path(__file__).resolve().parent
data = root / "pipe5-vdd"


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def events(mhz):
    # Custom WaveView uses the half-supply crossings exported at 1 fs resolution.
    states = {}
    for line in (data / f"{mhz}.vcd").read_text().splitlines():
        if line.startswith("#"):
            t = int(line[1:])
        elif line.startswith(("0p", "1p")):
            states.setdefault(t, []).append((int(line[2:]), int(line[0])))
    return states


base = [r for r in rows(root / "cycles.csv")
        if (r["stages"], r["view"], r["MHz"]) == ("5", "PEX", "4000")]
for freq in (4000, 4005):
    samples = rows(data / f"cycles{freq}.csv")
    assert len(samples) == len(base) == 196
    changes = events(freq)
    edges = [t for t, values in changes.items() if (25, 1) in values]
    pending = iter(changes.items())
    t, change = next(pending)
    bits = [0] * 27
    failures = []
    checks = []
    for index, (row, ref) in enumerate(zip(samples, base)):
        assert (row["A"], row["B"]) == (ref["A"], ref["B"])
        launch = round(float(row["launch_ns"]) * 1e6)
        read = round(float(row["check_ns"]) * 1e6)
        assert launch == edges[index + 4]
        assert read == edges[index + 10] - 1000
        for time, key, start, stop in [(launch, "A", 0, 8), (launch, "B", 8, 16),
                                      (read, "SUM", 16, 25)]:
            checks.append((time, start, stop, int(row[key])))
        result = int(row["SUM"])
        assert result >> 8 == (float(row["Cout_V"]) >= .405)
        if result != int(row["A"]) + int(row["B"]):
            failures.append((index + 1, result))
    for time, start, stop, value in sorted(checks):
        while t <= time:
            for j, new in change:
                bits[j] = new
            t, change = next(pending, (float("inf"), []))
        assert int("".join(map(str, bits[start:stop])), 2) == value
    assert failures == ([] if freq == 4000 else [(84, 437)])
    print(freq, "MHz,", len(samples), "sums checked. Errors (cycle, sum)", failures)

samples = rows(data / "supply.csv")
assert all(float(r["VDD_V"]) == .81 for r in samples)
points = [(float(r["time_s"]), float(r["I_VSUPPLY_A"])) for r in samples]
assert points[0][0] == 0 and points[-1][0] == 55e-9
end = 50e-9
charge = 0.
for (a, i), (b, j) in zip(points, points[1:]):
    if a >= end:
        break
    if b > end:
        j = i + (j - i) * (end - a) / (b - a)
        b = end
    charge += (b - a) * (i + j) / 2
power = -810 * charge / end
for mv in (810, 1100):
    result = (data / f"{mv}mV.mt0").read_text().splitlines()[-1].split()
    current, mw, temp = map(float, result[:3])
    assert temp == 25 and isclose(-mv * current, mw, abs_tol=1e-6)
    if mv == 810:
        assert isclose(power, mw, abs_tol=1e-6)
    else:
        assert round(100 * (1 - power / mw), 2) == 52.52
assert round(power, 4) == 1.9113
sweep = {int(r["VDD_mV"]): r["status"] for r in rows(data / "sweep.csv")
         if r["clock_MHz"] == "4000"}
assert [sweep[mv] for mv in (808, 809, 810)] == ["FAIL", "PASS", "PASS"]
print(f"0–50 ns average: {charge / end * 1000:.4f} mA, {power:.4f} mW, 52.52% lower.")
