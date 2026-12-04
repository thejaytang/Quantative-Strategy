# 30 个 pending 策略审阅总表

排序：文件头全样本原始 Sharpe。“领先”= 策略超额 Sharpe − 文件自带基准超额 Sharpe。R = 本轮独立复现。

| # | 策略 | 原始 SR | 超额 SR | 基准超额 | 领先 | OOS 领先 | 年数 | 参数 | 选池 | 结论 | 建议 | 一句话 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [618](reviews/01_618_mixing_law_uncertainty_in_multivariate_n.md) | 6.98 | 0.21 | 0.68 | -0.470 | 0.126 | 6.4 | 4 | ETF | FAIL | 作废 | 原始 Sharpe 6.98 是持现金的伪影；超额 0.21 远落后 SPY 0.68。 |
| 2 | [619](reviews/02_619_mixing_law_uncertainty_in_multivariate_n.md) | 3.95 | 0.48 | 0.79 | -0.310 | — | 16.4 | 6 | ETF | FAIL | 作废 | 原始 Sharpe 3.95 是现金伪影；超额 0.48 落后 SPY 0.79。 |
| 3 | [573](reviews/03_573_certified_high_dimensional_wasserstein_r.md) R | 1.55 | 1.20 | 1.07 | 0.137 | 0.224 | 3.8 | 6 | 个股 | FAIL | 作废 | 自审 FAIL（成交日收盘定量）；复现落后同池等权 0.17。 |
| 4 | [1077](reviews/04_1077_research_on_financial_multi_asset_portfo.md) R | 1.40 | 1.13 | 0.97 | 0.161 | -0.034 | 16.0 | 5 | ETF | CONCERN | 作废 | 本质是风险平价；对朴素逆波动率只多 0.06，OOS 与发表后都落后等权。 |
| 5 | [842](reviews/05_842_machine_learning_based_stress_testing_fr.md) | 1.22 | 0.43 | 0.39 | 0.040 | 0.108 | 3.8 | 6 | ETF | FAIL | 作废 | 自审待修（成交价越界、分拆未建账）；对同池只领先 0.04，OOS 为负。 |
| 6 | [974](reviews/06_974_portfolio_optimization_with_relative_tai.md) | 1.16 | 0.82 | 0.62 | 0.197 | 1.395 | 2.7 | 8 | 个股 | CONCERN | 复核（延长样本后再说） | 2.7 年样本，IS 落后 DIA，领先全部来自 10 个月 OOS。 |
| 7 | [686](reviews/07_686_partial_information_in_a_mean_variance_p.md) | 1.13 | 0.98 | 0.99 | -0.016 | — | 16.0 | 8 | ETF | CONCERN | 作废 | 超额口径落后自带基准。 |
| 8 | [1016](reviews/08_1016_an_asymptotic_cvar_measure_of_risk_for_m.md) R | 1.12 | 0.98 | 0.78 | 0.203 | 0.162 | 16.0 | 7 | ETF | CONCERN | 继续（事前登记的前瞻检验） | 最值得继续：对等权 +0.20、成本不敏感、发表后仍领先；但未过多重检验，区制部分无贡献。 |
| 9 | [925](reviews/09_925_a_geometric_approach_to_asset_allocation.md) | 1.09 | 0.97 | 0.87 | 0.096 | 0.314 | 16.0 | 6 | ETF | CONCERN | 复核 | 全样本领先 <0.1，IS/OOS 方向相反。 |
| 10 | [879](reviews/10_879_low_turnover_rebalancing_for_sparse_inde.md) | 1.05 | 0.77 | 0.67 | 0.105 | 0.791 | 2.7 | 5 | 个股 | CONCERN | 作废 | 2.7 年、OOS 4.5 个月，基准用 SPY 而不是同池。 |
| 11 | [1103](reviews/11_1103_implementing_portfolio_risk_management_a.md) | 1.05 | 0.87 | 0.87 | 0.004 | -0.114 | 16.0 | 6 | ETF | CONCERN | 作废 | 领先 60/40 只有 0.004，OOS 落后。 |
| 12 | [722](reviews/12_722_worst_case_values_of_target_semi_varianc.md) | 1.04 | 0.89 | 0.94 | -0.049 | -0.212 | 15.0 | 7 | ETF | CONCERN | 作废 | 落后同池等权。 |
| 13 | [976](reviews/13_976_risk_aware_trading_portfolio_optimizatio.md) | 1.03 | 0.92 | 0.77 | 0.151 | 0.217 | 16.0 | 5 | ETF | CONCERN | 复核（换基准、做成本分档） | 只对 SPY 比；缺同池基准。 |
| 14 | [739](reviews/14_739_optimal_portfolio_under_ratio_type_perio.md) | 1.03 | 0.91 | 0.75 | 0.154 | — | 13.0 | 7 | 个股 | CONCERN | 复核 | 领先 0.15，但基准风险只有策略一半，且含 QQQ 赢家偏差。 |
| 15 | [1110](reviews/15_1110_stock_market_forecasting_using_dragan_an.md) R | 1.03 | 0.98 | 0.69 | 0.288 | 0.060 | 11.0 | 4 | 个股 | FAIL | 作废 | 领先 SPY 0.29 全来自 6 只赢家股；对同池等权落后 0.24，不如随机选股。 |
| 16 | [1024](reviews/16_1024_when_to_efficiently_rebalance_a_portfoli.md) | 1.03 | 0.91 | 0.92 | -0.011 | -0.007 | 17.0 | 7 | ETF | CONCERN | 作废（作为调仓规则研究可保留结论“无差别”） | 调仓规则对日历调仓无差别。 |
| 17 | [1003](reviews/17_1003_multivariate_range_value_at_risk_and_cov.md) | 1.02 | 0.79 | 0.74 | 0.051 | 0.269 | 10.0 | 5 | ETF | CONCERN | 作废 | 领先 <0.1，IS 落后。 |
| 18 | [1012](reviews/18_1012_robust_optimal_investment_and_consumptio.md) | 1.02 | 0.89 | 0.85 | 0.034 | 0.394 | 16.0 | 6 | ETF | CONCERN | 作废 | 领先 0.03，IS/OOS 方向相反。 |
| 19 | [978](reviews/19_978_convex_scalarizations_of_the_mean_varian.md) | 1.01 | 0.80 | 0.77 | 0.035 | -0.330 | 16.0 | 5 | ETF | CONCERN | 作废 | IS 大幅领先、OOS 大幅落后。 |
| 20 | [865](reviews/20_865_joint_return_and_risk_modeling_with_deep.md) | 1.00 | 0.95 | 1.18 | -0.230 | — | 8.1 | 4 | 个股 | FAIL | 作废 | 落后自带的同池等权 0.23；标题数字来自赢家股池。 |
| 21 | [994](reviews/21_994_dynamically_optimal_portfolios_for_monot.md) | 1.00 | 0.82 | 0.78 | 0.037 | -0.066 | 17.0 | 8 | ETF | CONCERN | 作废 | 领先 <0.1，OOS 落后。 |
| 22 | [872](reviews/22_872_simple_portfolios_that_deliver_consisten.md) | 0.99 | 0.71 | 0.56 | 0.151 | — | 20.0 | 6 | ETF | CONCERN | 复核（用波动匹配基准） | 领先 0.15，但风险只有基准一半，需要波动匹配后再比。 |
| 23 | [661](reviews/23_661_onflow_a_model_free_online_portfolio_all.md) | 0.99 | 0.88 | 0.88 | -0.001 | — | 16.0 | 5 | ETF | CONCERN | 作废 | 与每日等权完全一样。 |
| 24 | [867](reviews/24_867_multi_periods_mean_dcvar_optimization_a.md) | 0.98 | 0.88 | 0.77 | 0.104 | 0.069 | 16.0 | 4 | ETF | CONCERN | 复核 | 领先小但 IS/OOS 一致。 |
| 25 | [990](reviews/25_990_sizing_the_bets_in_a_focused_portfolio.md) | 0.97 | 0.90 | 0.82 | 0.078 | 0.123 | 14.0 | 5 | 个股 | CONCERN | 作废 | 8 只存续股对 SPY，没有同池基准。 |
| 26 | [790](reviews/26_790_goal_based_portfolio_selection_with_ment.md) | 0.97 | 0.85 | 0.83 | 0.017 | 0.089 | 16.0 | 5 | ETF | CONCERN | 作废 | 领先 0.02。 |
| 27 | [1010](reviews/27_1010_mean_variance_portfolio_selection_in_jum.md) | 0.97 | 0.81 | 0.79 | 0.017 | 0.410 | 17.8 | 7 | ETF | CONCERN | 作废 | 领先 0.02。 |
| 28 | [571](reviews/28_571_robust_and_sparse_portfolio_selection_qu.md) | 0.97 | 0.90 | 0.80 | 0.104 | 0.030 | 13.0 | 6 | 个股 | FAIL | 作废 | 自审 FAIL（成交日收盘定量）+ 50 只存续股。 |
| 29 | [1092](reviews/29_1092_hyper_adaptive_momentum_dynamics_for_nat.md) R | 0.97 | 0.84 | 0.65 | 0.187 | — | 16.0 | 5 | ETF | CONCERN | 继续（事前登记的前瞻检验） | 第二值得继续：明显优于随机选 4 只，但对 SPY 几乎无优势、成本敏感。 |
| 30 | [781](reviews/30_781_a_krasnoselskii_mann_proximity_algorithm.md) | 0.96 | 0.65 | 0.57 | 0.085 | — | 16.0 | 7 | ETF | CONCERN | 作废 | 低波动被现金抬高；OOS 衰减严重。 |
