# RETRO-1130 · trial RETRO-1130-full · **NO_EVIDENCE** （评估工具输出，非策略状态；策略状态只有 PENDING/INVALID）

> **暂缓说明：** prereg 文件因署名问题暂缓，tracker/相关测试需放回后运行；文中引用的 prereg 文件暂未随包。文中所列哈希原样保留、未改动。

> **作者自审（Author self-review）：** 本文件由写作者本人产出并自行检查，没有独立第三方审查；其中任何结果的状态一律为 PENDING。


- window 2012-01-03 → 2025-12-31 (14.0y); lockbox opened (contaminated/retro); segments design 7.0y, validation 4.5y, lockbox 2.5y
- prereg sha256 `146f6d1974ba8fee…`, snapshot `b427cb168837a98d…`, ledger N=3143 (family 1), cross-trial Var(SR)=—
- flag: lockbox 2.5y < 10.8y needed for target Sharpe 0.5: a pass would not have been possible to confirm either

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

excess Sharpe 0.743 (block-bootstrap 95% CI 0.203…1.277), raw Sharpe 0.861, CAGR 0.112, vol 0.134, MDD -0.264, skew -0.61, kurt 11.8

z (non-normal adj) 2.73 vs Bonferroni z* 4.16 at N=3143; one-sided p 3.16e-03; Holm keep; BH q 1.000; DSR 0.219 (SR0 0.955, var from null 1/(T-1)); DSR at N=1/68/540/3140: 0.997/0.648/0.385/0.219

## Layers 2–3 — paired circular block bootstrap of excess-Sharpe difference

| vs | diff | 95% CI | p (H0: ≤0) |
|---|---|---|---|
| EW@1x | 0.214 | [0.058, 0.375] | 0.004 |
| SPY@1x | -0.071 | [-0.426, 0.261] | 0.661 |
| SPY60_IEF40@1x | -0.087 | [-0.449, 0.269] | 0.694 |
| SPY_VOLMATCH@1x | -0.073 | [-0.428, 0.259] | 0.664 |
| InvVol22@1x | 0.012 | [-0.073, 0.095] | 0.375 |
| EW@2x | 0.198 | [0.041, 0.359] | 0.009 |
| SPY@2x | -0.091 | [-0.446, 0.241] | 0.700 |
| SPY60_IEF40@2x | -0.105 | [-0.468, 0.251] | 0.728 |

## Layer 4 — random placebo

- 1x cost: strategy at the **97.5th** percentile of 1000 dirichlet placebos (placebo median 0.475, 95th 0.706)
- 2x cost: strategy at the **97.4th** percentile of 1000 dirichlet placebos (placebo median 0.459, 95th 0.689)

## Cost tiers (excess Sharpe)

| bps_per_side | strategy | EW | SPY | SPY60_IEF40 | SPY_VOLMATCH | InvVol22 | strategy_minus_EW |
|---|---|---|---|---|---|---|---|
| 0.000 | 0.763 | 0.533 | 0.815 | 0.832 | 0.816 | 0.748 | 0.230 |
| 5.000 | 0.743 | 0.529 | 0.815 | 0.830 | 0.816 | 0.731 | 0.214 |
| 10.000 | 0.724 | 0.526 | 0.814 | 0.829 | 0.815 | 0.715 | 0.198 |
| 20.000 | 0.684 | 0.519 | 0.814 | 0.826 | 0.814 | 0.681 | 0.165 |

turnover 5.24×/yr; breakeven cost vs EW 70.6 bps/side

## Segments (excess Sharpe, 1× cost)

| segment | years | strategy | EW | SPY | SPY60_IEF40 | SPY_VOLMATCH | InvVol22 |
|---|---|---|---|---|---|---|---|
| design | 6.984 | 0.298 | 0.041 | 0.942 | 1.095 | 0.942 | 0.315 |
| validation | 4.492 | 0.819 | 0.664 | 0.700 | 0.663 | 0.702 | 0.798 |
| lockbox | 2.492 | 1.699 | 1.459 | 0.949 | 0.832 | 0.948 | 1.615 |
| post_publication | 2.492 | 1.699 | 1.459 | 0.949 | 0.832 | 0.948 | 1.615 |

## Power

target Sharpe 0.5: lockbox needs 10.8y (24.7y at 80% power), has 2.5y; full sample at N=3143 would need 69.2y.
