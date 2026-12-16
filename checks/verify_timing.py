"""Recompute the one-sided setup and hold boundaries from the receiver sweeps."""
import csv
from collections import defaultdict
from pathlib import Path


def verify_timing():
    tables = defaultdict(list)
    with Path(__file__).with_name("timing.csv").open() as src:
        for row in csv.DictReader(src):
            tables[row["stages"], row["view"], row["D_pulse"]].append(row)

    # Each tuple gives reference tCQ, setup and hold in ps.
    expected = {
        ("2", "schematic", "010"): (15.95, 0.00, -4.00),
        ("2", "schematic", "101"): (20.21, 11.00, 9.00),
        ("2", "PEX", "010"): (32.61, -2.51, -19.47),
        ("2", "PEX", "101"): (49.68, 32.51, 14.46),
        ("5", "schematic", "010"): (12.55, 0.00, -4.00),
        ("5", "schematic", "101"): (16.61, 11.00, 9.00),
        ("5", "PEX", "010"): (33.72, -3.20, -15.77),
        ("5", "PEX", "101"): (53.68, 29.80, 15.18),
    }
    assert tables.keys() == expected.keys()
    for key, rows in tables.items():
        assert len(rows) == 15
        ref, = (r for r in rows if r["test"] == "reference")
        base = float(ref["Q_cross_ps"]) - float(ref["local_CLK_ps"])
        rises = key[2] == "010"
        points = {"setup": [], "hold": []}
        for r in rows:
            clk = float(r["local_CLK_ps"])
            delay = float(r["Q_cross_ps"] or 0) - clk
            assert (float(r["Q_pre_V"]) < 0.55) == rises
            stable = float(r["Q_min_V"]) >= 0.55 if rises else float(r["Q_max_V"]) < 0.55
            accept = stable and 0 < delay <= 1.1 * base
            assert accept == bool(int(r["pass"]))
            enter, leave = float(r["D_in_ps"]), float(r["D_return_ps"])
            if r["test"] == "reference":
                assert accept and (enter, leave) == (287.5, 487.5)
                continue
            if r["test"] == "setup":
                assert leave == 487.5
                offset = clk - enter
            else:
                assert enter == 287.5
                offset = leave - clk
            points[r["test"]].append((offset, accept))
        values = [base]
        for kind in ("setup", "hold"):
            assert len(points[kind]) == 7
            low = max(t for t, passed in points[kind] if not passed)
            high = min(t for t, passed in points[kind] if passed)
            assert 0.99 < high - low < 1.01
            values.append(high)
        result = tuple(round(v, 2) for v in values)
        assert result == expected[key], (key, result)
        print(*key, "reference, setup, hold (ps)", *result)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so checks are enabled.")
    verify_timing()
