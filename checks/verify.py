"""Check sampled words, operand alignment and read times. Run with Python 3.10+."""
import csv
from collections import defaultdict
from pathlib import Path

runs = defaultdict(list)
with Path(__file__).with_name("cycles.csv").open() as stream:
    for row in csv.DictReader(stream):
        runs[int(row["stages"]), row["view"], int(row["MHz"])].append(row)

if not __debug__:
    raise RuntimeError("Run without -O so checks are enabled.")
# Table III and Appendix A. Each tuple gives wrong words, wrong bits, first error.
passing = (0, 0, None)
targets = {
    (2, "schematic", 4000): passing, (5, "schematic", 4000): passing,
    (2, "PEX", 4000): (38, 50, 7), (5, "PEX", 4000): passing,
    (2, "schematic", 12343): passing, (2, "schematic", 12344): (1, 1, 147),
    (5, "schematic", 19504): passing, (5, "schematic", 19505): (1, 1, 97),
    (2, "PEX", 3075): passing, (2, "PEX", 3076): (1, 1, 99),
    (5, "PEX", 5498): passing, (5, "PEX", 5499): (1, 1, 158),
}
assert runs.keys() == targets.keys()
reference = runs[2, "schematic", 4000]
for (depth, view, mhz), rows in sorted(runs.items()):
    assert len(rows) == 196
    errors = []
    bit_counts = [0] * 9
    for cycle, (r, ref) in enumerate(zip(rows, reference), 1):
        assert int(r["cycle"]) == cycle
        assert (r["A"], r["B"]) == (ref["A"], ref["B"])
        # Compare against the measured following edge wherever it is recorded.
        if cycle + depth < len(rows):
            edge = float(rows[cycle + depth]["launch_ns"])
            assert abs(edge - float(r["read_ns"]) - 0.001) < 0.000002, (mhz,cycle)
        # Also verify the nominal schedule for every row, including pipeline drain.
        # Allow 0.05 ps for printed timestamps and clock crossing interpolation.
        nominal = float(r["launch_ns"]) + (depth + 1)*1000/mhz - 0.001
        assert abs(float(r["read_ns"]) - nominal) < 0.00005, (mhz, cycle)
        diff = (int(r["A"]) + int(r["B"])) ^ int(r["SUM"])
        wrong_bits = [i for i in range(9) if diff & (1 << i)]
        for i in wrong_bits:
            bit_counts[i] += 1
        # Check the two-stage transition in Appendix A and the same inputs at 4 GHz.
        if (depth, view, cycle) == (2, "PEX", 99):
            assert wrong_bits == {3075: [], 3076: [6], 4000: [4, 5, 6]}[mhz]
        if diff:
            errors.append((cycle, diff.bit_count()))
    if (depth, view, mhz) == (2, "PEX", 4000):
        assert bit_counts[::-1] == [6, 5, 8, 7, 11, 5, 8, 0, 0]  # From carry-out to bit 0.
    outcome = len(errors), sum(n for _, n in errors), errors[0][0] if errors else None
    assert outcome == targets[depth, view, mhz], (depth, view, mhz, outcome)
    print(depth, view, mhz, "MHz | wrong sums", len(errors),
          "| wrong bits", sum(n for _, n in errors),
          "| first error", errors[0][0] if errors else "-")
    if mhz == 4000:
        for t in (5,11,16,19,23,28,33,36,42,49):
            sample = next(r for r in reversed(rows) if float(r["launch_ns"]) < t)
            print(" ", t, "ns", *(sample[k] for k in ("A","B","read_ns","SUM")))
