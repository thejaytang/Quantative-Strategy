# RETRO-1016 · trial RETRO-1016-full · **NO_EVIDENCE** （评估工具输出，非策略状态；策略状态只有 PENDING/INVALID）

> **暂缓说明：** prereg 文件因署名问题暂缓，tracker/相关测试需放回后运行；文中引用的 prereg 文件暂未随包。文中所列哈希原样保留、未改动。

> **作者自审（Author self-review）：** 本文件由写作者本人产出并自行检查，没有独立第三方审查；其中任何结果的状态一律为 PENDING。


- window 2010-01-04 → 2025-12-31 (16.0y); lockbox opened (contaminated/retro); segments design 8.0y, validation 6.3y, lockbox 1.7y
- prereg sha256 `fda725be9bb7c1b8…`, snapshot `b427cb168837a98d…`, ledger N=3143 (family 1), cross-trial Var(SR)=—
- flag: lockbox 1.7y < 10.8y needed for target Sharpe 0.5: a pass would not have been possible to confirm either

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

excess Sharpe 0.964 (block-bootstrap 95% CI 0.486…1.452), raw Sharpe 1.117, CAGR 0.101, vol 0.090, MDD -0.240, skew -0.39, kurt 8.4

z (non-normal adj) 3.80 vs Bonferroni z* 4.16 at N=3143; one-sided p 7.37e-05; Holm keep; BH q 0.232; DSR 0.611 (SR0 0.893, var from null 1/(T-1)); DSR at N=1/68/540/3140: 1.000/0.925/0.778/0.611

## Layers 2–3 — paired circular block bootstrap of excess-Sharpe difference

| vs | diff | 95% CI | p (H0: ≤0) |
|---|---|---|---|
| EW@1x | 0.200 | [-0.072, 0.456] | 0.070 |
| SPY@1x | 0.198 | [-0.274, 0.640] | 0.196 |
| SPY60_IEF40@1x | 0.110 | [-0.291, 0.493] | 0.284 |
| SPY_VOLMATCH@1x | 0.198 | [-0.275, 0.645] | 0.197 |
| InvVol60@1x | 0.145 | [-0.089, 0.373] | 0.105 |
| EW@2x | 0.179 | [-0.094, 0.436] | 0.098 |
| SPY@2x | 0.173 | [-0.299, 0.617] | 0.234 |
| SPY60_IEF40@2x | 0.089 | [-0.315, 0.472] | 0.324 |

## Layer 4 — random placebo

- 1x cost: strategy at the **99.6th** percentile of 1000 dirichlet placebos (placebo median 0.643, 95th 0.843)
- 2x cost: strategy at the **99.5th** percentile of 1000 dirichlet placebos (placebo median 0.620, 95th 0.819)

## Cost tiers (excess Sharpe)

| bps_per_side | strategy | EW | SPY | SPY60_IEF40 | SPY_VOLMATCH | InvVol60 | strategy_minus_EW |
|---|---|---|---|---|---|---|---|
| 0.000 | 0.989 | 0.768 | 0.767 | 0.857 | 0.768 | 0.830 | 0.221 |
| 10.000 | 0.964 | 0.764 | 0.767 | 0.854 | 0.767 | 0.819 | 0.200 |
| 20.000 | 0.940 | 0.761 | 0.766 | 0.851 | 0.765 | 0.809 | 0.179 |
| 40.000 | 0.890 | 0.753 | 0.766 | 0.846 | 0.762 | 0.788 | 0.137 |

turnover 2.23×/yr; breakeven cost vs EW 104.1 bps/side

## Segments (excess Sharpe, 1× cost)

| segment | years | strategy | EW | SPY | SPY60_IEF40 | SPY_VOLMATCH | InvVol60 |
|---|---|---|---|---|---|---|---|
| design | 7.988 | 1.388 | 1.075 | 0.952 | 1.283 | 0.948 | 1.195 |
| validation | 6.317 | 0.457 | 0.361 | 0.575 | 0.496 | 0.577 | 0.384 |
| lockbox | 1.663 | 1.548 | 1.317 | 0.941 | 0.992 | 0.929 | 1.183 |
| post_publication | 1.663 | 1.548 | 1.317 | 0.941 | 0.992 | 0.929 | 1.183 |

## Power

target Sharpe 0.5: lockbox needs 10.8y (24.7y at 80% power), has 1.7y; full sample at N=3143 would need 69.2y.
