# Source-data audit of Jadiya et al., EMBO J 2026

**Author:** lordmaster (mithril-logic)

Pooja Jadiya, Elena Berezhnaya, Devin W. Kolmetzky, Dhanendra Tomar, Henry M. Cohen, Shatakshi Shukla, Manfred Thomas, Salman Khaledi, Joanne F. Garbincius, Liam Kennedy, Oniel Salik, Darpan Raghav, Alycia N. Hildebrand & John W. Elrod. "Genetic ablation of neuronal mitochondrial calcium uptake impedes Alzheimer's disease progression." *The EMBO Journal*, 2026. DOI: [10.1038/s44318-026-00809-w](https://doi.org/10.1038/s44318-026-00809-w). [PMC13324160](https://pmc.ncbi.nlm.nih.gov/articles/PMC13324160/).

## Summary

The Prism source data contain sequences of identical, multi-digit values under different cell groups and doses (Fig. 5H), and under different treatments (Fig. 5H and Fig. 5I; Figs. EV5H and EV5I). These data cannot be independent measurements. The means calculated from the duplicated values are stored in the Prism statistical results and agree with the bars in the published figures. This audit describes the data and does not attribute intent to any individual.

Each of the four tables has four columns, one per cell group, and 48 rows divided into four blocks of 12 replicates: untreated (rows 0–11), dose 1 (12–23), dose 2 (24–35) and dose 3 (36–47). The ionomycin doses are 2, 5 and 10 µM; the tert-butyl hydroperoxide (TBH) doses are 10, 20 and 50 µM. All row indices are zero-based, and ranges are inclusive. Values are compared after formatting the stored numbers to seven significant digits.

## F1. Fig. 5H: values repeated across cell groups and doses

Fig. 5H measures membrane rupture with Sytox Green after ionomycin treatment.

| Block | First occurrence | Second occurrence | Identical consecutive values |
|---|---|---|---:|
| A | N2a-scr rows 12–23 (dose 1) | N2a-Mcu-shRNA rows 24–35 (dose 2) | 12 |
| B | N2a-scr rows 30–35 (dose 2) | APPswe-scr rows 12–17 (dose 1) | 6 |
| C | N2a-scr rows 38–47 (dose 3) | APPswe-scr rows 26–35 (dose 2) | 10 |
| D | APPswe-scr rows 18–22 (dose 1) | APPswe-Mcu-shRNA rows 30–34 (dose 2) | 5 |

N2a-scr rows 12–23 (dose 1) are the same 12 values as N2a-Mcu-shRNA rows 24–35 (dose 2): 1.060672, 1.305899, 1.64424, 1.78765, 1.512175, 1.737356, 1.597774, 1.351864, 1.492084, 1.510125, 1.573811, 1.668066. All 12 values are distinct from one another, and each has six or seven significant digits. Both blocks have the same mean, 1.520, in the Prism statistical results.

Restricting the comparison to rows 0–46 gives 9 values for block C (N2a-scr rows 38–46 and APPswe-scr rows 26–34). The recovered final cell shows that the match continues for one more value: N2a-scr row 47 and APPswe-scr row 35 are both 3.911181.

Independent measurements from different cell groups at different doses cannot reproduce these multi-digit sequences exactly and in the same order. These blocks are duplicated data.

![Fig. 5H duplicated blocks](figures/fig1_5h_duplicated_blocks.png)

## F2. Fig. 5H versus Fig. 5I: shared values after different treatments

Fig. 5H uses ionomycin and Fig. 5I uses TBH. The table counts identical values at the same row and in the same cell group.

| Group | Dose 1 | Dose 2 | Dose 3 | Treated rows 12–47 | Treated rows 12–46 |
|---|---:|---:|---:|---:|---:|
| N2a-scr | 0/12 | 0/12 | 12/12 | 12/36 | 11/35 |
| N2a-Mcu-shRNA | 0/12 | 0/12 | 7/12 | 7/36 | 6/35 |
| APPswe-scr | 0/12 | 0/12 | 0/12 | 0/36 | 0/35 |
| APPswe-Mcu-shRNA | 0/12 | 8/12 | 6/12 | 14/36 | 13/35 |
| Total | | | | 33/144 | 30/140 |

For N2a-scr, the entire dose-3 block is identical: rows 36–47 in Fig. 5H are the same 12 values as rows 36–47 in Fig. 5I. These treated values cannot represent independent measurements under two different treatments.

The untreated blocks (rows 0–11) are identical between the two panels in every group (12/12). This is consistent with a shared untreated control and would be benign if disclosed.

Within Fig. 5I, the pair 3.297, 3.727091 occurs three times in the APPswe-scr column, at rows 14–15, 18–19 and 43–44. The value 3.297 also occurs in N2a-Mcu-shRNA row 22.

## F3. Fig. EV5H versus Fig. EV5I: nearly identical viability data

Figs. EV5H and EV5I measure cell viability with Cell Titer Blue after ionomycin and TBH, respectively.

| Group | Dose 1 | Dose 2 | Dose 3 | Treated rows 12–47 | Treated rows 12–46 |
|---|---:|---:|---:|---:|---:|
| N2a-scr | 9/12 | 12/12 | 12/12 | 33/36 | 32/35 |
| N2a-Mcu-shRNA | 6/12 | 12/12 | 12/12 | 30/36 | 29/35 |
| APPswe-scr | 5/12 | 12/12 | 12/12 | 29/36 | 28/35 |
| APPswe-Mcu-shRNA | 10/12 | 12/12 | 12/12 | 34/36 | 33/35 |
| Total | | | | 126/144 | 122/140 |

Dose 2 and dose 3 are identical in every group, 12/12 values per block. The untreated blocks are also identical (12/12 in every group). Only dose 1 differs, and only partly.

| Group | EV5H dose 1 mean | EV5I dose 1 mean | EV5H dose 2 mean | EV5I dose 2 mean |
|---|---:|---:|---:|---:|
| N2a-scr | 56.768 | 63.458 | 34.06 | 34.06 |
| N2a-Mcu-shRNA | 64.062 | 70.178 | 57.165 | 57.165 |
| APPswe-scr | 48.619 | 55.498 | 27.627 | 27.627 |
| APPswe-Mcu-shRNA | 50.438 | 54.482 | 38.865 | 38.865 |

Within each of the two files, APPswe-scr rows 27–30 (dose 2) are the same 4 values as APPswe-Mcu-shRNA rows 36–39 (dose 3).

Two viability experiments using different agents cannot produce these identical multi-digit values at the same positions. The dose-2 and dose-3 data in Figs. EV5H and EV5I cannot be independent measurements; at most one of the two panels can reflect its stated experiment.

![Figs. EV5H and EV5I equality grid](figures/fig2_ev5h_ev5i_equality.png)

## F4. Fig. 5C: shared baseline segments in representative traces (lower impact)

Fig. 5C shows representative recordings of mitochondrial calcium uptake. The longest segment shared by each pair of traces is:

| First trace | Rows | Second trace | Rows | Identical consecutive values |
|---|---|---|---|---:|
| N2a-Scr | 313–1141 | N2a-MCUshRNA | 302–1130 | 829 |
| N2a-Scr | 302–1141 | APPswe-Scr | 310–1149 | 840 |
| N2a-Scr | 305–1141 | APPswe-MCUshRNA | 302–1138 | 837 |
| N2a-MCUshRNA | 302–1130 | APPswe-Scr | 321–1149 | 829 |
| N2a-MCUshRNA | 302–1156 | APPswe-MCUshRNA | 310–1164 | 855 |
| APPswe-Scr | 313–1149 | APPswe-MCUshRNA | 302–1138 | 837 |

A single sequence of 829 consecutive values, of which 744 are distinct, occurs in all four traces:

| Trace | Points | Common rows | Time |
|---|---:|---|---|
| N2a-Scr | 2685 | 313–1141 | 104.5–380.5 s |
| N2a-MCUshRNA | 2359 | 302–1130 | 100.8–376.8 s |
| APPswe-Scr | 2110 | 321–1149 | 107.1–383.2 s |
| APPswe-MCUshRNA | 2110 | 310–1138 | 103.5–379.5 s |

In addition, each trace repeats its own initial segment: rows 3–301 are identical to rows 302–600 (299 values).

These are shared pre-stimulus baseline segments. The traces diverge after approximately 380–400 s, when uptake differs, so this finding is of lower impact and probably does not affect the quantified uptake in Fig. 5D. The deposited recordings are nevertheless not four independent recordings throughout their length. A common baseline template used for display would explain the pattern, but the figure legend does not describe one.

![Fig. 5C shared traces](figures/fig3_5c_shared_traces.png)

## Agreement with the published figures

All 64 block means across Figs. 5H, 5I, EV5H and EV5I match the means stored in the Prism statistical results, to the precision recorded there. The bar heights in the published PDF, calibrated against the plotted y-axis ticks, also match these means:

| Published panel | Bars | Maximum absolute difference |
|---|---:|---:|
| Fig. 5H | 16 | 0.0112 |
| Fig. 5I | 16 | 0.0118 |
| Fig. EV5H | 16 | 0.1990 |
| Fig. EV5I | 16 | 0.1955 |

Differences are in fold-change units for Figs. 5H and 5I and in percentage points for Figs. EV5H and EV5I. Every difference is less than 0.1 PDF point.

## Possible explanation

A copy/paste error when building the Prism files could explain F1–F3, for example creating the TBH file from the ionomycin file and overwriting only part of it. Even then, the published panels would not show the independent measurements described in the legends. The files do not establish how the duplication occurred. The original experimental records are needed to determine the correct values.

## Checked and benign

- Figs. 5C and 5E share the beginning of their time axis: the first 1500 time values are identical. The two time columns differ later because the time axis restarts for successive recordings.
- Figs. EV5T and EV5U share an identical 12-value increasing column, consistent with a common time axis.
- Figs. 5H/5I and EV5H/EV5I share their untreated blocks, which may be common controls.
- A screen for constant ratios or constant offsets between different columns found none.
- Comparison with the 2019 source data from [PMC6715724](https://pmc.ncbi.nlm.nih.gov/articles/PMC6715724/) found many matching time-axis values, consistent with the same acquisition timing. The non-time trace columns of Figs. 5C and 5E with at least five matches have 32–48 scattered matching values each. Other matches include Y-maze percentages, which are ratios of small integers (for example 66.66667). These scattered matches are consistent with chance; no block reuse between the two papers was found.

## Coverage

The archives contain 115 Prism files: 102 binary .pzfx files and 13 Prism 10 .prism files. Numeric columns were recovered from 58 files (323 unique columns, 40,398 values). The other 57 of 115 Prism files did not yield a recognized cell layout and were not parsed or screened; most are western blot and behavioral quantifications for the expanded-view figures. The list is in results.json.

Within the five files analyzed for F1–F4, the general parser omitted the final cell of some columns. Those cells were read directly using each column's declared length. Tables above give the resulting full counts and, for F2 and F3, the counts restricted to rows 12–46.

## Prior public discussion

Checked on 30 December 2026: no coverage of these findings was found on PubPeer, Retraction Watch or X through web searches and X searches. PubPeer itself returned HTTP 403 from the system used for the check, so its comments could not be inspected directly.

## Data and checksums

See [data/MANIFEST.md](data/MANIFEST.md) and [data/SHA256SUMS](data/SHA256SUMS).

## Reproducing

Requires Python 3 and Poppler utilities (pdftocairo).

~~~bash
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py
python3 scripts/reproduce.py --figures
~~~

The script reads local source files when present and downloads any missing file from the PMC open-access dataset. Use --sources DIR to read from another directory or --download to download every file. It verifies SHA-256 checksums, recomputes the results and writes results.json. It exits with status 0 only if all 63 checks pass.

## Repository layout

- README.md: this write-up
- data/: unmodified source files, manifest and checksums
- figures/: evidence figures
- scripts/: reproduction script and dependencies
- results.json: computed results
