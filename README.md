# A Pipelined Synchronous 8-Bit Carry-Select Adder in FreePDK45

Muallim Cekic and Jefferson Panora · ESE 555 · Stony Brook University

[Read the report](https://muallim718.github.io/csa8-report/) · [Open the PDF](https://muallim718.github.io/csa8-report/ESE555FinalReport.pdf)

The report compares two- and five-stage implementations of the same 8-bit carry-select adder at 1.1 V and 25 °C. The extracted five-stage adder also passed at 0.81 V and 4 GHz, reducing average power from 4.0257 to 1.9113 mW (52.52%).

- Pages 2–3 show the post-layout critical paths in red.
- Page 4 shows the flip-flop, full adder and multiplexer.
- Pages 5–8 compare decimal inputs and sums for all ten assigned times in Cadence ViVA and Synopsys Custom WaveView.
- [Page 9](https://muallim718.github.io/csa8-report/ESE555FinalReport.pdf#page=9) shows the two original post-layout critical paths at 1.1 V in Section III-C.
- [Page 10](https://muallim718.github.io/csa8-report/ESE555FinalReport.pdf#page=10) shows the 0.81 V supply and digital signals over 55 ns, followed by the 0–50 ns source current. Each strip opens its original WaveView capture.
- Page 11 compares frequency, average power and errors across the 196 additions.
- Appendix A (page 12) compares the two layouts at the same scale and gives their dimensions and areas.

For Figs. 17 and 18, the 0.55 V crossings of the saved HSPICE node voltages were converted to digital events in VCD files and displayed in Synopsys Custom WaveView. The frequencies in each caption link to the [original captures](report/waves). The gold circles mark the signal transitions used to measure each delay. The scale above each waveform gives the intervals in picoseconds, while the WaveView axis gives simulation time in nanoseconds.

## Measurements

[Measurement values](report/measurements.tex) and [cycle records](checks/cycles.csv) cover 196 additions. The power window is 0–50 ns. The 1.1 V runs use a 0.55 V decision threshold, 25 ps input transitions and 5 fF per output. Table III rounds the highest passing frequencies in the original sweep to 0.01 GHz. The 3.08 and 5.50 GHz estimates correspond to passing trials at 3.075 and 5.498 GHz. The original sweep used a 1 ps print step and automatic internal steps.

[Time-step checks](checks/step-check.csv) contain the completed repeats of the original adjacent points with a 0.25 ps print step and a 1 ps DELMAX setting. The two-stage schematic at 12.344 GHz and two-stage extracted circuit at 3.076 GHz passed on repeat. The five-stage schematic at 19.504 GHz failed on cycle 97. These checks demonstrate sensitivity near the limits. No complete pair of five-stage extracted repeats was available.

## Five-stage post-layout voltage sweep

At 0.81 V the digital threshold was 0.405 V. The [4.000 GHz](report/waves/v081-4000.png) and [4.005 GHz](report/waves/v081-4005.png) captures show the same input pair, 35 + 146. At 4.005 GHz, cycle 84 produced 437 instead of 181. Both reruns recorded VCC. The 4 GHz run covers 55 ns, including 5 ns after the input window. The faster run covers the same 196 checks with clock-scaled inputs.

Run **python checks/verify_vdd.py** to check both decimal result files against the digital events and independently integrate the [source current](checks/pipe5-vdd/supply.csv) through 50 ns. The [initial sweep](checks/pipe5-vdd/sweep.csv) includes tests stopped after a mismatch. The checked and errors columns cover only the saved portion of those runs. The full rerun at 4.005 GHz had one error. At 4 GHz, 0.809 V passed and 0.808 V failed. The report uses 0.81 V as the nominal operating point.

## Reproduce the arithmetic checks

Run **python checks/verify.py** with Python 3.10 or later. The script checks the 12 run identities, 196 operand pairs per run, pipeline read times, wrong words, wrong bits and first failing cycles against the reported results. The [cycle records](checks/cycles.csv) contain sampled data. Repeating the analog simulations or integrating supply current requires the original simulator files.

Run **python checks/verify_timing.py** to reproduce the receiver setup and hold limits from [120 timing measurements](checks/timing.csv). Times are in ps. The measured Q range covers 575–610 ps and the pre-capture value is at 330 ps. Each receiver keeps its own clock network and output load. Setup and hold are separate one-sided sweeps with 25 ps data transitions and a 10% clock-to-Q delay criterion.

[Waveform exports](report/waves) for the assigned times use s for schematic or p for post-layout, followed by stage count and time in ns. Each critical-path capture uses the prefix `limit` followed by the frequency in MHz.

## Publish changes

Each push to `main` rebuilds the diagrams and PDF and publishes the result to the same Pages address. The [build history](https://github.com/Muallim718/csa8-report/actions) shows whether the change went live. A contributor without write access can submit a pull request.

## Build locally

Run `make` from this directory with GNU Make, Python 3, ReportLab and pdfLaTeX installed. The workflow lists the TeX Live packages. The output is `site/ESE555FinalReport.pdf`. [art.py](report/art.py) draws both pipelines at their final page width.
