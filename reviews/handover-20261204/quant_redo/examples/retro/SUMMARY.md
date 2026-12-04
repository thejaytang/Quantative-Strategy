# Retro replay summary (sorted by DSR)

> **作者自审（Author self-review）：** 本文件由写作者本人产出并自行检查，没有独立第三方审查；其中任何结果的状态一律为 PENDING。


| trial | 评估工具输出（非策略状态） | excess SR | vs EW [CI] | vs SPY [CI] | DSR(N) | placebo pct | 2× cost SR | breakeven bps | lockbox SR (yrs) | failed gates |
|---|---|---|---|---|---|---|---|---|---|---|
| RETRO-1016-full | NO_EVIDENCE | 0.964 | 0.200 [-0.072, 0.456] | 0.198 [-0.274, 0.640] | 0.611 (3143) | 100 | 0.940 | 104 | 1.548 (1.7) | G1_bonferroni, G2_dsr, G3_bootstrap_vs_gating, G5_all_at_2x_cost |
| RETRO-924-full | NO_EVIDENCE | 0.777 | 0.121 [-0.273, 0.535] | -0.007 [-0.531, 0.489] | 0.361 (3143) | 99 | 0.753 | 47 | 1.785 (1.3) | G1_bonferroni, G2_dsr, G3_bootstrap_vs_gating, G5_all_at_2x_cost |
| RETRO-1130-full | NO_EVIDENCE | 0.743 | 0.214 [0.058, 0.375] | -0.071 [-0.426, 0.261] | 0.219 (3143) | 98 | 0.724 | 71 | 1.699 (2.5) | G1_bonferroni, G2_dsr, G3_bootstrap_vs_gating, G5_all_at_2x_cost |

Family Reality Check / SPA (each vs own pool EW, 2012-01-03–2025-12-31): RC p=0.056, SPA_c p=0.115, best=924 (3.40%/yr mean active return)
