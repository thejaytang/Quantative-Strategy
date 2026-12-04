# 第四轮 30 个 pending 策略审阅总表

排序：1–3 是第三轮点名补审的 1130、651、1107；4–30 是剩余 pending 按“超额 Sharpe − 自带基准超额 Sharpe”（领先）从高到低。“领先”取自文件头；R = 本轮独立复现；复现后的对同池等权差见最后一列或 `table_5_repro.md`。

| # | 策略 | 原始 SR | 超额 SR | 基准超额 | 领先 | IS 领先 | OOS 领先 | 年数 | 参数 | 基准类型 | 结论 | 建议 | 一句话 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [1130](reviews/01_1130_comparing_deep_learning_models_for_the_t.md) R | 0.86 | 0.75 | 0.54 | 0.215 | 0.257 | 0.183 | 14.0 | 4 | 同池等权（周） | CONCERN | 作废（作为“逆波动率 vs 等权”基线保留结论） | 领先等权 0.21 是真的（CI 不跨零），但来自朴素逆波动率少配 USO，模型零贡献、预测劣于持续性，且落后 SPY。 |
| 2 | [651](reviews/02_651_multiscale_markowitz.md) R | 0.81 | 0.65 | 0.49 | 0.159 | 0.168 | 0.103 | 6.9 | 6 | 作者消融（单尺度最小方差） | FAIL | 作废 | “领先 0.16”是对作者自己的弱消融；对同池等权和 SPY 都落后，OOS 11 个月 0.13 对 0.62。 |
| 3 | [1107](reviews/03_1107_optimal_probabilistic_forecasts_for_risk.md) R | 0.84 | 0.76 | 0.64 | 0.118 | 0.144 | -0.121 | 17.3 | 5 | SPY | FAIL | 作废 | 领先 SPY 0.12 全部来自 2008-09 至 2009-03 这 6 个月；去掉后领先 0.01，OOS 落后 SPY。 |
| 4 | [1036](reviews/04_1036_analysis_of_indian_foreign_exchange_mark.md) | 0.05 | -0.31 | -0.58 | 0.273 | 0.405 | 0.032 | 15.0 | 7 | 同池等权 | FAIL | 作废 | 跑输现金（超额 −0.31）；“领先”只是基准亏得更多；信号与持仓资产不一致。 |
| 5 | [1091](reviews/05_1091_hierarchical_multi_task_learning_with_li.md) | 0.49 | 0.42 | 0.25 | 0.173 | 0.596 | -0.193 | 10.0 | 5 | 510300.SS | FAIL | 作废 | IS 1.16 → OOS −0.30，30 只事后选的 A 股、年换手 19 倍；全样本领先全部来自样本内。 |
| 6 | [924](reviews/06_924_a_robust_stochastic_control_problem_with.md) R | 0.91 | 0.79 | 0.67 | 0.120 | 0.127 | 0.104 | 17.0 | 7 | 同池等权 | CONCERN | 复核（事前登记的前瞻检验） | IS/OOS 都领先等权、鲁棒部分有贡献，是这批里设计最干净的之一；但不显著且与 SPY 持平。 |
| 7 | [841](reviews/07_841_transfer_learning_for_portfolio_optimiza.md) R | 0.75 | 0.67 | 0.57 | 0.102 | -0.002 | 0.178 | 12.0 | 5 | 同池等权 | CONCERN | 作废 | 样本内对等权零领先，OOS 领先来自 2020/2022 两年且波动更高；不显著，落后 SPY。 |
| 8 | [1020](reviews/08_1020_portfolio_time_consistency_and_utility_w.md) | 0.80 | 0.63 | 0.53 | 0.098 | — | — | 18.0 | 5 | SPY | CONCERN | 作废 | 低波动 SPY 择时，领先 0.10 全来自含 2008 年的样本内；OOS 落后 SPY 0.05；换手字段口径错误。 |
| 9 | [748](reviews/09_748_performance_evaluation_of_equal_weight_p.md) | 0.69 | 0.61 | 0.54 | 0.074 | 0.141 | -0.015 | 20.0 | 6 | 同池等权 | CONCERN | 作废（论文结论“等权难以战胜”反而被支持） | 最大 Sharpe 组合 IS 领先等权、OOS 落后，正好印证论文“等权难以战胜”。 |
| 10 | [556](reviews/10_556_unified_approach_to_portfolio_optimizati.md) | 0.43 | 0.38 | 0.31 | 0.073 | 0.071 | 0.084 | 16.0 | 7 | XLE | CONCERN | 作废 | 论文尾部部分是负贡献；作者自审 FAIL；基准不是同池等权。 |
| 11 | [1145](reviews/11_1145_caesar_conditional_autoregressive_expect.md) | 0.90 | 0.76 | 0.69 | 0.071 | — | 0.166 | 11.0 | 6 | SPY | CONCERN | 作废 | 样本内落后 SPY，领先全来自含两次熊市的 OOS；变体都比默认好，说明不稳定。 |
| 12 | [1133](reviews/12_1133_signal_inference_in_financial_stock_retu.md) | 0.69 | 0.58 | 0.51 | 0.067 | — | — | 9.0 | 5 | XLF | CONCERN | 作废 | 事后选的 23 只存续金融股对 XLF 只多 0.07；论文的谱方法与普通截断结果几乎相同。 |
| 13 | [600](reviews/13_600_market_based_variance_of_market_portfoli.md) | 0.74 | 0.62 | 0.57 | 0.056 | — | -0.048 | 18.8 | 7 | SPY | CONCERN | 作废 | 领先来自含 2008 年的样本内，OOS 落后 SPY。 |
| 14 | [844](reviews/14_844_optimal_portfolio_execution_in_a_regime.md) | 0.65 | 0.51 | 0.45 | 0.055 | 0.086 | -0.044 | 8.0 | 5 | 滚动等分执行 | CONCERN | 作废 | 论文参数改了结果不变；OOS 落后。 |
| 15 | [688](reviews/15_688_f_betas_and_portfolio_optimization_with.md) | 0.66 | 0.58 | 0.52 | 0.054 | 0.105 | -0.396 | 18.0 | 6 | SPY | CONCERN | 作废 | OOS 落后 SPY 0.40。 |
| 16 | [927](reviews/16_927_risk_budgeting_allocation_for_dynamic_ri.md) | 0.88 | 0.74 | 0.69 | 0.048 | — | — | 16.0 | 7 | 同池等权 | CONCERN | 作废 | 论文多阶段部分负贡献；IS→OOS 腰斩；领先 0.05。 |
| 17 | [558](reviews/17_558_portfolio_optimization_of_indonesian_ban.md) | 0.60 | 0.53 | 0.49 | 0.046 | — | -0.035 | 12.8 | 6 | 同池等权 | FAIL | 作废 | 自审 FAIL（成交日收盘定量）；OOS 落后同池等权。 |
| 18 | [775](reviews/18_775_semiparametric_dynamic_copula_models_for.md) | 0.59 | 0.44 | 0.39 | 0.045 | 0.044 | 0.059 | 7.4 | 5 | 同池等权 | CONCERN | 作废 | 领先 0.045，OOS 只有 18 个月；换手字段口径错误。 |
| 19 | [962](reviews/19_962_mean_variance_dynamic_portfolio_allocati.md) | 0.56 | 0.46 | 0.41 | 0.044 | 0.013 | 0.076 | 17.0 | 7 | 作者消融（单期均值–方差） | CONCERN | 作废 | 对自家消融只多 0.04；成本翻倍反而更好，信号像噪声。 |
| 20 | [641](reviews/20_641_sharpening_shapley_allocation_from_basel.md) | 0.79 | 0.59 | 0.55 | 0.044 | — | — | 16.8 | 7 | 同池等权 | CONCERN | 作废 | 论文的 Shapley 分配不如朴素逆 ES；IS→OOS 下降 40%。 |
| 21 | [1144](reviews/21_1144_tail_risk_forecasting_with_semi_parametr.md) | 0.80 | 0.77 | 0.73 | 0.042 | -0.228 | 0.303 | 11.5 | 6 | SPY | FAIL | 作废 | 领先 SPY 只因样本止于 2022-06 熊市低点；延到 2025 年底后落后 SPY 0.12。 |
| 22 | [642](reviews/22_642_fr_lux_friction_aware_regime_conditioned.md) | 0.89 | 0.74 | 0.71 | 0.038 | 0.088 | -0.022 | 16.0 | 7 | 同池等权 | CONCERN | 作废 | 区制条件无贡献；OOS 落后等权。 |
| 23 | [984](reviews/23_984_optimizing_portfolios_with_pakistan_expo.md) | 0.36 | 0.27 | 0.24 | 0.035 | 0.101 | -0.086 | 4.2 | 7 | 同池等权 | CONCERN | 作废 | 4.2 年样本，OOS 落后同池等权。 |
| 24 | [1001](reviews/24_1001_value_at_risk_based_portfolio_insurance.md) | 0.65 | 0.43 | 0.40 | 0.033 | — | — | 18.0 | 4 | CPPI | CONCERN | 作废 | 样本内落后 CPPI，领先 0.03 来自 OOS。 |
| 25 | [740](reviews/25_740_the_sherman_morrison_markowitz_portfolio.md) | 0.76 | 0.68 | 0.66 | 0.027 | 0.343 | -0.218 | 17.2 | 5 | SPY | FAIL | 作废 | 默认参数是 IS 最优点且极不稳定（168 日掉 0.28），OOS 落后 SPY 0.22。 |
| 26 | [864](reviews/26_864_deep_generative_models_for_synthetic_fin.md) | 0.62 | 0.57 | 0.54 | 0.022 | 0.034 | -0.021 | 16.5 | 6 | SPY | CONCERN | 作废 | 领先 0.02，OOS 落后。 |
| 27 | [972](reviews/27_972_optimal_covariance_cleaning_for_heavy_ta.md) | 0.79 | 0.61 | 0.59 | 0.022 | 0.078 | -0.022 | 16.0 | 7 | 同池等权 | CONCERN | 作废 | 厚尾部分无贡献；OOS 落后等权。 |
| 28 | [1031](reviews/28_1031_risk_aggregation_and_allocation_in_the_p.md) | 0.83 | 0.75 | 0.72 | 0.021 | 0.072 | -0.024 | 16.0 | 6 | 同池季度等权 | CONCERN | 作废 | 领先 0.02，OOS 落后。 |
| 29 | [936](reviews/29_936_optimal_covariance_cleaning_for_heavy_ta.md) | 0.78 | 0.67 | 0.65 | 0.019 | 0.064 | -0.211 | 13.0 | 7 | 同池等权 | CONCERN | 作废 | 协方差清洗无增量；OOS 落后等权 0.21。 |
| 30 | [1105](reviews/30_1105_an_adaptive_volatility_method_for_probab.md) | 0.61 | 0.54 | 0.53 | 0.015 | 0.027 | -0.002 | 18.0 | 7 | 同池等权 | CONCERN | 作废 | 自适应部分无贡献，OOS 与等权持平。 |
