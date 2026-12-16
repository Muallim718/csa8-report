# A Pipelined Synchronous 8-Bit Carry-Select Adder in FreePDK45

Muallim Cekic and Jefferson Panora · ESE 555 · Stony Brook University

[Read the report](https://muallim718.github.io/csa8-report/) · [Open the PDF](https://muallim718.github.io/csa8-report/report.pdf)

The paper compares two-stage and five-stage register placement. Pages 2 and 3 pair each schematic with its register table. Pages 4 and 5 show the transistor and transmission-gate circuits. Page 6 covers the assigned input pattern, decimal results and schematic power. Page 7 compares schematic and post-layout timing and presents the conclusions. Both diagrams use transmission-gate full adders and rising-edge TSPC registers with active-high asynchronous reset.

## Update measurements

Edit [measurements.tex](report/measurements.tex) to replace the `[X]` fields. Use GHz for frequency and mW for average power at 4 GHz over 0–50 ns. Keep the ten assigned time marks. Enter the unsigned decimal inputs and visible sum at each assigned time. Record the expected sum, then the read time, schematic sum and post-layout sum for each pipeline. Use the second rising edge after capture for two stages and the fifth for five. Read each output after settling and before the next edge. Preserve the ninth result bit. Enter delays in ps from the same path, supply, corner and load. The two diagrams and register tables show the launch and capture banks for each interval.

## Publish changes

Each push to `main` rebuilds the diagrams and PDF and publishes the result to the same Pages address. The [build history](https://github.com/Muallim718/csa8-report/actions) shows whether the change went live. A contributor without write access can submit a pull request. The report contains no simulation waveforms.

## Build locally

Run `make` from this directory with GNU Make, Python 3, ReportLab and pdfLaTeX installed. The workflow lists the TeX Live packages. The output is `site/report.pdf`. The source for the two-stage drawing is [art.py](report/art.py), and the five-stage drawing is [pipe5.tex](report/pipe5.tex).
