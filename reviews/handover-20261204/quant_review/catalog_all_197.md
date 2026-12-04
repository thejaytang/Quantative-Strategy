# 全部 197 个 strategies/*.py 的机械筛查表

> † 标签说明（同步包版）：原仓库表中标为已收录的条目，本包一律按 PENDING 处理（仅作者自审、无独立审查）；本文件不使用任何其他状态标签。

由脚本从各文件头（RESULTS 数字、参数组数、审查类型、成本描述）和内嵌 config 自动提取；只有标“深审”的条目逐行读过代码。状态取自 README.md 和 DEEP_REVIEW_FINDINGS.md（INVALID 表示作者已在 FINDINGS 中作废）。

标记说明：`FIXED_STOCK_LIST(n)` 表示内嵌 config 含 n 只事后选定的个股，有幸存者风险；`<=BENCH` 表示原始 Sharpe 不高于文件自带基准；`EDGE<0.1` 表示领先基准不足 0.1 Sharpe（噪声内）；`PARAMS=n` 表示试过 ≥8 组参数；`RAW-EX=x` 表示原始 Sharpe 比超额 Sharpe 高 x；`SELF_REVIEW` 表示只经作者自审；`NO_SLIPPAGE` 表示未建模滑点。

风险等级规则（未深审的条目）：INVALID 记为“已作废”；PENDING 记为“未审（高）”；旧版已收录 中，有 FIXED_STOCK_LIST 的记为高，有 `<=BENCH` 或 `EDGE<0.1` 的记为中（结论无超额），其余记为中低。

