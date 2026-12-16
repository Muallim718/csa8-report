# A Pipelined Synchronous 8-Bit Carry-Select Adder in FreePDK45

Muallim Cekic and Jefferson Panora · ESE 555 · Stony Brook University

[Read the report](https://muallim718.github.io/csa8-report/) · [Open the PDF](https://muallim718.github.io/csa8-report/report.pdf)

The report compares two- and five-stage implementations of the same 8-bit carry-select adder at 1.1 V and 25 °C.

- Pages 2–3 show the post-layout limiting paths in red.
- Pages 4–5 show the flip-flop, full adder and multiplexer.
- Pages 6–9 compare decimal inputs and sums for all ten assigned times in Cadence ViVA and Synopsys Custom WaveView.
- Page 10 compares frequency, average power and errors across the 196 additions.
- Appendices A–C document the samples, power integration and frequency sweeps. Appendices D–F trace individual post-layout transitions. Appendix G compares the layouts. Appendix H gives setup, hold and clock-to-Q measurements at the receiving registers.

## Measurements

[Measurement values](report/measurements.tex) and [appendix tables](report/evidence.tex) correspond to 196 additions. The power window is 0–50 ns. Frequency limits use a 0.55 V decision threshold, 25 ps input transitions and 5 fF per output. Table V rounds the highest passing frequencies in Appendix C to 0.01 GHz. The 3.08 and 5.50 GHz estimates correspond to passing trials at 3.075 and 5.498 GHz. The original sweep used a 1 ps print step and automatic internal steps.

[Time-step checks](checks/step-check.csv) contain the completed repeats of the original adjacent points with a 0.25 ps print step and a 1 ps DELMAX setting. The two-stage schematic at 12.344 GHz and two-stage extracted circuit at 3.076 GHz passed on repeat. The five-stage schematic at 19.504 GHz failed on cycle 97. These checks demonstrate sensitivity near the limits. No complete pair of five-stage extracted repeats was available.

## Reproduce the arithmetic checks

Run **python checks/verify.py** with Python 3.10 or later. The script checks the 12 run identities, 196 operand pairs per run, pipeline read times, wrong words, wrong bits and first failing cycles against the reported results. The [cycle records](checks/cycles.csv) contain sampled data. Repeating the analog simulations or integrating supply current requires the original simulator files.

Run **python checks/verify_timing.py** to reproduce the eight rows of Appendix H1 from [120 timing measurements](checks/timing.csv). Times are in ps. The measured Q range covers 575–610 ps and the pre-capture value is at 330 ps. Each receiver keeps its own clock network and output load. Setup and hold are separate one-sided sweeps with 25 ps data transitions and a 10% clock-to-Q delay criterion.

[Original waveform exports](report/waves) use s for schematic, p for post-layout, then stage count and assignment time in ns.

## Publish changes

Each push to `main` rebuilds the diagrams and PDF and publishes the result to the same Pages address. The [build history](https://github.com/Muallim718/csa8-report/actions) shows whether the change went live. A contributor without write access can submit a pull request.

## Build locally

Run `make` from this directory with GNU Make, Python 3, ReportLab and pdfLaTeX installed. The workflow lists the TeX Live packages. The output is `site/report.pdf`. The source for the two-stage drawing is [art.py](report/art.py), and the five-stage drawing is [pipe5.tex](report/pipe5.tex).
