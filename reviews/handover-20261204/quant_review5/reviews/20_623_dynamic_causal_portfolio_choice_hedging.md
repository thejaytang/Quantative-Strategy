# 623_dynamic_causal_portfolio_choice_hedging

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 20 名。
- 结论：**FAIL**。建议：**作废（核心“因果动态对冲”无贡献）**。
- 一句话：论文核心的因果动态对冲贡献为零：把 hedge_strength 设 0（作者自己的 static_only 变体）跑全样本，与默认差 −0.0004（CI [−0.004, 0.003]）。剩下的均值–方差部分对等权 +0.18 不显著，对 SPY −0.04。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2011-01-03 至 2025-12-31（15.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.864 / 0.740 |
| 自带基准超额 Sharpe / 领先 | 0.564 / +0.176 |
| IS / OOS 超额 Sharpe | 0.524 / 0.944 |
| 年化波动（策略 / 基准） | 0.107 / 0.103 |
| CAGR / MDD | 0.091 / -0.189 |
| 参数组（文件头 / 日志） | 7 / 7 |
| 论文 | arXiv 2607.06702 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 6.7e-16。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.727 | 0.551 | +0.176 | 0.763 |
| IS | 0.519 | 0.423 | +0.097 | — |
| OOS | 0.923 | 0.671 | +0.251 | 0.762 |

- 对同池等权：差 +0.176，95% CI [-0.17, 0.499]，单边 p=0.1565；对 SPY：差 -0.036，CI [-0.495, 0.417]。DSR(N=3140)=0.2254。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The six allocated ETFs are a fixed, retrospectively chosen universe of funds that still existed when documented. The README identifies survivorship bias and hindsight in universe selection.
3. **基准**：自带基准同池月度等权（作者代码与我复算一致）。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.12）。
5. **成本**：Default one-way commission is 3 bps and modelled slippage is 5 bps, for 8 bps on the absolute opening notional of each buy or sell. Both are deducted as cash co… 年化换手约 0.24（全期 3.63 ÷ 年数）。
6. **参数调优**：参数组 7（日志 7）。IS 变体最高为 ROBUSTNESS_IS lookback_294=0.643，默认 0.524；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 6.7e-16）。
8. **其他**：样本 15.0 年；IS/OOS 对等权领先 +0.097 → +0.251。论文 arXiv 2607.06702，OOS 全部或大部分早于发表，属回顾性检验。
   - IS 只有 +0.10，领先主要在 OOS（+0.25）；逐年对等权在 −1.3 到 +1.4 之间摆动。
   - 论文 arXiv 2607.06702（2026-07）：OOS 全部早于发表。

## 独立复现（`repro/results_623.json`）

| 组合（默认成本） | 超额 Sharpe | CAGR | 波动 | MDD |
|---|---|---|---|---|
| strategy | 0.727 | 9.1% | 10.7% | -18.9% |
| EW | 0.551 | 6.9% | 10.4% | -22.8% |
| SPY | 0.760 | 13.9% | 17.2% | -33.7% |
| InvVol | 0.549 | 6.6% | 9.8% | -22.4% |
| VolMatchedMix | 0.446 | 5.8% | 10.7% | -34.4% |
| author_bench | 0.550 | 6.9% | 10.3% | -22.8% |
- 对同池等权：差 +0.176，CI [-0.17, 0.506]，p=0.1512；对 SPY：-0.033，CI [-0.5, 0.406]；对逆波动率：+0.178，CI [-0.165, 0.499]；对同波动静态组合（SPY 0.27 / TLT 0.73 monthly）：+0.282，CI [-0.21, 0.77]。
- IS：{'strategy': 0.5192, 'EW': 0.4226, 'SPY': 0.7768, 'InvVol': 0.4794, 'VolMatchedMix': 0.8813, 'author_bench': 0.4218}；OOS：{'strategy': 0.9227, 'EW': 0.6712, 'SPY': 0.762, 'InvVol': 0.6199, 'VolMatchedMix': 0.1053, 'author_bench': 0.6709}。
- 成本分档（单边 bp：策略−等权）：0bp +0.200；5bp +0.185；8bp +0.176；10bp +0.170；20bp +0.140；40bp +0.080
- 起点敏感性（去掉前 6/12/24 个月，策略/等权/SPY）：drop_6m 0.721/0.528/0.753；drop_12m 0.776/0.555/0.822；drop_24m 0.748/0.501/0.789
- 逐年（策略−等权）：2011 -0.37，2012 +0.04，2013 +1.43，2014 +0.97，2015 +0.54，2016 -1.18，2017 -0.49，2018 +0.36，2019 -1.30，2020 +0.44，2021 -0.68，2022 +0.50，2023 +0.19，2024 +0.87，2025 +0.41
- DSR：N=68 0.6612，N=540 0.3977，N=1000 0.3312，N=3140 0.2281（门槛 SR0=0.922；偏度/峰度 [-0.48, 8.208]）。对等权主动收益 DSR(N=3140)=0.0087。
- 消融（`repro/results_623_deep.json`，调用作者函数，不改文件）：{"default": {"full": 0.7403, "IS": 0.5235, "OOS": 0.944}, "EW": {"full": 0.5639, "IS": 0.4263, "OOS": 0.6926}, "static_only_full_sample": {"full": 0.7408, "IS": 0.5218, "OOS": 0.9464}, "boot_default_vs_static_only": {"diff": -0.0004, "ci95": [-0.004, 0.003], "p_one_sided": 0.601, "n": 3772}, "mean_weights": {"SPY": 0.296, "EFA": 0.115, "TLT": 0.176, "GLD": 0.173, "DBC": 0.093, "VNQ": 0.147}, "static_mean_weights": {"full": 0.6809, "IS": 0.6225, "OOS": 0.7457}, "boot_default_vs_static_mean_weights": {"diff": 0.0595, "ci95": [-0.283, 0.394], "p_one_sided": 0.3638, "n": 3772}, "share_months_at_cap": {"SPY": 0.389, "EFA": 0.133, "TLT": 0.25, "GLD": 0.228, "DBC": 0.133, "VNQ": 0.083}}
