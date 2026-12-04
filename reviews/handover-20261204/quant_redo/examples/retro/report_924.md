# RETRO-924 · trial RETRO-924-full · **NO_EVIDENCE** （评估工具输出，非策略状态；策略状态只有 PENDING/INVALID）

> **暂缓说明：** prereg 文件因署名问题暂缓，tracker/相关测试需放回后运行；文中引用的 prereg 文件暂未随包。文中所列哈希原样保留、未改动。

> **作者自审（Author self-review）：** 本文件由写作者本人产出并自行检查，没有独立第三方审查；其中任何结果的状态一律为 PENDING。


- window 2009-01-02 → 2025-12-31 (17.0y); lockbox opened (contaminated/retro); segments design 10.0y, validation 5.7y, lockbox 1.3y
- prereg sha256 `b23bfc7bdd3c6021…`, snapshot `b427cb168837a98d…`, ledger N=3143 (family 1), cross-trial Var(SR)=—
- flag: lockbox 1.3y < 10.8y needed for target Sharpe 0.5: a pass would not have been possible to confirm either

## Gates

| gate | result |
|---|---|
| G1_bonferroni | FAIL |
| G2_dsr | FAIL |
| G3_bootstrap_vs_gating | FAIL |
| G4_placebo | PASS |
| G5_all_at_2x_cost | FAIL |
| G6_lockbox_consistent | PASS |
| G7_pbo | n/a |

## Layer 1 — cash (excess Sharpe, 1× cost)

excess Sharpe 0.777 (block-bootstrap 95% CI 0.347…1.240), raw Sharpe 0.911, CAGR 0.087, vol 0.097, MDD -0.164, skew -0.95, kurt 10.8

z (non-normal adj) 3.12 vs Bonferroni z* 4.16 at N=3143; one-sided p 9.01e-04; Holm keep; BH q 1.000; DSR 0.361 (SR0 0.866, var from null 1/(T-1)); DSR at N=1/68/540/3140: 0.999/0.785/0.549/0.361

## Layers 2–3 — paired circular block bootstrap of excess-Sharpe difference

| vs | diff | 95% CI | p (H0: ≤0) |
|---|---|---|---|
| EW@1x | 0.121 | [-0.273, 0.535] | 0.275 |
| SPY@1x | -0.007 | [-0.531, 0.489] | 0.515 |
| SPY60_IEF40@1x | -0.073 | [-0.580, 0.434] | 0.615 |
| SPY_VOLMATCH@1x | -0.006 | [-0.529, 0.494] | 0.511 |
| InvVol60@1x | 0.782 | [0.187, 1.345] | 0.004 |
| EW@2x | 0.100 | [-0.295, 0.515] | 0.307 |
| SPY@2x | -0.032 | [-0.555, 0.466] | 0.551 |
| SPY60_IEF40@2x | -0.096 | [-0.604, 0.410] | 0.646 |

## Layer 4 — random placebo

- 1x cost: strategy at the **98.9th** percentile of 1000 dirichlet placebos (placebo median 0.571, 95th 0.723)
- 2x cost: strategy at the **99.1th** percentile of 1000 dirichlet placebos (placebo median 0.541, 95th 0.692)

## Cost tiers (excess Sharpe)

| bps_per_side | strategy | EW | SPY | SPY60_IEF40 | SPY_VOLMATCH | InvVol60 | strategy_minus_EW |
|---|---|---|---|---|---|---|---|
| 0.000 | 0.802 | 0.659 | 0.785 | 0.852 | 0.784 | 0.008 | 0.142 |
| 7.000 | 0.777 | 0.656 | 0.785 | 0.851 | 0.783 | -0.005 | 0.121 |
| 14.000 | 0.753 | 0.652 | 0.784 | 0.849 | 0.782 | -0.018 | 0.100 |
| 28.000 | 0.703 | 0.645 | 0.784 | 0.845 | 0.780 | -0.043 | 0.058 |

turnover 3.39×/yr; breakeven cost vs EW 47.0 bps/side

## Segments (excess Sharpe, 1× cost)

| segment | years | strategy | EW | SPY | SPY60_IEF40 | SPY_VOLMATCH | InvVol60 |
|---|---|---|---|---|---|---|---|
| design | 9.984 | 0.658 | 0.532 | 0.809 | 0.994 | 0.804 | -0.039 |
| validation | 5.659 | 0.696 | 0.746 | 0.779 | 0.731 | 0.785 | 0.340 |
| lockbox | 1.325 | 1.785 | 1.115 | 0.683 | 0.600 | 0.666 | -0.426 |
| post_publication | 1.325 | 1.785 | 1.115 | 0.683 | 0.600 | 0.666 | -0.426 |

## Power

target Sharpe 0.5: lockbox needs 10.8y (24.7y at 80% power), has 1.3y; full sample at N=3143 would need 69.2y.
