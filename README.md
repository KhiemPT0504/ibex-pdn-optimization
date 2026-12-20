# Ibex physical design on Nangate45

This study compares six routed implementations of the Ibex RISC-V core using OpenROAD and KLayout. It examines the trade-off between power delivery, timing and electrical constraints on a fixed die.

[Read the four-page report](Ibex_PDN_Final.pdf) · [Measured values](data/metrics.csv) · [Changes from Base](data/deltas.csv)

## Results

Antfix reduced worst VDD drop from 3.78 to 2.03 mV (46.3%) and improved setup slack from −22.38 to +31.06 ps. Area increased by 0.35%. The supply voltage was 1.10 V.

![Worst rail drops in millivolts](figures/rails.png)

Optimized achieved 1.87 mV but retained three maximum capacitance violations. Capfix and Antfix both cleared the electrical limits and reported positive setup slack. Antfix has the most complete verification evidence available here. The small difference in rail drop does not establish a meaningful advantage over Capfix.

![Setup slack and maximum capacitance violations](figures/closure.png)

## Physical layout

| All M4 / M7 wires | Long VDD / VSS straps |
| --- | --- |
| ![M4 and M7](figures/routing.png) | ![Power straps](figures/power.png) |

The left view colors M4 blue and M7 orange. The right view shows VDD in red and VSS in blue, restricted to supply-connected rectangles at least 200 µm long. Rebuild with python3 scripts/layout.py /path/to/6_final.gds using Matplotlib and klayout 0.30.12.

## Scope and reproducibility

data/original.csv and checks.txt preserve the initial extraction. data/metrics.csv includes the six setup and hold worst slack pairs transcribed from the supplied 6_report.json terminal output (ns × 1000). Run the following in the repository root with Python 3 and Matplotlib to regenerate charts, deltas and the PDF for this dataset. The report text describes this specific run and is static.

```sh
python3 scripts/report.py
```

To collect fresh measurements from an existing OpenROAD workspace, run the optional standard-library extractor with the directory containing base, wide, dense, optimized, capfix and antfix.

```sh
python3 scripts/ibex_pdn.py /lab/02_PDN
```

The extractor writes a timestamped folder under Portfolio. It expects results, logs and reports in each variant under nangate45/ibex/<variant>. DEF files enable M4/M7 stripe drawings. Original DEF, ODB, GDS, raw logs and RTL are outside this analysis package.

## Verification limits

The Antfix terminal captures show zero setup and hold violations, zero routing and KLayout DRC counts, zero antenna net and pin violations, and a passing output LEC test. These observations are transcribed in the report. KLayout 0.30.0 matched all 79 circuits with an adapted external deck. See page 3 for assumptions. No foundry signoff claim. All six hold slacks are positive. Antfix achieved +86.181 ps. The min_first_path_ps field is a separate diagnostic.

## Recheck using existing Antfix files

Place the validated tapcheck.lylvs from the original verification workspace in /lab/02_PDN/antfix/lvs/. Run bash verification/recheck.sh in the original Docker setup with /lab/02_PDN/antfix mounted. The script checks the exact input hashes and writes into a fresh directory. The adapted external FreePDK45 deck derives from the uploaded file. See verification/changes.diff and https://github.com/laurentc2/FreePDK45_for_KLayout for provenance. The local test used KLayout 0.30.0. The match was also reproduced in Docker with KLayout 0.30.12 (41 s per LVS timer).

For an independent check, run python3 verification/check_taps.py /path/to/6_final.gds with the klayout 0.30.12 Python package. The trace uses the tap geometry and distinct labeled M7 VDD/VSS nets, independent of the deck's explicit well connections. It cannot validate the fabrication process. Match and mismatch logs are included with working-directory prefixes abbreviated. The negative test changes only the first input of X_14554_ in a disposable reference copy. The input files remain in the original project.
