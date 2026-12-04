# Gate operating characteristics on synthetic data (30y, monthly top-2 of 5, 5 bp, N=3, target SR 1.0)

| skill | runs | mean excess SR | mean diff vs EW | G1_bonferroni | G2_dsr | G3_bootstrap_vs_gating | G4_placebo | G5_all_at_2x_cost | G6_lockbox_consistent | G7_pbo | EVIDENCE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 40 | 0.28 | -0.12 | 0.33 | 0.12 | 0.00 | 0.03 | 0.00 | 0.00 | nan | 0.00 |
| 0.3 | 24 | 0.57 | 0.17 | 0.79 | 0.71 | 0.00 | 0.88 | 0.00 | 0.33 | nan | 0.00 |
| 0.6 | 24 | 0.87 | 0.46 | 1.00 | 1.00 | 0.42 | 1.00 | 0.38 | 0.71 | nan | 0.33 |
| 0.9 | 24 | 1.21 | 0.80 | 1.00 | 1.00 | 1.00 | 1.00 | 0.96 | 0.75 | nan | 0.71 |

runtime 421s. Pass rate = share of runs where the gate passed (G7 n/a: no grid supplied).