| # | 文件 | 状态 | 风险 | 全样本 Sharpe(原始) | 超额 Sharpe | 基准 Sharpe | CAGR | 基准 CAGR | OOS Sharpe | 参数组 | 标记 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 022 | sector_residual_statarb.py | INVALID | 已作废 | -0.1415 | -0.3960 | 0.86834 | -0.0148 | 0.13468 | -0.2209 | 1 | <=BENCH RAW-EX=0.25 SELF_REVIEW |
| 100 | etf_asset_momentum_corr_hedge.py | PENDING† | 中低 | 0.59074 | 0.49324 | 0.47581 | 0.07218 | 0.05136 | 0.68020 | 1 | NO_SLIPPAGE |
| 101 | correlated_stress_reversal.py | PENDING† | 中 | -0.4528 | -0.6104 | 0.61709 | -0.0402 | 0.10773 | 0.21976 | 1 | <=BENCH RAW-EX=0.16 NO_SLIPPAGE |
| 102 | alt_etf_short_term_reversal.py | PENDING† | 中 | -4.8508 |  | 0.80722 | -0.1832 | 0.05931 | -8.9165 | 6 | <=BENCH NO_SLIPPAGE |
| 103 | breaking_bad_trends.py | PENDING† | 中 | 0.24156 | 0.01471 | 0.65869 | 0.01121 | 0.06683 | 0.96909 | 1 | <=BENCH RAW-EX=0.23 SELF_REVIEW |
| 105 | factor_momentum_style_etf.py | PENDING† | 中 | 0.76706 |  | 0.86384 | 0.11463 | 0.14939 | 1.22967 | 1 | <=BENCH NO_SLIPPAGE |
| 106 | low_ivol_low_max.py | PENDING† | **中（深审）** | 0.81989 | 0.71479 | 1.11342 | 0.11521 | 0.18880 | 0.61284 | 1 | FIXED_STOCK_LIST(17) <=BENCH NO_SLIPPAGE |
| 107 | illiquidity_premium_amihud.py | PENDING† | **高（深审）** | 0.78390 | 0.69046 | 1.08884 | 0.15778 | 0.17473 | 0.98905 | 3 | FIXED_STOCK_LIST(17) <=BENCH NO_SLIPPAGE |
| 109 | factor_etf_vol_matched.py | INVALID | 已作废 | 0.71913 |  | 0.76966 | 0.09708 | 0.11951 | 0.83824 | 1 | <=BENCH NO_SLIPPAGE |
| 110 | cointegration_etf_pairs.py | PENDING† | 中 | -1.9086 |  | 0.71870 | -0.0066 | 0.11522 | -1.4210 | 1 | <=BENCH NO_SLIPPAGE |
| 112 | regime_switching_pairs.py | PENDING† | 高 | -0.2205 |  | -0.0939 | -0.0055 | -0.0030 | 0.15323 | 1 | FIXED_STOCK_LIST(5) <=BENCH |
| 113 | kalman_garch_pairs.py | INVALID | 已作废 | -0.4358 |  | 0.81309 | -0.0116 | 0.13908 | -0.6816 | 1 | <=BENCH NO_SLIPPAGE |
| 122 | stock_bond_correlation_regime.py | PENDING† | **中（深审）** | 1.00991 |  | 0.97776 | 0.10282 | 0.09933 | 0.86262 | 1 | EDGE<0.1 |
| 124 | dollar_safe_haven_reversal.py | PENDING† | 中 | -0.2789 | -0.6616 | 5.28332 | -0.0108 | 0.01404 | 0.93713 | 1 | <=BENCH RAW-EX=0.38 |
| 125 | liquidity_risk_indicator_timing.py | PENDING† | **中（深审）** | 0.93928 |  | 0.93261 | 0.09210 | 0.10801 | 1.00449 | 1 | EDGE<0.1 NO_SLIPPAGE |
| 126 | hmm_regime_allocation.py | PENDING† | **低/中（深审）** | 0.94216 |  | 0.99453 | 0.10710 | 0.09052 | 0.84356 | 1 | <=BENCH NO_SLIPPAGE |
| 129 | ml_etf_trend_vs_oscillation.py | PENDING† | 中 | -0.1633 |  | 0.79639 | -0.0085 | 0.13403 | -0.1559 | 1 | <=BENCH NO_SLIPPAGE |
| 130 | ml_risk_budget_allocation.py | PENDING† | **低/中（深审）** | 0.80046 |  | 0.74280 | 0.05922 | 0.06435 | 0.74702 | 1 | EDGE<0.1 NO_SLIPPAGE |
| 148 | decomposing_momentum.py | PENDING† | **高（深审）** | 0.87203 |  | 0.61100 | 0.20916 | 0.10646 | 1.12630 | 1 | FIXED_STOCK_LIST(17) NO_SLIPPAGE |
| 156 | cta_replication_trend_factors.py | INVALID | 已作废 | 0.44395 |  | 0.79084 | 0.03309 | 0.14777 | 1.31407 | 1 | <=BENCH NO_SLIPPAGE |
| 157 | skew_path_dependent_vol.py | PENDING† | 中 | 0.69746 |  | 0.63146 | 0.09150 | 0.10612 | 0.83130 | 3 | EDGE<0.1 SELF_REVIEW NO_SLIPPAGE |
| 159 | deep_momentum_market_trend.py | INVALID | 已作废 | 1.88783 | -0.0984 | 0.80208 | 0.01931 | 0.13517 | 3.57453 | 1 | RAW-EX=1.99 SELF_REVIEW |
| 165 | retail_signal_failure.py | PENDING† | 中 | 0.43541 | 0.29301 | 0.49901 | 0.05075 | 0.07992 | 0.55546 | 8 | <=BENCH PARAMS=8 NO_SLIPPAGE |
| 167 | bayesian_cointegration_lowvol.py | PENDING† | 高 | -0.1979 |  | 0.89106 | -0.0141 | 0.15465 | 1.35243 | 1 | FIXED_STOCK_LIST(14) <=BENCH NO_SLIPPAGE |
| 179 | crude_oil_news_sentiment.py | PENDING† | 中 | -0.2457 | -0.3633 | -0.0879 | -0.0307 | -0.0895 | -0.1734 | 1 | <=BENCH NO_SLIPPAGE |
| 183 | safe_asset_dollar_cycle.py | PENDING† | 中 | 0.13979 |  | 0.23786 | 0.00461 | 0.02833 | 0.40778 | 1 | <=BENCH NO_SLIPPAGE |
| 185 | gold_month_seasonality.py | PENDING† | **中（深审）** | 0.78072 |  | 1.00915 | 0.06235 | 0.14562 | 0.70340 | 1 | <=BENCH NO_SLIPPAGE |
| 186 | federal_holiday_effect.py | INVALID | 已作废 | -0.2039 | -0.2039 | 0.54888 | 0.00335 | 0.10779 | 1.60030 | 4 | <=BENCH SELF_REVIEW |
| 187 | midterm_cycle.py | PENDING† | 中 | 0.52761 | 0.37158 | 0.81846 | 0.03806 | 0.03889 | 1.17299 | 1 | <=BENCH RAW-EX=0.16 SELF_REVIEW |
| 188 | opex_week.py | INVALID | 已作废 | 0.15603 | 0.00316 | 0.63387 | 0.00970 | 0.11117 | 0.07773 | 1 | <=BENCH RAW-EX=0.15 SELF_REVIEW |
| 191 | shap_quantile_sector_allocation.py | PENDING† | 中 | 0.46962 |  | 0.74952 | 0.05901 | 0.11519 | 0.49596 | 1 | <=BENCH NO_SLIPPAGE |
| 192 | downside_upside_rv_forecast.py | PENDING† | 中 | 0.58603 |  | 0.57424 | 0.04621 | 0.04745 | 1.01731 | 1 | EDGE<0.1 NO_SLIPPAGE |
| 194 | breaking_beta_defensive.py | PENDING† | 高 | 0.76688 | 0.64903 | 0.80085 | 0.10356 | 0.10565 | 0.42508 | 1 | FIXED_STOCK_LIST(17) <=BENCH SELF_REVIEW NO_SLIPPAGE |
| 195 | century_reversals_volatility.py | PENDING† | 中 | 0.26694 | 0.12254 | 0.62312 | 0.01896 | 0.10920 | 0.44917 | 1 | <=BENCH |
| 197 | tsmom_boundaries.py | INVALID | 已作废 | 0.88371 | 0.80007 | 0.86360 | 0.13315 | 0.14696 | 0.95666 | 1 | EDGE<0.1 SELF_REVIEW |
| 199 | pca_stat_arb.py | PENDING† | 高 | 0.25465 | -0.0304 | 0.79622 | 0.01436 | 0.13400 | 0.10382 | 1 | FIXED_STOCK_LIST(17) <=BENCH RAW-EX=0.29 SELF_REVIEW |
| 303 | timing_moving_average_distance.py | PENDING† | 中 | 0.45867 |  | 0.48279 | 0.07523 | 0.07406 | 0.63320 | 1 | <=BENCH NO_SLIPPAGE |
| 304 | unintended_consequences_rebalancing.py | PENDING† | **中（深审）** | 0.81712 |  | 0.78532 | 0.09014 | 0.08284 | 1.29202 | 1 | EDGE<0.1 NO_SLIPPAGE |
| 305 | price_discovery_or_overreaction.py | PENDING† | 中 | -1.0653 |  | 0.62280 | -0.0270 | 0.10793 | -1.0565 | 1 | <=BENCH |
| 307 | common_idiosyncratic_quantile_factors.py | PENDING† | 高 | 0.09606 |  | 0.62160 | 0.00463 | 0.10969 | -0.2906 | 1 | FIXED_STOCK_LIST(17) <=BENCH SELF_REVIEW NO_SLIPPAGE |
| 309 | intangible_value_sixth_factor.py | PENDING† | 中 | 0.68048 | 0.46962 | 0.70655 | 0.10265 | 0.10220 | 1.00346 | 1 | <=BENCH RAW-EX=0.21 NO_SLIPPAGE |
| 310 | factor_beta_overnight_intraday.py | INVALID | 已作废 | -1.6146 |  | 0.79649 | -0.0279 | 0.13405 | -5.5381 | 1 | <=BENCH NO_SLIPPAGE |
| 312 | cost_access_understanding_price.py | PENDING† | 中 | -0.9523 |  | 0.17742 | -0.0436 | 0.01264 | -0.8513 | 2 | <=BENCH NO_SLIPPAGE |
| 314 | statistical_proxy_based_meanreverting.py | PENDING† | 中 | -0.4590 |  | -0.2985 | -0.0232 | -0.0189 | -0.2472 | 1 | <=BENCH NO_SLIPPAGE |
| 315 | leveraged_funds_robust_replication.py | INVALID | 已作废 | -3.8931 |  | 0.91651 | -0.0111 | 0.14892 | -4.8552 | 1 | <=BENCH NO_SLIPPAGE |
| 316 | hidden_cost_etf_investing.py | PENDING† | 中 | -11.780 | -12.701 | 0.91098 | -0.1116 | 0.12977 | -9.6261 | 1 | <=BENCH RAW-EX=0.92 NO_SLIPPAGE |
| 317 | trendbreaks_persistence_closedend_fund.py | PENDING† | 中 | -0.0147 |  | 0.37315 | -0.0003 | 0.00588 | -0.4268 | 1 | <=BENCH NO_SLIPPAGE |
| 323 | information_transmission_across_tail.py | PENDING† | 中低 | 0.18281 | 0.13180 | 0.03492 | 0.00159 | -0.0504 | 0.38935 | 1 |  |
| 324 | volatility_conditions_weekend_effect.py | INVALID | 已作废 | -2.7739 |  | 0.86237 | -0.0241 | 0.14886 | -3.0115 | 1 | <=BENCH |
| 328 | are_investors_really_moonstruck.py | PENDING† | 中 | 0.11378 |  | 0.61698 | 0.00649 | 0.10779 | -0.0594 | 1 | <=BENCH |
| 336 | saoftrl_novel_adaptive_algorithmic.py | PENDING† | **高（深审）** | 0.98296 |  | 1.32543 | 0.11517 | 0.20231 | 1.12716 | 4 | <=BENCH NO_SLIPPAGE |
| 337 | adaptive_eventdriven_labeling_multiscale.py | PENDING† | 中 | 0.24586 | 0.13271 | 0.84538 | 0.02212 | 0.13917 | 0.28330 | 2 | <=BENCH SELF_REVIEW NO_SLIPPAGE |
| 338 | optimal_portfolio_using_factor.py | PENDING† | 中 | 0.66178 | 0.58126 | 0.58806 | 0.09403 | 0.09753 | 0.78588 | 1 | EDGE<0.1 NO_SLIPPAGE |
| 339 | dancing_dynamic_rebalancing_mechanism.py | PENDING† | 中 | 0.85425 |  | 0.84670 | 0.09623 | 0.09610 | 0.84475 | 1 | EDGE<0.1 NO_SLIPPAGE |
| 341 | monitoring_attention_inflation_news.py | PENDING† | 中 | 0.24769 | -0.1418 | 0.20873 | 0.01432 | 0.01174 | 0.65190 | 1 | EDGE<0.1 RAW-EX=0.39 SELF_REVIEW |
| 350 | continuous_timing_growth_defensive.py | PENDING† | **中（深审）** | 0.91640 | 0.79153 | 0.89340 | 0.17281 | 0.16838 | 0.90850 | 1 | EDGE<0.1 SELF_REVIEW |
| 353 | hold_the_dip.py | INVALID | 已作废 | 0.69596 | 0.60483 | 0.66421 | 0.09267 | 0.11792 | 0.50115 | 1 | EDGE<0.1 SELF_REVIEW |
| 354 | strategy.py | PENDING† | 中 | 0.17582 | -0.0108 | 0.53494 | 0.01043 | 0.08136 | -0.4825 | 1 | <=BENCH RAW-EX=0.19 SELF_REVIEW |
| 382 | statistical_arbitrage_in_polish_equities.py | PENDING† | 中 | 0.50062 | 0.24811 | 0.48057 | 0.02313 | 0.07786 | 1.22633 | 1 | EDGE<0.1 RAW-EX=0.25 SELF_REVIEW |
| 391 | evolutionary_factor_searching_for_sparse.py | PENDING† | **高（深审）** | 0.99039 | 0.89533 | 0.90141 | 0.25587 | 0.16053 | 1.51826 | 544 | FIXED_STOCK_LIST(16) EDGE<0.1 PARAMS=544 SELF_REVIEW |
| 395 | signature_based_optimal_execution_for_st.py | INVALID | 已作废 | -0.9234 | -1.9335 | -0.3751 | -0.0428 | -0.0117 | -1.2058 | 3 | <=BENCH RAW-EX=1.01 SELF_REVIEW |
| 400 | noxtrader_lstm_based_stock_return_moment.py | INVALID | 已作废 | -0.4419 | -0.5125 | 0.77225 | -0.1977 | 0.14347 | -1.2970 | 3 | FIXED_STOCK_LIST(16) <=BENCH SELF_REVIEW |
| 431 | mitigating_return_drag_and_regime_whipsa.py | INVALID | 已作废 | 0.72807 | 0.56784 | 0.96845 | 0.12853 | 0.15792 | 0.84719 | 1 | <=BENCH RAW-EX=0.16 SELF_REVIEW |
| 432 | revisiting_equity_bond_diversification_u.py | INVALID | 已作废 | 0.40185 | 0.11043 | 0.51324 | 0.02923 | 0.05470 | 0.09920 | 1 | <=BENCH RAW-EX=0.29 SELF_REVIEW |
| 434 | dynamic_scenario_based_portfolio_optimiz.py | INVALID | 已作废 | 1.33834 | 0.78658 | 1.29260 | 0.11066 | 0.11860 | 1.42100 | 1 | EDGE<0.1 RAW-EX=0.55 SELF_REVIEW |
| 438 | the_mathematics_of_heuristic_portfolio_o.py | PENDING† | 中 | 0.57321 | 0.36129 | 0.65471 | 0.03434 | 0.05853 | 0.35009 | 4 | <=BENCH RAW-EX=0.21 SELF_REVIEW |
| 442 | mitigating_return_drag_and_regime_whipsa.py | INVALID | 已作废 | 0.69371 | 0.52127 | 0.95771 | 0.11017 | 0.16085 | 0.75937 | 1 | <=BENCH RAW-EX=0.17 SELF_REVIEW |
| 443 | revisiting_equity_bond_diversification_u.py | INVALID | 已作废 | 0.40111 | 0.11417 | 0.50602 | 0.02958 | 0.05172 | 1.37965 | 2 | <=BENCH RAW-EX=0.29 SELF_REVIEW |
| 445 | dynamic_scenario_based_portfolio_optimiz.py | INVALID | 已作废 | 1.33558 | 0.78344 | 1.29261 | 0.11041 | 0.11860 | 1.42269 | 1 | EDGE<0.1 RAW-EX=0.55 SELF_REVIEW |
| 448 | continuous_cash_overlay_filters_for_a_st.py | INVALID | 已作废 | 1.13280 | 0.96836 | 0.85241 | 0.18558 | 0.16985 | 1.36351 | 433 | PARAMS=433 RAW-EX=0.16 SELF_REVIEW |
| 449 | the_mathematics_of_heuristic_portfolio_o.py | INVALID | 已作废 | 0.70010 | 0.51556 | 0.75817 | 0.04575 | 0.06968 | 0.41409 | 5 | <=BENCH RAW-EX=0.18 SELF_REVIEW |
| 450 | a_declining_cvar_glidepath_framework_for.py | INVALID | 已作废 | 0.75406 | 0.49562 | 0.93480 | 0.04387 | 0.09598 | 0.45700 | 2 | <=BENCH RAW-EX=0.26 SELF_REVIEW |
| 451 | a_declining_cvar_glidepath_framework_for.py | INVALID | 已作废 | 0.97840 | 0.80152 | 0.95735 | 0.08453 | 0.09218 | 0.74177 | 1 | EDGE<0.1 RAW-EX=0.18 SELF_REVIEW |
| 452 | simple_dynamic_stock_bond_gold_portfolio.py | INVALID | 已作废 | 1.05011 | 0.82021 | 0.89838 | 0.07592 | 0.08885 | 1.29068 | 1 | RAW-EX=0.23 SELF_REVIEW |
| 454 | semivariance_and_semivolatility_in_portf.py | INVALID | 已作废 | 0.72952 | 0.62791 | 0.81642 | 0.09387 | 0.12729 | 0.52120 | 1 | <=BENCH SELF_REVIEW |
| 455 | hierarchical_risk_parity_for_portfolio_a.py | PENDING† | 中 | 0.25327 | 0.14697 | 0.28902 | 0.03190 | 0.04052 | 0.90077 | 3 | <=BENCH SELF_REVIEW |
| 456 | an_entropic_factor_model_for_robust_port.py | INVALID | 已作废 | 0.77567 | 0.64457 | 0.90132 | 0.13999 | 0.17186 | 0.61889 | 1 | <=BENCH SELF_REVIEW |
| 457 | cleaning_correlation_matrices_with_exter.py | PENDING† | 中 | 0.90998 | 0.41698 | 0.95426 | 0.02626 | 0.01040 | 0.77523 | 1 | <=BENCH RAW-EX=0.49 SELF_REVIEW |
| 458 | two_sides_of_schur_damping_high_dimensio.py | INVALID | 已作废 | 0.56844 | 0.34570 | 0.68640 | 0.03054 | 0.04114 | 0.38254 | 3 | <=BENCH RAW-EX=0.22 SELF_REVIEW |
| 459 | entropic_value_at_risk_parity_for_temper.py | INVALID | 已作废 | 0.76087 | 0.57268 | 0.54830 | 0.05279 | 0.06560 | 0.88353 | 1 | RAW-EX=0.19 SELF_REVIEW |
| 460 | understanding_the_long_only_minimum_vari.py | INVALID | 已作废 | 0.80441 | 0.71252 | 0.80783 | 0.10067 | 0.12677 | 0.65193 | 1 | <=BENCH SELF_REVIEW |
| 461 | breaking_the_trend_how_to_avoid_cherry_p.py | INVALID | 已作废 | 0.78820 | 0.47862 | 0.80948 | 0.03589 | 0.05908 | 0.84869 | 1 | <=BENCH RAW-EX=0.31 SELF_REVIEW |
| 463 | simple_dynamic_stock_bond_gold_portfolio.py | PENDING† | **中（深审）** | 0.98593 | 0.79797 | 0.86651 | 0.06860 | 0.08431 | 1.15277 | 1 | RAW-EX=0.19 SELF_REVIEW |
| 465 | semivariance_and_semivolatility_in_portf.py | INVALID | 已作废 | 0.69611 | 0.59950 | 0.77916 | 0.08993 | 0.12168 | 0.45883 | 1 | <=BENCH SELF_REVIEW |
| 466 | hierarchical_risk_parity_for_portfolio_a.py | PENDING† | 中 | 0.25202 | 0.14356 | 0.28289 | 0.03140 | 0.03866 | 0.91480 | 1 | <=BENCH SELF_REVIEW |
| 467 | an_entropic_factor_model_for_robust_port.py | INVALID | 已作废 | 0.71621 | 0.63463 | 0.82070 | 0.13640 | 0.16183 | 0.64639 | 1 | FIXED_STOCK_LIST(13) <=BENCH SELF_REVIEW |
| 468 | cleaning_correlation_matrices_with_exter.py | INVALID | 已作废 | 0.96378 | 0.34546 | 0.98286 | 0.02066 | 0.01121 | 0.58330 | 1 | <=BENCH RAW-EX=0.62 SELF_REVIEW |
| 469 | two_sides_of_schur_damping_high_dimensio.py | INVALID | 已作废 | 0.95853 | 0.61904 | 0.79122 | 0.03502 | 0.06111 | 0.73792 | 1 | RAW-EX=0.34 SELF_REVIEW |
| 470 | entropic_value_at_risk_parity_for_temper.py | INVALID | 已作废 | 0.72290 | 0.54741 | 0.54087 | 0.05023 | 0.06437 | 0.88353 | 1 | RAW-EX=0.18 SELF_REVIEW |
| 472 | breaking_the_trend_how_to_avoid_cherry_p.py | PENDING† | 中 | 0.82013 | 0.52002 | 0.82244 | 0.04169 | 0.05791 | 1.40543 | 1 | <=BENCH RAW-EX=0.30 SELF_REVIEW |
| 474 | multiperiod_bond_portfolio_optimization.py | INVALID | 已作废 | 0.58713 | 0.21303 | 0.54761 | 0.01906 | 0.02135 | 0.56745 | 1 | EDGE<0.1 RAW-EX=0.37 SELF_REVIEW |
| 476 | conditional_value_at_risk_under_reward_p.py | INVALID | 已作废 | 0.46532 | 0.12479 | 0.63198 | 0.02687 | 0.07493 | 0.11977 | 1 | <=BENCH RAW-EX=0.34 SELF_REVIEW |
| 478 | portfolio_allocation_under_heterogeneous.py | INVALID | 已作废 | 0.94289 | 0.79539 | 0.92630 | 0.10526 | 0.10189 | 0.98447 | 1 | EDGE<0.1 SELF_REVIEW |
| 479 | noise_proofing_universal_portfolio_shrin.py | INVALID | 已作废 | 0.70724 | 0.54538 | 0.66808 | 0.07619 | 0.07119 | 0.92542 | 20 | EDGE<0.1 PARAMS=20 RAW-EX=0.16 SELF_REVIEW |
| 480 | topological_risk_parity.py | PENDING† | 中 | 0.80964 | 0.67333 | 0.82048 | 0.14222 | 0.13837 | 1.20453 | 2 | <=BENCH SELF_REVIEW |
| 481 | optimal_portfolio_construction_a_reinfor.py | INVALID | 已作废 | 0.69073 | 0.55878 | 0.70683 | 0.11802 | 0.12761 | 0.50956 | 3 | <=BENCH SELF_REVIEW |
| 482 | dynamic_inclusion_and_bounded_multi_fact.py | INVALID | 已作废 | 0.73349 | 0.65334 | 0.72124 | 0.10711 | 0.10756 | 0.51330 | 8 | EDGE<0.1 PARAMS=8 SELF_REVIEW |
| 483 | wasserstein_penalisation_as_an_endogenou.py | INVALID | 已作废 | 0.79807 | 0.71572 | 0.80335 | 0.11596 | 0.12669 | 0.76359 | 1 | <=BENCH SELF_REVIEW |
| 484 | nonlinear_shrinkage_for_higher_moments_e.py | INVALID | 已作废 | 0.80876 | 0.71216 | 0.94454 | 0.10033 | 0.15042 | 0.67304 | 2 | FIXED_STOCK_LIST(22) <=BENCH SELF_REVIEW |
| 487 | conditional_value_at_risk_under_reward_p.py | INVALID | 已作废 | 0.92207 | 0.78528 | 0.79891 | 0.13693 | 0.13897 | 0.88432 | 6 | FIXED_STOCK_LIST(13) SELF_REVIEW |
| 490 | noise_proofing_universal_portfolio_shrin.py | INVALID | 已作废 | 0.89725 | 0.71857 | 0.82023 | 0.12944 | 0.09326 | 0.66876 | 6 | EDGE<0.1 RAW-EX=0.18 SELF_REVIEW |
| 491 | topological_risk_parity.py | INVALID | 已作废 | 0.63276 | 0.50941 | 0.77176 | 0.11803 | 0.14852 | 0.90329 | 8 | <=BENCH PARAMS=8 SELF_REVIEW |
| 492 | optimal_portfolio_construction_a_reinfor.py | PENDING† | 中 | 0.89927 | 0.80761 | 0.83280 | 0.12962 | 0.12486 | 0.69189 | 4 | EDGE<0.1 SELF_REVIEW |
| 494 | wasserstein_penalisation_as_an_endogenou.py | INVALID | 已作废 | 0.78234 | 0.69602 | 0.79061 | 0.10775 | 0.11812 | 0.64315 | 7 | <=BENCH SELF_REVIEW |
| 497 | interpretable_allocation_and_model_predi.py | INVALID | 已作废 | 0.72293 | 0.61235 | 0.84539 | 0.10847 | 0.13897 | 0.07551 | 6 | FIXED_STOCK_LIST(28) <=BENCH SELF_REVIEW |
| 500 | dynamic_portfolio_optimization_under_cva.py | INVALID | 已作废 | 0.63471 | 0.49646 | 0.68238 | 0.05157 | 0.11930 | 0.51170 | 6 | <=BENCH SELF_REVIEW |
| 501 | nested_clustered_optimization_is_one_end.py | INVALID | 已作废 | 0.80699 | 0.71622 | 0.80271 | 0.10226 | 0.12719 | 0.55512 | 8 | EDGE<0.1 PARAMS=8 SELF_REVIEW |
| 503 | risk_limited_asset_allocation_with_a_bud.py | INVALID | 已作废 | 0.67826 | 0.48656 | 0.84309 | 0.04265 | 0.13907 | 0.93510 | 4 | <=BENCH RAW-EX=0.19 SELF_REVIEW |
| 504 | exploratory_mean_variance_with_jumps_an.py | PENDING† | **中（深审）** | 0.74317 | 0.52181 | 0.64282 | 0.05658 | 0.10183 | 0.72879 | 9 | PARAMS=9 RAW-EX=0.22 SELF_REVIEW |
| 505 | competitive_optimal_portfolio_selection.py | INVALID | 已作废 | 0.61693 | 0.55370 | 0.63427 | 0.10611 | 0.10740 | 0.81519 | 7 | <=BENCH SELF_REVIEW |
| 509 | beyond_de_prado_and_cotton_hierarchical.py | INVALID | 已作废 | 0.65989 | 0.56664 | 0.60405 | 0.07687 | 0.06400 | 0.72834 | 6 | EDGE<0.1 SELF_REVIEW |
| 510 | some_general_results_on_risk_budgeting_p.py | INVALID | 已作废 | 0.85751 | 0.66991 | 0.81885 | 0.05604 | 0.06128 | 0.76221 | 4 | EDGE<0.1 RAW-EX=0.19 SELF_REVIEW |
| 511 | dynamic_portfolio_optimization_under_cva.py | PENDING† | 中 | 0.67811 | 0.53615 | 0.84849 | 0.05417 | 0.14393 | 0.64271 | 6 | <=BENCH SELF_REVIEW |
| 512 | nested_clustered_optimization_is_one_end.py | INVALID | 已作废 | 0.80916 | 0.72206 | 0.84839 | 0.10669 | 0.14532 | 0.63624 | 7 | <=BENCH SELF_REVIEW |
| 514 | risk_limited_asset_allocation_with_a_bud.py | PENDING† | 中 | 0.66084 | 0.51815 | 0.84808 | 0.05257 | 0.14391 | 0.57200 | 6 | <=BENCH SELF_REVIEW |
| 520 | beyond_de_prado_and_cotton_hierarchical.py | INVALID | 已作废 | 0.47347 | 0.39523 | 0.76418 | 0.06190 | 0.08285 | 0.57774 | 6 | <=BENCH SELF_REVIEW |
| 522 | asset_allocation_using_a_markov_process.py | INVALID | 已作废 | 0.92080 | 0.75023 | 0.82872 | 0.10762 | 0.09012 | 0.58588 | 6 | EDGE<0.1 RAW-EX=0.17 SELF_REVIEW |
| 528 | schur_complementary_allocation_a_unifica.py | INVALID | 已作废 | 0.65853 | 0.52692 | 0.77101 | 0.05682 | 0.08129 | 0.71264 | 7 | <=BENCH SELF_REVIEW |
| 532 | robust_enhanced_index_tracking_portfolio.py | INVALID | 已作废 | 1.27472 | 1.18732 | 0.78313 | 0.24265 | 0.13014 | 1.25578 | 6 | FIXED_STOCK_LIST(19) SELF_REVIEW |
| 533 | special_markowitz_thermodynamic_formalis.py | INVALID | 已作废 | 0.79796 | 0.72644 | 0.84886 | 0.12635 | 0.14405 | 0.76628 | 8 | <=BENCH PARAMS=8 SELF_REVIEW |
| 534 | portfolio_diversification_and_concentrat.py | INVALID | 已作废 | 0.93031 | 0.80167 | 0.82662 | 0.08857 | 0.08748 | 0.62984 | 8 | PARAMS=8 SELF_REVIEW |
| 535 | shrinkage_estimators_for_mean_and_covari.py | PENDING† | 中 | 0.75322 | 0.61594 | 0.79820 | 0.09410 | 0.11667 | 0.92225 | 5 | <=BENCH SELF_REVIEW |
| 537 | hierarchical_minimum_variance_portfolios.py | INVALID | 已作废 | 0.77367 | 0.68178 | 0.79958 | 0.10022 | 0.12614 | 0.59692 | 4 | <=BENCH SELF_REVIEW |
| 538 | mirror_descent_algorithms_for_risk_budge.py | PENDING† | **中（深审）** | 1.07916 | 0.94947 | 1.13020 | 0.09927 | 0.11737 | 1.05502 | 4 | <=BENCH SELF_REVIEW |
| 539 | schur_complementary_allocation_a_unifica.py | INVALID | 已作废 | 0.78549 | 0.62630 | 0.72636 | 0.06384 | 0.06612 | 0.80002 | 7 | EDGE<0.1 RAW-EX=0.16 SELF_REVIEW |
| 541 | entropy_regularization_under_no_shorting.py | INVALID | 已作废 | 0.87480 | 0.78036 | 0.92042 | 0.11185 | 0.07907 | 0.99851 | 7 | <=BENCH SELF_REVIEW |
| 543 | robust_enhanced_index_tracking_portfolio.py | PENDING† | **高（深审）** | 1.26847 | 1.18048 | 0.78233 | 0.23921 | 0.12624 | 1.24443 | 8 | FIXED_STOCK_LIST(19) PARAMS=8 SELF_REVIEW |
| 544 | special_markowitz_thermodynamic_formalis.py | PENDING† | 中 | 0.76409 | 0.69359 | 0.80273 | 0.12152 | 0.12592 | 0.73769 | 6 | <=BENCH SELF_REVIEW |
| 545 | portfolio_diversification_and_concentrat.py | INVALID | 已作废 | 0.93638 | 0.80774 | 0.82837 | 0.08921 | 0.08769 | 0.74111 | 6 | SELF_REVIEW |
| 546 | generalizing_markowitz_portfolio_optimiz.py | PENDING† | 中 | 0.81131 | 0.74898 | 0.84006 | 0.15251 | 0.12570 | 0.81619 | 8 | <=BENCH PARAMS=8 SELF_REVIEW |
| 547 | generalizing_markowitz_portfolio_optimiz.py | PENDING† | 中 | 0.80758 | 0.73993 | 0.75033 | 0.14060 | 0.12310 | 0.80496 | 6 | EDGE<0.1 SELF_REVIEW |
| 548 | entropic_value_at_risk_portfolio_optimiz.py | PENDING† | 中 | 0.60555 | 0.48163 | 0.56789 | 0.07710 | 0.08650 | 0.62681 | 6 | EDGE<0.1 SELF_REVIEW |
| 549 | drawdown_risk_beyond_brownian_motion_a_m.py | PENDING† | 中 | 0.63808 | 0.53550 | 0.83905 | 0.07247 | 0.11996 | 0.64040 | 8 | <=BENCH PARAMS=8 SELF_REVIEW |
| 551 | squeezed_covariance_matrix_estimation_an.py | INVALID | 已作废 | 0.93408 | 0.87021 | 0.83663 | 0.15095 | 0.13645 | 0.85729 | 7 | FIXED_STOCK_LIST(21) EDGE<0.1 SELF_REVIEW |
| 552 | a_novel_robust_mixed_integer_linear_prog.py | INVALID | 已作废 | 0.88364 | 0.75856 | 0.80292 | 0.16915 | 0.14763 | 1.26533 | 7 | FIXED_STOCK_LIST(26) EDGE<0.1 SELF_REVIEW |
| 553 | large_scale_portfolio_optimization_probl.py | INVALID | 已作废 | 0.98097 | 0.92795 | 0.90324 | 0.25689 | 0.14136 | 0.98571 | 8 | FIXED_STOCK_LIST(28) EDGE<0.1 PARAMS=8 SELF_REVIEW |
| 560 | drawdown_risk_beyond_brownian_motion_a_m.py | PENDING† | 中 | 0.67190 | 0.58042 | 0.67392 | 0.08084 | 0.12127 | 0.90343 | 7 | <=BENCH SELF_REVIEW |
| 574 | objective_and_subjective_entropy_measure.py | PENDING | 未审（高） | 0.52474 | 0.42400 | 0.85217 | 0.06354 | 0.13941 | 0.59236 | 7 | <=BENCH SELF_REVIEW |
| 577 | objective_and_subjective_entropy_measure.py | PENDING | 未审（高） | 0.19115 | 0.11114 | 0.81536 | 0.01813 | 0.13275 | 0.46924 | 7 | <=BENCH SELF_REVIEW |
| 578 | are_three_matrices_all_you_need_to_beat.py | PENDING | 未审（高） | 0.89290 | 0.76071 | 0.90503 | 0.10725 | 0.14784 | 0.77699 | 6 | <=BENCH SELF_REVIEW |
| 579 | are_three_matrices_all_you_need_to_beat.py | PENDING | 未审（高） | 1.03648 | 0.83160 | 0.88207 | 0.13790 | 0.17100 | 0.61873 | 4 | RAW-EX=0.20 SELF_REVIEW |
| 580 | anticipatory_portfolio_optimization.py | PENDING | 未审（高） | 0.67871 | 0.60661 | 0.84700 | 0.10748 | 0.13983 | 0.39910 | 7 | <=BENCH SELF_REVIEW |
| 581 | asymmetric_nonlinear_return_extrapolatio.py | PENDING | 未审（高） | 0.72454 | 0.62338 | 0.75807 | 0.08278 | 0.08128 | 0.77906 | 7 | <=BENCH SELF_REVIEW |
| 582 | the_geometry_of_higher_order_modern_port.py | PENDING | 未审（高） | 0.77622 | 0.65157 | 0.96600 | 0.07153 | 0.10353 | 0.87967 | 6 | <=BENCH SELF_REVIEW |
| 583 | anticipatory_portfolio_optimization.py | PENDING | 未审（高） | 0.74604 | 0.65102 | 0.74887 | 0.12266 | 0.11896 | 0.55914 | 7 | <=BENCH SELF_REVIEW |
| 584 | asymmetric_nonlinear_return_extrapolatio.py | PENDING | 未审（高） | 0.89100 | 0.79099 | 0.75769 | 0.10479 | 0.08166 | 0.78711 | 9 | PARAMS=9 SELF_REVIEW |
| 585 | the_geometry_of_higher_order_modern_port.py | PENDING | 未审（高） | 0.92439 | 0.77895 | 0.67588 | 0.07416 | 0.12173 | 0.90605 | 5 | SELF_REVIEW |
| 586 | bayesian_portfolio_optimization_by_predi.py | PENDING | 未审（高） | 0.67369 | 0.52273 | 0.67539 | 0.07070 | 0.06298 | 0.80177 | 4 | <=BENCH RAW-EX=0.15 SELF_REVIEW |
| 587 | bayesian_portfolio_optimization_by_predi.py | PENDING | 未审（高） | 1.06273 | 0.90152 | 0.76280 | 0.10118 | 0.07581 | 1.13879 | 4 | RAW-EX=0.16 SELF_REVIEW |
| 588 | signed_network_models_for_portfolio_opti.py | PENDING | 未审（高） | 0.75543 | 0.68291 | 0.85685 | 0.11676 | 0.14715 | 0.64865 | 7 | <=BENCH SELF_REVIEW |
| 589 | conformal_kelly_when_marginal_coverage_t.py | PENDING | 未审（高） | 0.95954 | 0.84851 | 0.79437 | 0.14547 | 0.11654 | 0.69876 | 7 | SELF_REVIEW |
| 590 | deeparies_adaptive_rebalancing_interval.py | PENDING | 未审（高） | 0.99016 | 0.83230 | 0.85733 | 0.07437 | 0.14724 | 0.64928 | 7 | RAW-EX=0.16 SELF_REVIEW |
| 609 | regime_adaptive_continual_learning_for_p.py | PENDING | 未审（高） | 0.90114 | 0.76563 | 0.80803 | 0.09124 | 0.05528 | 0.95652 | 6 | EDGE<0.1 SELF_REVIEW |
| 617 | path_portfolio_optimization_defect_lift.py | PENDING | 未审（高） | 0.50439 | 0.36516 | 0.74603 | 0.05440 | 0.07026 | 0.01202 | 5 | <=BENCH SELF_REVIEW |
| 623 | dynamic_causal_portfolio_choice_hedging.py | PENDING | 未审（高） | 0.86398 | 0.74033 | 0.69220 | 0.09071 | 0.06846 | 1.15329 | 7 | SELF_REVIEW |
| 625 | portfolio_choice_with_competing_precauti.py | PENDING | 未审（高） | 0.71672 | 0.59532 | 0.68029 | 0.06963 | 0.07489 | 0.79534 | 6 | EDGE<0.1 SELF_REVIEW |
| 649 | dynamic_factor_models_with_forward_looki.py | PENDING | 未审（高） | 0.67849 | 0.56891 | 0.72237 | 0.07309 | 0.06550 | 0.34762 | 7 | <=BENCH SELF_REVIEW |
| 653 | risk_budgeting_portfolios_from_simulatio.py | PENDING | 未审（高） | 0.70026 | 0.54859 | 0.70180 | 0.05902 | 0.07215 | 0.76265 | 6 | <=BENCH RAW-EX=0.15 SELF_REVIEW |
| 656 | risk_budgeting_portfolios_from_simulatio.py | PENDING | 未审（高） | 0.84670 | 0.70574 | 0.74349 | 0.07317 | 0.07821 | 0.93331 | 6 | SELF_REVIEW |
| 658 | market_adaptive_ratio_for_portfolio_mana.py | PENDING | 未审（高） | 0.71881 | 0.61485 | 0.96126 | 0.08183 | 0.08976 | 0.61564 | 7 | <=BENCH SELF_REVIEW |
| 659 | market_adaptive_ratio_for_portfolio_mana.py | PENDING | 未审（高） | 0.60880 | 0.51759 | 0.94550 | 0.07636 | 0.10229 | 0.50198 | 7 | <=BENCH SELF_REVIEW |
| 667 | dynamic_factor_analysis_of_price_movemen.py | PENDING | 未审（高） | 0.83617 | 0.76185 | 0.84402 | 0.13455 | 0.13925 | 0.73537 | 4 | <=BENCH SELF_REVIEW |
| 668 | dynamic_mean_variance_asset_allocation_i.py | PENDING | 未审（高） | 0.94658 | 0.79307 | 0.91463 | 0.10176 | 0.09118 | 0.82380 | 5 | EDGE<0.1 RAW-EX=0.15 SELF_REVIEW |
| 671 | high_dimensional_covariance_matrix_estim.py | PENDING | 未审（高） | 0.57208 | 0.16341 | 0.76647 | 0.02745 | 0.09878 | 0.36873 | 5 | <=BENCH RAW-EX=0.41 SELF_REVIEW |
| 672 | randomized_signature_methods_in_optimal.py | PENDING | 未审（高） | 0.58478 | 0.46454 | 0.63683 | 0.06017 | 0.06466 | 1.05777 | 6 | <=BENCH SELF_REVIEW |
| 673 | a_new_behavioral_model_for_portfolio_sel.py | PENDING | 未审（高） | 0.73920 | 0.68319 | 0.79285 | 0.14947 | 0.12484 | 0.74122 | 6 | <=BENCH SELF_REVIEW |
| 674 | optimal_pair_trading_consumption_investm.py | PENDING | 未审（高） | -0.2925 | -1.0097 | 0.44965 | -0.0049 | 0.08385 | -0.3396 | 7 | <=BENCH RAW-EX=0.72 SELF_REVIEW |
| 675 | randomized_signature_methods_in_optimal.py | PENDING | 未审（高） | 0.58000 | 0.48019 | 0.75297 | 0.07051 | 0.08474 | 0.55831 | 7 | <=BENCH SELF_REVIEW |
| 676 | a_new_behavioral_model_for_portfolio_sel.py | PENDING | 未审（高） | 0.68758 | 0.60595 | 0.65760 | 0.10339 | 0.05442 | 0.98634 | 7 | EDGE<0.1 SELF_REVIEW |
| 677 | optimal_pair_trading_consumption_investm.py | PENDING | 未审（高） | -0.3375 | -1.5921 | 0.91709 | -0.0037 | 0.13560 | -0.0573 | 6 | <=BENCH RAW-EX=1.25 SELF_REVIEW |
| 681 | dynamic_portfolio_selection_for_nonlinea.py | PENDING | 未审（高） | 0.79027 | 0.66690 | 0.84406 | 0.07715 | 0.13924 | 0.80650 | 7 | <=BENCH SELF_REVIEW |
| 682 | optimal_portfolio_with_ratio_type_period.py | PENDING | 未审（高） | 0.75880 | 0.65744 | 0.75259 | 0.08891 | 0.06564 | 0.82166 | 6 | EDGE<0.1 SELF_REVIEW |
| 692 | dynamic_cvar_portfolio_construction_with.py | PENDING | 未审（高） | 0.83451 | 0.74913 | 0.85688 | 0.11259 | 0.14716 | 0.65243 | 12 | <=BENCH PARAMS=12 SELF_REVIEW |
| 701 | dependency_network_based_portfolio_desig.py | PENDING | 未审（高） | 1.05686 | 0.85922 | 0.88767 | 0.16793 | 0.14284 | 0.87847 | 5 | FIXED_STOCK_LIST(15) RAW-EX=0.20 SELF_REVIEW |
| 706 | sparse_index_tracking_simultaneous_asset.py | PENDING | 未审（高） | 0.89446 | 0.80923 | 0.90894 | 0.14517 | 0.14744 | 0.87589 | 12 | <=BENCH PARAMS=12 SELF_REVIEW |
| 708 | doubly_robust_mean_cvar_portfolio.py | PENDING | 未审（高） | 0.61746 | 0.30436 | 1.03291 | 0.02948 | 0.12033 | 0.37764 | 5 | <=BENCH RAW-EX=0.31 SELF_REVIEW |
| 713 | behavioral_probability_weighting_and_por.py | PENDING | 未审（高） | 0.43492 | 0.11843 | 0.91761 | 0.05037 | 0.12657 | 0.35010 | 6 | FIXED_STOCK_LIST(16) <=BENCH RAW-EX=0.32 SELF_REVIEW |
| 716 | behavioral_probability_weighting_and_por.py | PENDING | 未审（高） | 0.82066 | 0.71822 | 0.80947 | 0.11002 | 0.12516 | 0.61041 | 14 | EDGE<0.1 PARAMS=14 SELF_REVIEW |
| 718 | an_analytic_solution_for_asset_allocatio.py | PENDING | 未审（高） | 0.89060 | 0.76859 | 0.77369 | 0.08883 | 0.08653 | 0.90092 | 7 | SELF_REVIEW |
| 719 | an_analytic_solution_for_asset_allocatio.py | PENDING | 未审（高） | 0.85831 | 0.73065 | 0.84512 | 0.08700 | 0.13911 | 1.07675 | 7 | EDGE<0.1 SELF_REVIEW |
| 720 | kendall_correlation_coefficients_for_por.py | PENDING | 未审（高） | 0.59702 | 0.33559 | 0.71718 | 0.02939 | 0.08317 | 0.14119 | 6 | <=BENCH RAW-EX=0.26 SELF_REVIEW |
| 721 | conformal_predictive_portfolio_selection.py | PENDING | 未审（高） | 0.79936 | 0.65651 | 0.81859 | 0.09048 | 0.13521 | 0.71491 | 6 | <=BENCH SELF_REVIEW |
| 800 | kellyboost_growth_optimal_portfolio_cons.py | PENDING | 未审（高） | 0.53992 | 0.45134 | 0.85843 | 0.07195 | 0.14124 | 0.62253 |  | <=BENCH SELF_REVIEW |
| 802 | downside_risk_reduction_using_regime_swi.py | PENDING | 未审（高） | 0.65307 | 0.51476 | 0.63069 | 0.07370 | 0.10898 | 0.68504 |  | EDGE<0.1 SELF_REVIEW |
| 803 | cast_a_cross_asset_state_space_trading_s.py | PENDING | 未审（高） | -0.5532 | -0.6779 | 0.79121 | -0.0520 | 0.13035 | -0.4988 |  | <=BENCH SELF_REVIEW |
| 804 | at_risk_transformation_for_u_s_recession.py | PENDING | 未审（高） | 0.53498 | 0.43218 | 0.65461 | 0.07272 | 0.11022 | 0.51164 |  | <=BENCH SELF_REVIEW |
| 807 | rethinking_portfolio_risk_forecasting_vo.py | PENDING | 未审（高） | 0.82619 | 0.72738 | 0.89201 | 0.12333 | 0.14633 | 0.79711 |  | <=BENCH SELF_REVIEW |
| 808 | cost_sensitive_online_window_size_select.py | PENDING | 未审（高） | 0.46450 | 0.36108 | 0.85679 | 0.04765 | 0.14713 | 0.66612 |  | <=BENCH SELF_REVIEW |
| 810 | sequential_portfolio_selection_under_lat.py | PENDING | 未审（高） | 0.89243 | 0.78359 | 0.90093 | 0.10023 | 0.09181 | 0.95312 |  | <=BENCH SELF_REVIEW |
| 811 | deep_declarative_risk_budgeting_portfoli.py | PENDING | 未审（高） | 0.98871 | 0.90642 | 0.77370 | 0.04983 | 0.05951 | 1.12091 |  | SELF_REVIEW |
| 813 | rachev_ratio_portfolio_optimization_with.py | PENDING | 未审（高） | 0.44078 | 0.29075 | 0.63203 | 0.03785 | 0.06336 | 0.18208 |  | <=BENCH RAW-EX=0.15 SELF_REVIEW |
| 814 | high_order_universal_portfolios.py | PENDING | 未审（高） | 0.81590 | 0.65833 | 0.81666 | 0.07801 | 0.07808 | 1.23633 |  | <=BENCH RAW-EX=0.16 SELF_REVIEW |
| 816 | mean_variance_portfolio_selection_in_lon.py | PENDING | 未审（高） | 0.62043 | 0.51503 | 0.83368 | 0.07261 | 0.10258 | 0.56207 |  | <=BENCH SELF_REVIEW |
| 817 | improving_portfolio_optimization_results.py | PENDING | 未审（高） | 0.74300 | 0.67294 | 0.84417 | 0.12310 | 0.13926 | 0.69569 |  | <=BENCH SELF_REVIEW |
| 818 | generalized_exponentiated_gradient_algor.py | PENDING | 未审（高） | 0.84994 | 0.74406 | 0.84232 | 0.19830 | 0.14556 | 1.01434 |  | EDGE<0.1 SELF_REVIEW |
| 820 | return_prediction_for_mean_variance_port.py | PENDING | 未审（高） | 0.54092 | 0.45325 | 0.78047 | 0.08562 | 0.12962 | 0.36155 |  | <=BENCH SELF_REVIEW |
| 821 | hopfield_networks_for_asset_allocation.py | PENDING | 未审（高） | 0.70013 | 0.57509 | 0.79971 | 0.07593 | 0.07809 | 0.64830 |  | <=BENCH SELF_REVIEW |
