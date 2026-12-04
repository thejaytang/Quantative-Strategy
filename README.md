# Quantative-Strategy

**研究用途，非投资建议（Research only, not investment advice）。** 本仓库任何策略进入投资系统前须另经 Gatekeeper 审查。不含下单或券商接口代码，只用免费公开数据，不含第三方原始价格文件。自 2026-11-27 起新收录策略在入库前的审查为作者（Codex）自审，不是独立第三方审查；此前已收录策略曾经过非作者审查。

**独立审阅提示（截至 2026-12-04）：** 五轮独立审阅（逐个审阅 108 个策略、独立复现 21 个）没有发现任何策略对同池等权或 SPY 的领先在多重检验校正后仍然显著。库级试验数约 3140，零技能下 16 年样本的期望最大超额 Sharpe 约 0.89。下表“全样本 Sharpe”是作者回测的**原始** Sharpe（未扣无风险利率，也未与基准比较），不是超额收益，不构成任何收益预期。

**数据说明：** 行情快照不在本仓库；Yahoo 复权价会被事后修订（独立重跑出现过 3.4e-4 量级的差异），因此重新运行得到的数字可能与文件头记录略有出入。

每个策略一个文件：`strategies/<编号>_<名称>.py`，一条命令运行：`python strategies/<文件>.py`（依赖见 requirements.txt）。文件头写明数据源与抓取时间、样本期、IS/OOS 划分、成本与滑点、信号滞后、复权口径、幸存者偏差说明、尝试的参数组合数，以及在记录的 commit 上实际运行得到的关键数字（backtest reproduced）。收录条件：真实运行、确有交易、无同收盘成交前视、Codex 自审 PASS（进入本仓库前的审查为作者自审，不是独立第三方审查）、单文件复跑与审查时结果一致。

**关于 `broker_check.py` 与 `test_broker_check.py`（commit 95270cd 起收录，仅供参考）：** 这是内部的下单前检查器，用于扫描策略文件中的券商接口、网络或下单相关代码；它本身不下单、不连接任何券商。`test_broker_check.py` 中硬编码了作者本机路径 `/workspace/quant_repo_staging`，不可直接移植或在其他环境原样运行。两个文件按原样保留，仅供参考，不属于策略运行所需依赖；后续提交不再新增检查器或测试文件。

*Note: `broker_check.py` and `test_broker_check.py` are an internal pre-trade checker kept for reference only. The test hard-codes the local path `/workspace/quant_repo_staging` and is not portable as is.*

本表由文件实际内容生成（2026-11-27 21:29 Europe/Oslo），见下表（accepted + origin accepted kept）。

| 文件 | 作者 | 代码 commit | 全样本 Sharpe | 全样本 CAGR |
|---|---|---|---|---|
| strategies/514_risk_limited_asset_allocation_with_a_bud.py | Codex | 5df80ea472 | 0.6608472010901224 | 0.052573156425622214 |
| strategies/538_mirror_descent_algorithms_for_risk_budge.py | Codex | 5df80ea472 | 1.0791687893517397 | 0.09927088301658604 |
| strategies/455_hierarchical_risk_parity_for_portfolio_a.py | Codex | fc4032f1dc | 0.25327656512931895 | 0.03190383664914931 |
| strategies/457_cleaning_correlation_matrices_with_exter.py | Codex | fc4032f1dc | 0.9099819827776527 | 0.02626628471672099 |
| strategies/472_breaking_the_trend_how_to_avoid_cherry_p.py | Codex | fc4032f1dc | 0.8201357043332782 | 0.0416970442905884 |
| strategies/480_topological_risk_parity.py | Codex | fc4032f1dc | 0.8096455143944183 | 0.142227290925115 |
| strategies/535_shrinkage_estimators_for_mean_and_covari.py | Codex | fc4032f1dc | 0.7532230751823523 | 0.09410913670840992 |
| strategies/543_robust_enhanced_index_tracking_portfolio.py | Codex | fc4032f1dc | 1.2684719847129582 | 0.23921713918638687 |
| strategies/544_special_markowitz_thermodynamic_formalis.py | Codex | fc4032f1dc | 0.7640949051797069 | 0.12152354741167992 |
| strategies/546_generalizing_markowitz_portfolio_optimiz.py | Codex | fc4032f1dc | 0.8113127385091321 | 0.15251232621073885 |
| strategies/547_generalizing_markowitz_portfolio_optimiz.py | Codex | fc4032f1dc | 0.8075847136548383 | 0.14060266781900777 |
| strategies/548_entropic_value_at_risk_portfolio_optimiz.py | Codex | fc4032f1dc | 0.6055526110249723 | 0.07710121425323506 |
| strategies/100_etf_asset_momentum_corr_hedge.py | Codex | c71364ad99 | 0.590749534227566 | 0.07218221248997536 |
| strategies/101_correlated_stress_reversal.py | Codex | 10f8238200 | -0.4528647975895032 | -0.040200837249976584 |
| strategies/102_alt_etf_short_term_reversal.py | Codex | 3140bbcffa | -4.850826308066646 | -0.1832096548612029 |
| strategies/103_breaking_bad_trends.py | Codex | ed11995234 | 0.24156559048879273 | 0.011219751158929592 |
| strategies/105_factor_momentum_style_etf.py | Codex | e45e81ae3a | 0.7670643508346912 | 0.11463689309321756 |
| strategies/106_low_ivol_low_max.py | Codex | 10f8238200 | 0.8198976625975141 | 0.1152196820035738 |
| strategies/107_illiquidity_premium_amihud.py | Codex | da9754ee51 | 0.7839042842398569 | 0.15778681683311424 |
| strategies/110_cointegration_etf_pairs.py | Codex | ad594150a0 | -1.9086957510381422 | -0.0066972690980858784 |
| strategies/112_regime_switching_pairs.py | Codex | ad594150a0 | -0.2205187803621582 | -0.005553293487243871 |
| strategies/122_stock_bond_correlation_regime.py | Codex | ad594150a0 | 1.0099163972519734 | 0.10282929099397098 |
| strategies/124_dollar_safe_haven_reversal.py | Codex | 10f8238200 | -0.278935429402221 | -0.010816713521787924 |
| strategies/125_liquidity_risk_indicator_timing.py | Codex | ad594150a0 | 0.9392801869667401 | 0.092108548038075 |
| strategies/126_hmm_regime_allocation.py | Codex | ad594150a0 | 0.9421612030950982 | 0.10710208722331305 |
| strategies/129_ml_etf_trend_vs_oscillation.py | Codex | ad594150a0 | -0.1633159490129353 | -0.00856614180659876 |
| strategies/130_ml_risk_budget_allocation.py | Codex | ad594150a0 | 0.8004610178300348 | 0.05922868384241897 |
| strategies/148_decomposing_momentum.py | Codex | 2b23c5bbf7 | 0.8720364930091413 | 0.20916162811949102 |
| strategies/157_skew_path_dependent_vol.py | Codex | 498f8135d2 | 0.697460500588218 | 0.09150872373465474 |
| strategies/165_retail_signal_failure.py | Codex | 2b23c5bbf7 | 0.43541324492441674 | 0.05075523692537032 |
| strategies/167_bayesian_cointegration_lowvol.py | Codex | 2b23c5bbf7 | -0.19791642317160424 | -0.01419780064634768 |
| strategies/179_crude_oil_news_sentiment.py | Codex | 10f8238200 | -0.2457468465858118 | -0.030724431650478 |
| strategies/183_safe_asset_dollar_cycle.py | Codex | 2b23c5bbf7 | 0.1397995385765699 | 0.004613464128480738 |
| strategies/185_gold_month_seasonality.py | Codex | 2b23c5bbf7 | 0.7807274675730697 | 0.062351172766873075 |
| strategies/187_midterm_cycle.py | Codex | 92e75bea82 | 0.5276164995401547 | 0.03806831979746761 |
| strategies/191_shap_quantile_sector_allocation.py | Codex | 2b23c5bbf7 | 0.4696202287092069 | 0.05901278586658676 |
| strategies/192_downside_upside_rv_forecast.py | Codex | 2b23c5bbf7 | 0.5860331533877041 | 0.04621676334252989 |
| strategies/194_breaking_beta_defensive.py | Codex | 10f8238200 | 0.7668802709220355 | 0.10356713253459682 |
| strategies/195_century_reversals_volatility.py | Codex | 10f8238200 | 0.26694943743596733 | 0.018967890521761177 |
| strategies/199_pca_stat_arb.py | Codex | 92e75bea82 | 0.2546514486659549 | 0.014364586479493235 |
| strategies/303_timing_moving_average_distance.py | Codex | 14eecadd0b | 0.4586740593305042 | 0.07523509455182698 |
| strategies/304_unintended_consequences_rebalancing.py | Codex | 2b23c5bbf7 | 0.8171238877819083 | 0.09014626117652913 |
| strategies/305_price_discovery_or_overreaction.py | Codex | 7f58470906 | -1.0653912895778344 | -0.027053797736966922 |
| strategies/307_common_idiosyncratic_quantile_factors.py | Codex | dfc503a96c | 0.09606686676127542 | 0.004632679142801965 |
| strategies/309_intangible_value_sixth_factor.py | Codex | da9754ee51 | 0.6804882022326363 | 0.10265342924479492 |
| strategies/312_cost_access_understanding_price.py | Codex | 2b23c5bbf7 | -0.9523822221196712 | -0.043607644709638405 |
| strategies/314_statistical_proxy_based_meanreverting.py | Codex | 2b23c5bbf7 | -0.4590101262621272 | -0.023263609116357276 |
| strategies/316_hidden_cost_etf_investing.py | Codex | da9754ee51 | -11.78031511310225 | -0.11162230404518114 |
| strategies/317_trendbreaks_persistence_closedend_fund.py | Codex | 2b23c5bbf7 | -0.014750860045009091 | -0.0003613816756397048 |
| strategies/323_information_transmission_across_tail.py | Codex | 2585fac6f6 | 0.18281176874662353 | 0.0015919214787900593 |
| strategies/328_are_investors_really_moonstruck.py | Codex | b9dcd3d64e | 0.11378870437459518 | 0.006493183456579565 |
| strategies/336_saoftrl_novel_adaptive_algorithmic.py | Codex | 3140bbcffa | 0.9829686247958807 | 0.11517988658790612 |
| strategies/337_adaptive_eventdriven_labeling_multiscale.py | Codex | c5088ecf80 | 0.24586500117894552 | 0.022129935252036992 |
| strategies/338_optimal_portfolio_using_factor.py | Codex | 10f8238200 | 0.6617808751579951 | 0.09403463821519598 |
| strategies/339_dancing_dynamic_rebalancing_mechanism.py | Codex | 3140bbcffa | 0.8542589301354799 | 0.09623018976702165 |
| strategies/341_monitoring_attention_inflation_news.py | Codex | 0ad743fb19 | 0.24769001759345974 | 0.014321528863530775 |
| strategies/350_continuous_timing_growth_defensive.py | Codex | 9102661980 | 0.9164034821773692 | 0.1728115110163706 |
| strategies/354_strategy.py | Codex | 4dbc1df0d2 | 0.1758253313432972 | 0.010438970679190307 |
| strategies/382_statistical_arbitrage_in_polish_equities.py | Codex | ea97bbcbc9 | 0.500628613686733 | 0.023135888068235744 |
| strategies/391_evolutionary_factor_searching_for_sparse.py | Codex | da9754ee51 | 0.9903968721257259 | 0.25587424645442103 |
| strategies/438_the_mathematics_of_heuristic_portfolio_o.py | Codex | f9ce9ed5a4 | 0.573210240682426 | 0.0343462522184903 |
| strategies/463_simple_dynamic_stock_bond_gold_portfolio.py | Codex | f9ce9ed5a4 | 0.9859305218392249 | 0.0686041912862605 |
| strategies/466_hierarchical_risk_parity_for_portfolio_a.py | Codex | da9754ee51 | 0.25202646099041437 | 0.03140765257653144 |
| strategies/492_optimal_portfolio_construction_a_reinfor.py | Codex | da9754ee51 | 0.89927754240382 | 0.1296232752782156 |
| strategies/504_exploratory_mean_variance_with_jumps_an.py | Codex | da9754ee51 | 0.7431772376620975 | 0.05658096575636318 |
| strategies/511_dynamic_portfolio_optimization_under_cva.py | Codex | 4ea0dd4e23 | 0.678115570051477 | 0.05417596316252293 |
| strategies/549_drawdown_risk_beyond_brownian_motion_a_m.py | Codex | f0c72714f0 | 0.6380887390535539 | 0.07247489420330977 |
| strategies/560_drawdown_risk_beyond_brownian_motion_a_m.py | Codex | dabba95798 | 0.6719090607841077 | 0.08084054202667357 |


Note on 511: the self-defined backtest helper previously named `execute_order()` was renamed to `apply_fill` (official re-run + Codex self-review). `broker_check` is now False. It was never a live or broker API. The approximately 1e-7 change in reported full-sample Sharpe (0.6781159099371227 → 0.678115570051477) comes from a different Yahoo Finance data snapshot (fetched 2026-11-27T11:05:24+00:00 vs 2026-11-27T08:00:04+00:00), not from the rename.

Note on 354: Gatekeeper passed the look-ahead fix at a code-level spot-check, so this file is in the accepted table. The code commit is 4dbc1df0d2. META flags were not hand-edited. False-positive reasons cite the official fix file sha256 566c9d806e59a7f085e28541d72875418e3193facb5dcd6f5c57cd0d3f371a11 (314 lines) and are recorded in DEEP_REVIEW_FINDINGS.md, together with a known limitation on the sources of ANNOUNCED_CLOSURES announcement dates (including when Juneteenth was first announced).


## 已收录后的深审发现

已推送到 origin/main 的策略不会改写历史提交。若之后的深审发现前视、数据或数字问题，文件保留为当时已发布的版本，并在新提交中列入 [DEEP_REVIEW_FINDINGS.md](DEEP_REVIEW_FINDINGS.md)。修复（如有）也只出现在新提交中。

| 文件 | 最新自审 | 问题类别 |
|---|---|---|
| strategies/501_nested_clustered_optimization_is_one_end.py | INVALID | 无独立非作者审查; 样本外为回顾性切分; 依赖完整历史与事后复权快照，无法还原逐日发布版本 |
| strategies/451_a_declining_cvar_glidepath_framework_for.py | INVALID | 无独立非作者审查; OOS 独立性有限（事后切分）; 固定代理存在幸存者选择偏差; 快照无法还原逐日发布与复权版本 |
| strategies/510_some_general_results_on_risk_budgeting_p.py | INVALID | 无独立非作者审查; 固定存续 ETF 池（幸存者偏差）; 样本外为事后切分; 固定数量结算依赖现金余量; 快照无法还原逐日发布版本 |
| strategies/452_simple_dynamic_stock_bond_gold_portfolio.py | INVALID | 无独立非作者审查; 固定存续 ETF 池（幸存者偏差）; 样本外为事后切分; 快照无法还原 ^IRX 逐次发布时间; PARAM_COMBOS_TRIED=1，缺乏邻域稳健性证据 |
| strategies/494_wasserstein_penalisation_as_an_endogenou.py | INVALID | 无独立非作者审查; 固定存续的九只 ETF 池（事后选择、幸存者偏差）; 样本外为事后切分; 快照无法还原逐日发布版本; PARAM_COMBOS_TRIED=7（含六个样本内变体）; 固定成交假设与现金约束 |
| strategies/533_special_markowitz_thermodynamic_formalis.py | INVALID | 无独立非作者审查; 固定九只行业 ETF 池与完整历史条件（幸存者及事后选池偏差）; 样本外为事后日期留出; 快照无法还原逐日到达或修订时间; 资金缓冲有失效边界，成交成本为固定假设 |
| strategies/484_nonlinear_shrinkage_for_higher_moments_e.py | INVALID | 无独立非作者审查; 事后固定 50 只大盘股池（幸存者及事后选池偏差，早期 GOOGL 类别映射缺口）; 仅复用论文目标函数，未实现论文的高阶矩非线性收缩与历史成分/退市处理; 样本外为事后日期留出; 快照无法还原逐日到达或修订时间; 结算对现金和成交假设敏感（固定 10 bps 摩擦，资金不足则整批中止） |
| strategies/476_conditional_value_at_risk_under_reward_p.py | INVALID | 无独立非作者审查; 样本外为事后日期留出（阈值亦取自论文对整段训练期的估计）; 固定存续 ETF 池存在选择与幸存者偏差; 快照无法还原逐日到达或修订时间; 收盘成交与现金可用性采用简化模型（固定 5 bps 摩擦，资金不足则整批中止） |
| strategies/432_revisiting_equity_bond_diversification_u.py | INVALID | 无独立非作者审查; 事后选池及存续偏差（六只基金取自回测后发布的论文）; 动态配置缺乏成交证据（1258 次信号均选 AOK 100%，全期仅 1 笔建仓，结果等同 AOK 买入持有）; 样本外为事后日期留出; 快照无法还原逐日到达或修订时间; 成交及资金约束是简化模型（固定 3 bps 摩擦，资金不足则整批中止） |
| strategies/505_competitive_optimal_portfolio_selection.py | INVALID | 无独立非作者审查; 固定九只 ETF 池依赖存续与完整行情（无退市处置，偏差方向和幅度未知）; 样本外为历史日期留出（参数首次锁定与首次查看样本外结果的时间无记录）; PARAM_COMBOS_TRIED=7（含六个样本内变体）; 快照无法还原逐日到达或修订时间; 成交与资金约束采用简化模型（固定 8 bps 摩擦，同一收盘结算，资金不足则整批中止） |
| strategies/539_schur_complementary_allocation_a_unifica.py | INVALID | 无独立非作者审查; 固定资产池存在幸存者与事后选池偏差; 样本外为事后留出段; 历史快照缺少逐时点版本; 执行对成交价跳变和现金余量敏感 |
| strategies/449_the_mathematics_of_heuristic_portfolio_o.py | INVALID | 无独立非作者审查; 基金池存在幸存者偏差与事后选样（八只全期存续基金，要求全期完整行情）; 主样本外结果继承事后选定窗口的样本内模拟持仓（在样本内结束时择窗，整个样本早于论文首次提交，属回顾性研究）; 复权行情缺少逐时点数据版本，结算模型简化（分数复权份额、按收盘价结算、固定滑点）; 现金不足会终止整次模拟（据作者自审 REVIEW_codex_self_r5.md sha256 dde616b3ee809dfbe6da340f285c7fc1875ed692fb5016ed422777bd23309444，非独立审查） |
| strategies/483_wasserstein_penalisation_as_an_endogenou.py | INVALID | 无独立非作者审查; 历史留出的事前冻结证据不足（持仓和现金跨 IS/OOS 分界连续）; 固定池和复权快照限制外推（全期必须有报价，缺价则整次回测中止，无清盘退出处理）; 成交模型简化（成本与滑点各 5 bp，各边合计 10 bp，含首次建仓，现金结余零收益，同次卖出净款可用）（据作者自审 REVIEW_codex_self_r4.md sha256 a8649314de76536f588fe4c4fa0d01d9c78f99f5fd610da5b60479da26942cff，非独立审查） |
| strategies/503_risk_limited_asset_allocation_with_a_bud.py | INVALID | 无独立非作者审查; 收盘结算的资金与流动性假设 |
| strategies/431_mitigating_return_drag_and_regime_whipsa.py | INVALID | 无独立非作者审查; 模拟执行依赖收盘成交及资金假设 |
| strategies/532_robust_enhanced_index_tracking_portfolio.py | INVALID | 无独立非作者审查; 事后固定股票池及幸存者偏差 |
| strategies/534_portfolio_diversification_and_concentrat.py | INVALID | 无独立非作者审查; 固定份额的资金与成交假设 |
| strategies/509_beyond_de_prado_and_cotton_hierarchical.py | INVALID | 无独立非作者审查; 成交和资金模型对价差与流动性变化覆盖有限 |
| strategies/520_beyond_de_prado_and_cotton_hierarchical.py | INVALID | 无独立非作者审查; 成交模型依赖现金缓冲和固定摩擦 |
| strategies/395_signature_based_optimal_execution_for_st.py | INVALID | 无独立非作者审查; 事后选对与幸存者偏差; 成交成本与资金约束有明确的模拟边界 |
| strategies/450_a_declining_cvar_glidepath_framework_for.py | INVALID | 无独立非作者审查; 收盘成交与资金模型 |
| strategies/551_squeezed_covariance_matrix_estimation_an.py | INVALID | 无独立非作者审查; 事后固定股票池（幸存者偏差）; 论文表 3 权重晚于样本终点; 收盘结算和容量假设有限 |
| strategies/481_optimal_portfolio_construction_a_reinfor.py | INVALID | 无独立非作者审查; 固定现金缓冲与全额收盘成交假设限制执行稳健性 |
| strategies/500_dynamic_portfolio_optimization_under_cva.py | INVALID | 无独立非作者审查; 固定 ETF 池的幸存者及事后选取偏差; 历史留出缺少规格冻结证据（论文晚于回测样本）; 复权快照与现金结算近似 |
| strategies/541_entropy_regularization_under_no_shorting.py | INVALID | 无独立非作者审查; 历史行情与成交假设限制外推 |
| strategies/459_entropic_value_at_risk_parity_for_temper.py | INVALID | 无独立非作者审查; 固定资产池存在幸存者偏差和事后选择偏差; 固定成本和收盘结算限制了结果的执行含义 |
| strategies/497_interpretable_allocation_and_model_predi.py | INVALID | 无独立非作者审查; 固定研究池存在幸存者偏差 |
| strategies/442_mitigating_return_drag_and_regime_whipsa.py | INVALID | 无独立非作者审查; 历史样本外与论文参数评估期重叠（独立锁参留出证据缺失）; 全期完整报价造成事后条件（固定池来自论文所列存续基金，缺少退市、清算、替换和停牌处理）; 执行模型对资金缺口和交易摩擦作了简化（同批净额结算，跳空致资金不足则整次回测中止，无成交量、价差或冲击模型，剩余现金收益为零）（据作者自审 REVIEW_codex_self_r5.md sha256 35ba5fccaf3d3a8b7e86a33aa0255991b5d9950e1b910be6ecb23b91143bc109，非独立审查） |
| strategies/022_sector_residual_statarb.py | INVALID | 无独立非作者审查; 事后选池与退市处理缺口; 样本外为事后切分; 成交及资金模型简化 |
| strategies/465_semivariance_and_semivolatility_in_portf.py | INVALID | 无独立非作者审查; 成交和现金取决于简化假设 |
| strategies/113_kalman_garch_pairs.py | INVALID | 无独立非作者审查; 固定存续配对限制结果的外推; 成交与资金约束为简化模型 |
| strategies/315_leveraged_funds_robust_replication.py | INVALID | 无独立非作者审查; 事后选池限制结论的适用范围 |
| strategies/545_portfolio_diversification_and_concentrat.py | INVALID | 无独立非作者审查; 固定资产池有幸存者偏差和事后选样; 复权行情与成交模型限制（事后抓取的复权快照无法重建每个信号时点可见的行情版本，按可分割复权单位和收盘价成交）; 样本外表现弱于同池等权（OOS 年化约 7.51% 对 9.56%，最大回撤约 -29.46% 对 -23.13%）（据作者自审 REVIEW_codex_self_r4.md sha256 616ba2c4a05c3ab290d56399c55dd35a069b3a326c2ae4258d06a3e05ce722f5，非独立审查） |
| strategies/552_a_novel_robust_mixed_integer_linear_prog.py | INVALID | 无独立非作者审查; 固定股票池存在幸存者偏差; 行情可得时点与 OOS 解释有限; 成交与异常行情采用简化规则 |
| strategies/461_breaking_the_trend_how_to_avoid_cherry_p.py | INVALID | 无独立非作者审查; 固定基金名单带来幸存者偏差 |
| strategies/487_conditional_value_at_risk_under_reward_p.py | INVALID | 无独立非作者审查; 事后选股与幸存者偏差; 资金约束与成交假设 |
| strategies/467_an_entropic_factor_model_for_robust_port.py | INVALID | 无独立非作者审查; 股票池为晚于样本发表的论文所列幸存者名单，且要求全样本行情完整，带来样本内外的幸存者/选择偏差，偏差大小与方向未确定; 复权收盘价快照缺少逐时点的行情与公司行动版本（据作者自审 REVIEW_codex_self_r10.md sha256 f404d55666459338cda84f04e8d16b8f2dcda996c45a016d6b9e0aa5b55fe1bb；原执行时点缺陷标签已删除（原文见 DEEP_REVIEW_FINDINGS.md 阶段说明栏）：Codex xhigh 对当前代码的复核结论 VERDICT FIXED / SIZING PASS，信号在 t 日收盘、t+1 日收盘成交，数量按前一日收盘冻结；复核记录 VERIFY.md sha256 45b3931e1abecfbbb76f31e00e68ab92a2b1a60b5da90aac361eb5a579c779ed；均为作者方复核，非独立审查） |
| strategies/478_portfolio_allocation_under_heterogeneous.py | INVALID | 无独立非作者审查; 缺少官方行情快照; 开盘成交假设及资金约束 |
| strategies/491_topological_risk_parity.py | INVALID | 无独立非作者审查; 事后固定投资池; 成交与资金模型的适用范围 |
| strategies/188_opex_week.py | INVALID | 无独立非作者审查; 开收盘成交及资金假设偏强 |
| strategies/443_revisiting_equity_bond_diversification_u.py | INVALID | 无独立非作者审查; 动态配置缺少成交证据 |
| strategies/159_deep_momentum_market_trend.py | INVALID | 无独立非作者审查; 固定选取九只现存且长历史的基金，回测可运行取决于每只基金的整段行情（高；缺少回测起点冻结名单的历史记录）; 2022–2025 年 OOS 已被此前回测和评审查看，且大部分日期早于论文正式发表，属回溯评估; README 记录的本次行情快照未随审查副本交付，只能核对日志副本; 除息日即将分配计入可用现金，可能提前动用实际支付日前的应收股息或提前扣减空头应付分配（据作者自审 REVIEW_codex_self_r5.md sha256 572d1dc1ad458c17d4a7ad1a6a0f20ca5d17179d88809241a796495c545e7ee0，非独立审查） |
| strategies/109_factor_etf_vol_matched.py | INVALID | 无独立非作者审查; 基金选择与幸存者偏差（事后选定存续 ETF，要求全期报价完整，缺少选入记录及退市、清盘、替换规则）; OOS 的事前性无法追溯（基金名单、参数与切分缺少带日期的冻结记录）; 执行和现金缓冲的外推有限（按下一收盘参考价模拟复权小数份额，同次卖出净款可买入，现金不足则整次回测报错）（据作者自审 REVIEW_codex_self_r4.md sha256 73e264f3044e5c6c4996b5c6a8c39f5d41969d782ee98b2d6bdcbe0cf57a426b，非独立审查） |
| strategies/186_federal_holiday_effect.py | INVALID | 无独立非作者审查; 开盘换仓依赖成交与资金假设 |
| strategies/490_noise_proofing_universal_portfolio_shrin.py | INVALID | 无独立非作者审查; 固定存续 ETF 池产生幸存者与选择偏差 |
| strategies/456_an_entropic_factor_model_for_robust_port.py | INVALID | 无独立非作者审查; 成交与成本模型简化 |
| strategies/537_hierarchical_minimum_variance_portfolios.py | INVALID | 无独立非作者审查; 执行模型简化收盘流动性与现金约束 |
| strategies/400_noxtrader_lstm_based_stock_return_moment.py | INVALID | 无独立非作者审查; 固定股票池引入幸存者和事后选样偏差 |
| strategies/458_two_sides_of_schur_damping_high_dimensio.py | INVALID | 无独立非作者审查; 固定标的池存在幸存者偏差（两种配置共用事后选定的完整历史名单，比较只适用于这组标的）; 复权快照缺少历史可得性记录（仅记录整批抓取时间，无法重建逐日收盘价和公司行动调整的首次可得时间及后续修订）（据作者自审 REVIEW_codex_self_r5.md sha256 e3b0436f48e06cf0685564bc60ebbfba5f7069ed55d682334f95bc63b39cebd6，非独立审查） |
| strategies/454_semivariance_and_semivolatility_in_portf.py | INVALID | 无独立非作者审查; 资金与成交模型简化 |
| strategies/448_continuous_cash_overlay_filters_for_a_st.py | INVALID | 无独立非作者审查; 日线版本与成交模型有限制 |
| strategies/468_cleaning_correlation_matrices_with_exter.py | INVALID | 无独立非作者审查; 事后选定的存续标的池; 摩擦已披露，卖空及成交约束仍简化 |
| strategies/324_volatility_conditions_weekend_effect.py | INVALID | 无独立非作者审查; 审查副本缺少本次行情快照（README 所链接的缓存文件在审查副本中缺失）; 固定代理与样本外冻结证据不足（固定使用存续 ETF，缺少当时可选名单、退市处理规则）; ETF 代理实验与论文的检验口径有差异（论文用 Kenneth French 因子，本实现用 ETF 代理）（据作者自审 REVIEW_codex_self_r4.md sha256 196c76c02123cbe9e8eddfbd831f703592054c4a6691e9b9aac7a3705c33a1ff，非独立审查） |
| strategies/460_understanding_the_long_only_minimum_vari.py | INVALID | 无独立非作者审查; 成交模型与资金缓冲有现实限制 |
| strategies/469_two_sides_of_schur_damping_high_dimensio.py | INVALID | 无独立非作者审查; 固定基金池有幸存者偏差与事后选样偏差（高；全区间要求完整报价）; 历史留出的证据有限（IS 为 2010-01-04 至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31，同一模拟完成后切分，持仓和滚动窗口跨界）; 结算模型在现金不足时直接中止（固定缓冲用于吸收执行日价格变动及费用）（据作者自审 REVIEW_codex_self_r4.md sha256 1a9aa270a10ce272624d79506fc76ef4d81072a3e31bd27de746fdc174ee7ca0，非独立审查） |
| strategies/474_multiperiod_bond_portfolio_optimization.py | INVALID | 无独立非作者审查; 规划成本与实际成交近似不同 |
| strategies/512_nested_clustered_optimization_is_one_end.py | INVALID | 无独立非作者审查; 固定资产池的幸存者与选择偏差（事后固定九只原始行业基金，各标的全期行情齐备，无纳入、退出或清算处理）; 样本外为事后切分的历史留出（论文提交日期晚于样本终点，仅在样本内评估六个替代参数）; 结算模型适用范围有限（可分割复权份额，所有份额假定按当日收盘价全量成交，同批卖出款可抵买入款）（据作者自审 REVIEW_codex_self_r4.md sha256 8e5217108ce3adf1115ac949ea9467d0e2f1a9353781f4462f24718ed0ad25d3，非独立审查） |
| strategies/197_tsmom_boundaries.py | INVALID | 无独立非作者审查; 开盘成交和股息现金的近似 |
| strategies/553_large_scale_portfolio_optimization_probl.py | INVALID | 无独立非作者审查; 候选池有幸存者和事后选样偏差; 同一代码跨股权类别; 样外仅为历史时间切分; 成交与资金模型简化; 快照无法还原逐日发布版本 |
| strategies/310_factor_beta_overnight_intraday.py | INVALID | 无独立非作者审查; OOS 的独立性不足; 费用与成交模型简化 |
| strategies/353_hold_the_dip.py | INVALID | 无独立非作者审查; 样本外区间零交易，切换规则在样本外未被检验; 事后选定 SPY 与 BIL，存在幸存者/市场选择偏差; 成交模型假设两腿按收盘价全额成交、固定滑点、卖出款立即可用（据作者自审 REVIEW_codex_self_r5.md sha256 61722bcf906b9de25f5d237aa3fbc3dfdc87f5cadbb6487c7c328aababd775f5；原执行时点缺陷标签已删除（原文见 DEEP_REVIEW_FINDINGS.md 阶段说明栏）：Codex xhigh 对当前代码的复核结论 VERDICT FIXED / SIZING PASS，信号在 t 日收盘、t+1 日收盘成交，数量按前一日收盘冻结；复核记录 VERIFY.md sha256 379609b00c79460dc6b8e088c26addee9698e6c28ad522a7ee08ccf2d010852e；均为作者方复核，非独立审查） |
| strategies/445_dynamic_scenario_based_portfolio_optimiz.py | INVALID | 无独立非作者审查; ETF 池有幸存者和事后选择偏差; 复权成交与资金处理是模型假设 |
| strategies/482_dynamic_inclusion_and_bounded_multi_fact.py | INVALID | 无独立非作者审查; 固定候选池有幸存者和事后选择偏差 |
| strategies/434_dynamic_scenario_based_portfolio_optimiz.py | INVALID | 无独立非作者审查; 事后资产池与回顾性样本切分 |
| strategies/528_schur_complementary_allocation_a_unifica.py | INVALID | 无独立非作者审查; 固定基金池存在幸存者偏差与资产选择偏差（事后选定五只基金，要求全期行情齐备，历史准入、退市清算和替换无规则）; 历史 OOS 的规格冻结缺少证据（2017-12-29 及以前为 IS，2018-01-02 起为 OOS，替代组仅运行到 IS 截止日）; 执行模型使用复权份额和简化摩擦（收盘价全额成交、可分割份额、固定比例滑点）（据作者自审 REVIEW_codex_self_r4.md sha256 b569e74bc7a001d17261515e41fd693233b4c893fa0119c1fc9f90dc10650ac5，非独立审查） |
| strategies/470_entropic_value_at_risk_parity_for_temper.py | INVALID | 无独立非作者审查; 固定基金池有幸存者偏差及事后选池偏差（高；完整样本报价是回测正常完成的前提）; 历史快照缺少逐日报价的发布时间、修订版本和逐时点复权记录; 现金不足会中止整个回测（用前收组合价值预留 10% 缓冲，无部分成交或延后）（据作者自审 REVIEW_codex_self_r4.md sha256 50298295177d17c81ea777422f5ca9627ab2b624abb71ab7dddc00727d998ea2，非独立审查） |
| strategies/522_asset_allocation_using_a_markov_process.py | INVALID | 无独立非作者审查; 收盘执行依赖固定滑点和现金缓冲 |
| strategies/479_noise_proofing_universal_portfolio_shrin.py | INVALID | 无独立非作者审查; 基金池存在事后选择和幸存者偏差; 模拟成交依赖复权日线和固定摩擦 |
| strategies/156_cta_replication_trend_factors.py | INVALID | 无独立非作者审查; 固定存续 ETF 池（十只事后选定、全期有报价的 ETF，缺少历史候选池、选入规则、退市和清算处理）; 样本外为回溯分段（缺少分界前冻结 ETF 池、参数及执行规则的记录）; 成交与融资模型简化（单边 3 bp 手续费、2 bp 滑点、年化 50 bp 借券费、零闲置现金利息，多头分配于除息日计入价值，空头分配于除息日扣现金，实际付款日现金流缺失）（据作者自审 REVIEW_codex_self_r4.md sha256 50b5a38da6192c0927b8071f58112314d1a7b4c5739b8a947704812eb792f727，非独立审查） |

## 待审新策略 / pending review (new)

These strategies are new research drafts. They have **not** been reviewed by Gatekeeper and are **not** in the accepted table. They must not be treated as passing. Any look-ahead remains INVALID with no metrics here.

| 文件 | 作者 | 说明 |
|---|---|---|
| strategies/574_objective_and_subjective_entropy_measure.py | Codex | not reviewed (pending) |
| strategies/577_objective_and_subjective_entropy_measure.py | Codex | not reviewed (pending) |
| strategies/578_are_three_matrices_all_you_need_to_beat.py | Codex | not reviewed (pending) |
| strategies/579_are_three_matrices_all_you_need_to_beat.py | Codex | not reviewed (pending) |
| strategies/580_anticipatory_portfolio_optimization.py | Codex | not reviewed (pending) |
| strategies/581_asymmetric_nonlinear_return_extrapolatio.py | Codex | not reviewed (pending) |
| strategies/582_the_geometry_of_higher_order_modern_port.py | Codex | not reviewed (pending) |
| strategies/583_anticipatory_portfolio_optimization.py | Codex | not reviewed (pending) |
| strategies/584_asymmetric_nonlinear_return_extrapolatio.py | Codex | not reviewed (pending) |
| strategies/585_the_geometry_of_higher_order_modern_port.py | Codex | not reviewed (pending) |
| strategies/586_bayesian_portfolio_optimization_by_predi.py | Codex | not reviewed (pending) |
| strategies/587_bayesian_portfolio_optimization_by_predi.py | Codex | not reviewed (pending) |
| strategies/588_signed_network_models_for_portfolio_opti.py | Codex | not reviewed (pending) |
| strategies/589_conformal_kelly_when_marginal_coverage_t.py | Codex | not reviewed (pending) |
| strategies/590_deeparies_adaptive_rebalancing_interval.py | Codex | not reviewed (pending) |
| strategies/609_regime_adaptive_continual_learning_for_p.py | Codex | not reviewed (pending) |
| strategies/617_path_portfolio_optimization_defect_lift.py | Codex | not reviewed (pending) |
| strategies/623_dynamic_causal_portfolio_choice_hedging.py | Codex | not reviewed (pending) |
| strategies/625_portfolio_choice_with_competing_precauti.py | Codex | not reviewed (pending) |
| strategies/649_dynamic_factor_models_with_forward_looki.py | Codex | not reviewed (pending) |
| strategies/653_risk_budgeting_portfolios_from_simulatio.py | Codex | not reviewed (pending) |
| strategies/656_risk_budgeting_portfolios_from_simulatio.py | Codex | not reviewed (pending) |
| strategies/658_market_adaptive_ratio_for_portfolio_mana.py | Codex | not reviewed (pending) |
| strategies/659_market_adaptive_ratio_for_portfolio_mana.py | Codex | not reviewed (pending) |
| strategies/667_dynamic_factor_analysis_of_price_movemen.py | Codex | not reviewed (pending) |
| strategies/668_dynamic_mean_variance_asset_allocation_i.py | Codex | not reviewed (pending) |
| strategies/671_high_dimensional_covariance_matrix_estim.py | Codex | not reviewed (pending) |
| strategies/672_randomized_signature_methods_in_optimal.py | Codex | not reviewed (pending) |
| strategies/673_a_new_behavioral_model_for_portfolio_sel.py | Codex | not reviewed (pending) |
| strategies/674_optimal_pair_trading_consumption_investm.py | Codex | not reviewed (pending) |
| strategies/675_randomized_signature_methods_in_optimal.py | Codex | not reviewed (pending) |
| strategies/676_a_new_behavioral_model_for_portfolio_sel.py | Codex | not reviewed (pending) |
| strategies/677_optimal_pair_trading_consumption_investm.py | Codex | not reviewed (pending) |
| strategies/681_dynamic_portfolio_selection_for_nonlinea.py | Codex | not reviewed (pending) |
| strategies/682_optimal_portfolio_with_ratio_type_period.py | Codex | not reviewed (pending) |
| strategies/692_dynamic_cvar_portfolio_construction_with.py | Codex | not reviewed (pending) |
| strategies/701_dependency_network_based_portfolio_desig.py | Codex | not reviewed (pending) |
| strategies/706_sparse_index_tracking_simultaneous_asset.py | Codex | not reviewed (pending) |
| strategies/708_doubly_robust_mean_cvar_portfolio.py | Codex | not reviewed (pending) |
| strategies/713_behavioral_probability_weighting_and_por.py | Codex | not reviewed (pending) |
| strategies/716_behavioral_probability_weighting_and_por.py | Codex | not reviewed (pending) |
| strategies/718_an_analytic_solution_for_asset_allocatio.py | Codex | not reviewed (pending) |
| strategies/719_an_analytic_solution_for_asset_allocatio.py | Codex | not reviewed (pending) |
| strategies/720_kendall_correlation_coefficients_for_por.py | Codex | not reviewed (pending) |
| strategies/721_conformal_predictive_portfolio_selection.py | Codex | not reviewed (pending) |
| strategies/802_downside_risk_reduction_using_regime_swi.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader changed because of a checker result (see DEEP_REVIEW_FINDINGS.md) |
| strategies/804_at_risk_transformation_for_u_s_recession.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; see DEEP_REVIEW_FINDINGS.md |
| strategies/803_cast_a_cross_asset_state_space_trading_s.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; broker_check True is a base64 false positive (see DEEP_REVIEW_FINDINGS.md) |
| strategies/800_kellyboost_growth_optimal_portfolio_cons.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/807_rethinking_portfolio_risk_forecasting_vo.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/808_cost_sensitive_online_window_size_select.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/811_deep_declarative_risk_budgeting_portfoli.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/813_rachev_ratio_portfolio_optimization_with.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/814_high_order_universal_portfolios.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/816_mean_variance_portfolio_selection_in_lon.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/820_return_prediction_for_mean_variance_port.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/818_generalized_exponentiated_gradient_algor.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; broker_check True is a base64 false positive; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/821_hopfield_networks_for_asset_allocation.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; broker_check True is a base64 false positive; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/810_sequential_portfolio_selection_under_lat.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |
| strategies/817_improving_portfolio_optimization_results.py | Codex | not reviewed (pending); first defect: 无独立非作者审查; broker_check True is a base64 false positive; loader deviations from the fixed template listed in DEEP_REVIEW_FINDINGS.md |

### 2026-11-30 pending batch (source + author-run results; not snapshot-embedded)

These entries were added under `pending/<name>/` (strategy source, config, README, `backtest_results.md`, and author reviews). They use public free data only (typically Yahoo Finance / FRED / SEC). They are **not** Gatekeeper-reviewed, **not** accepted, and **not** snapshot-embedded single-file packs. Numbers are unreviewed author runs and stay PENDING. This batch does not change the accepted table or any previously published strategy file.

| 路径 | 作者 | 说明 |
|---|---|---|
| pending/425_boosting_stock_price_prediction_with_ant/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/436_idiosyncratic_market_effects_in_global_t/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/453_relief_gated_relative_rotation_for_qqq_d/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/475_multiperiod_bond_portfolio_optimization/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/493_dynamic_inclusion_and_bounded_multi_fact/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/498_end_to_end_neural_shrinkage_of_indefinit/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/499_end_to_end_neural_shrinkage_of_indefinit/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/502_mean_variance_optimization_in_ambiguous/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/513_mean_variance_optimization_in_ambiguous/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/515_exploratory_mean_variance_with_jumps_an/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/516_competitive_optimal_portfolio_selection/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/517_multi_agent_regime_conditioned_diffusion/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/521_some_general_results_on_risk_budgeting_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/523_asset_allocation_using_a_markov_process/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/526_hierarchical_minimum_variance_portfolios/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/527_mirror_descent_algorithms_for_risk_budge/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/530_entropy_regularization_under_no_shorting/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/550_the_decision_geometry_of_covariance_esti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/554_addressing_market_regime_changes_and_hea/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/555_covariance_aware_simplex_projection_for/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/556_unified_approach_to_portfolio_optimizati/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/557_entropy_guided_multiplicative_updates_kl/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/558_portfolio_optimization_of_indonesian_ban/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/559_entropic_value_at_risk_portfolio_optimiz/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/561_the_decision_geometry_of_covariance_esti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/563_a_novel_robust_mixed_integer_linear_prog/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/564_large_scale_portfolio_optimization_probl/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/566_covariance_aware_simplex_projection_for/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/567_unified_approach_to_portfolio_optimizati/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/568_entropy_guided_multiplicative_updates_kl/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/569_portfolio_optimization_of_indonesian_ban/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/570_robust_and_sparse_portfolio_selection_qu/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/571_robust_and_sparse_portfolio_selection_qu/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/573_certified_high_dimensional_wasserstein_r/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/591_signed_network_models_for_portfolio_opti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/592_conformal_kelly_when_marginal_coverage_t/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/593_deeparies_adaptive_rebalancing_interval/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/596_equilibrium_portfolio_selection_under_ut/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/597_market_based_variance_of_market_portfoli/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/598_principal_component_error_in_high_dimens/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/599_equilibrium_portfolio_selection_under_ut/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/600_market_based_variance_of_market_portfoli/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/601_principal_component_error_in_high_dimens/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/606_regime_adaptive_continual_learning_for_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/607_error_propagation_in_spectral_functional/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/610_weighted_selection_from_elliptical_distr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/611_weighted_selection_from_elliptical_distr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/612_bayesian_confidence_recalibration_and_re/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/613_million_a_general_multi_objective_framew/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/614_path_portfolio_optimization_defect_lift/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/615_bayesian_confidence_recalibration_and_re/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/616_million_a_general_multi_objective_framew/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/618_mixing_law_uncertainty_in_multivariate_n/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/619_mixing_law_uncertainty_in_multivariate_n/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/620_dynamic_causal_portfolio_choice_hedging/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/622_portfolio_choice_with_competing_precauti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/626_convergence_rates_of_turnpike_theorems_f/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/627_convergence_rates_of_turnpike_theorems_f/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/628_a_second_order_transport_scheme_for_dyna/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/629_non_asymptotic_analysis_of_sgld_with_dis/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/630_self_consistent_adjoint_policy_iteration/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/632_non_asymptotic_analysis_of_sgld_with_dis/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/633_self_consistent_adjoint_policy_iteration/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/634_ex_ante_and_scenario_conditional_value_o/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/635_ex_ante_and_scenario_conditional_value_o/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/636_admissible_portfolio_optimization_inform/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/638_sharpening_shapley_allocation_from_basel/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/639_admissible_portfolio_optimization_inform/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/641_sharpening_shapley_allocation_from_basel/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/642_fr_lux_friction_aware_regime_conditioned/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/644_penalize_the_common_trade_a_collision_aw/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/646_dynamic_factor_models_with_forward_looki/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/647_penalize_the_common_trade_a_collision_aw/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/650_multiscale_markowitz/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/651_multiscale_markowitz/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/661_onflow_a_model_free_online_portfolio_all/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/664_dynamic_factor_analysis_of_price_movemen/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/665_dynamic_mean_variance_asset_allocation_i/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/666_strictly_monotone_mean_variance_preferen/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/669_strictly_monotone_mean_variance_preferen/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/670_high_dimensional_covariance_matrix_estim/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/680_optimal_portfolio_allocation_with_uncert/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/683_optimal_portfolio_allocation_with_uncert/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/684_dynamic_portfolio_selection_for_nonlinea/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/686_partial_information_in_a_mean_variance_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/688_f_betas_and_portfolio_optimization_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/689_dynamic_cvar_portfolio_construction_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/691_f_betas_and_portfolio_optimization_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/696_estimating_covariance_for_global_minimum/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/698_dependency_network_based_portfolio_desig/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/700_novel_risk_measures_for_portfolio_optimi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/702_longitudinal_review_of_portfolios_with_m/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/703_longitudinal_review_of_portfolios_with_m/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/705_doubly_robust_mean_cvar_portfolio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/707_kernel_learning_for_mean_variance_tradin/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/709_sparse_index_tracking_simultaneous_asset/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/722_worst_case_values_of_target_semi_varianc/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/723_kendall_correlation_coefficients_for_por/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/724_conformal_predictive_portfolio_selection/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/725_worst_case_values_of_target_semi_varianc/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/726_black_litterman_asset_allocation_under_h/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/727_black_litterman_asset_allocation_under_h/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/730_optimal_mean_variance_portfolio_selectio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/731_covariance_matrix_filtering_and_portfoli/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/733_optimal_mean_variance_portfolio_selectio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/739_optimal_portfolio_under_ratio_type_perio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/740_the_sherman_morrison_markowitz_portfolio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/743_a_comparative_study_of_portfolio_optimiz/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/744_beyond_var_and_cvar_topological_risk_mea/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/745_performance_evaluation_of_equal_weight_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/746_signature_trading_a_path_dependent_exten/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/748_performance_evaluation_of_equal_weight_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/749_signature_trading_a_path_dependent_exten/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/750_single_period_portfolio_selection_via_in/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/751_single_period_portfolio_selection_via_in/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/754_regime_detection_in_latent_factor_models/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/755_distributional_portfolio_optimization_dp/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/762_portfolio_selection_via_topological_data/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/765_portfolio_selection_via_topological_data/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/766_optimal_investment_and_consumption_in_a/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/768_comparative_statics_of_trading_boundary/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/769_latent_variable_estimation_in_bayesian_b/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/771_comparative_statics_of_trading_boundary/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/772_latent_variable_estimation_in_bayesian_b/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/773_efficient_portfolio_selection_through_pr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/775_semiparametric_dynamic_copula_models_for/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/776_asset_pre_selection_for_a_cardinality_co/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/777_bayesian_optimization_for_cvar_based_por/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/778_a_krasnoselskii_mann_proximity_algorithm/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/779_asset_pre_selection_for_a_cardinality_co/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/780_bayesian_optimization_for_cvar_based_por/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/781_a_krasnoselskii_mann_proximity_algorithm/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/782_the_mean_variance_portfolio_selection_ba/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/783_the_mean_variance_portfolio_selection_ba/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/787_covariance_matrix_analysis_for_optimal_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/790_goal_based_portfolio_selection_with_ment/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/791_goal_based_portfolio_selection_with_ment/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/793_a_nested_factor_model_for_equity_markets/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/796_a_nested_factor_model_for_equity_markets/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/798_relative_portfolio_optimization_via_a_va/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/799_relative_portfolio_optimization_via_a_va/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/823_practical_portfolio_optimization_with_me/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/824_optimizing_portfolio_performance_through/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/825_improving_bayesian_optimization_for_port/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/826_exploratory_mean_variance_portfolio_opti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/828_finding_near_optimal_portfolios_with_qua/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/830_random_matrix_theory_and_nested_clustere/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/833_continuous_time_path_dependent_explorato/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/835_breaking_the_dimensional_barrier_for_con/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/836_portfolio_stress_testing_and_value_at_ri/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/838_neural_functionally_generated_portfolios/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/839_portfolio_optimization_a_comparative_stu/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/840_generative_meta_learning_robust_quality/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/841_transfer_learning_for_portfolio_optimiza/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/842_machine_learning_based_stress_testing_fr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/843_developing_an_attention_based_ensemble_l/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/844_optimal_portfolio_execution_in_a_regime/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/848_model_free_portfolio_allocation_in_conti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/849_designing_time_series_models_with_hypern/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/850_portfolio_optimization_with_feedback_str/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/851_dynamic_etf_portfolio_optimization_using/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/852_deep_learning_in_long_short_stock_portfo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/856_integration_of_wavelet_transform_convolu/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/857_large_scale_portfolio_optimization_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/864_deep_generative_models_for_synthetic_fin/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/865_joint_return_and_risk_modeling_with_deep/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/866_smart_predict_then_optimize_paradigm_for/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/867_multi_periods_mean_dcvar_optimization_a/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/870_physics_informed_singular_value_learning/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/871_enhancing_portfolio_optimization_with_de/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/872_simple_portfolios_that_deliver_consisten/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/877_asset_and_factor_risk_budgeting_a_balanc/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/878_directionally_correct_views_in_portfolio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/879_low_turnover_rebalancing_for_sparse_inde/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/880_turnover_of_investment_portfolio_via_cov/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/884_goal_based_portfolio_selection_with_fixe/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/890_portfolio_construction_using_black_litte/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/894_holdout_cross_validation_for_large_non_g/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/896_topological_portfolio_selection_and_opti/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/902_two_stochastic_control_methods_for_mean/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/903_portfolio_optimization_in_incomplete_mar/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/906_efficient_solution_of_portfolio_optimiza/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/907_universal_portfolios_in_continuous_time/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/908_periodic_portfolio_selection_with_quasi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/909_optimal_two_parameter_portfolio_manageme/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/910_time_consistent_portfolio_selection_for/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/911_pairs_trading_an_optimal_selling_rule_wi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/914_a_cholesky_decomposition_based_asset_sel/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/916_on_accelerating_large_scale_robust_portf/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/917_portfolio_optimization_with_robust_covar/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/918_autonomous_sparse_mean_cvar_portfolio_op/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/919_dynamic_black_litterman/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/920_precision_versus_shrinkage_a_comparative/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/921_statistical_applications_of_the_20_60_20/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/924_a_robust_stochastic_control_problem_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/925_a_geometric_approach_to_asset_allocation/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/926_constrained_max_drawdown_a_fast_and_robu/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/927_risk_budgeting_allocation_for_dynamic_ri/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/928_portfolio_optimization_rules_beyond_the/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/929_ledoit_wolf_linear_shrinkage_with_unknow/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/930_wasserstein_kelly_portfolios_a_robust_da/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/931_optimal_diversification_and_leverage_in/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/932_risk_management_in_multi_objective_portf/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/933_fdr_controlled_portfolio_optimization_fo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/934_markowitz_portfolio_construction_at_seve/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/936_optimal_covariance_cleaning_for_heavy_ta/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/939_block_diagonal_idiosyncratic_covariance/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/958_high_dimensional_mean_variance_spanning/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/960_portfolio_optimization_under_transaction/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/961_dynamic_portfolio_selection_under_genera/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/962_mean_variance_dynamic_portfolio_allocati/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/964_mean_variance_hybrid_portfolio_optimizat/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/966_robust_portfolio_selection_under_recover/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/969_fdr_controlled_portfolio_optimization_fo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/971_robust_equilibrium_strategy_for_mean_var/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/972_optimal_covariance_cleaning_for_heavy_ta/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/973_accurate_solution_of_the_index_tracking/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/974_portfolio_optimization_with_relative_tai/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/975_block_diagonal_idiosyncratic_covariance/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/976_risk_aware_trading_portfolio_optimizatio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/977_optimal_data_splitting_for_holdout_cross/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/978_convex_scalarizations_of_the_mean_varian/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/981_sparse_spanning_portfolios_and_under_div/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/983_non_linear_correlation_analysis_in_finan/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/984_optimizing_portfolios_with_pakistan_expo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/985_portfolio_volatility_estimation_relative/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/987_comparison_of_markowitz_model_and_single/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/988_an_exploration_to_the_correlation_struct/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/989_forecasting_and_backtesting_gradient_all/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/990_sizing_the_bets_in_a_focused_portfolio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/992_uniform_pessimistic_risk_and_its_optimal/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/993_a_tale_of_tail_covariances_and_diversifi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/994_dynamically_optimal_portfolios_for_monot/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/997_application_of_black_litterman_bayesian/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/998_risk_analysis_of_passive_portfolios/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/999_portfolio_optimisation_via_the_heston_mo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1000_portfolio_optimization_with_allocation_c/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1001_value_at_risk_based_portfolio_insurance/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1003_multivariate_range_value_at_risk_and_cov/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1004_pathwise_analysis_of_log_optimal_portfol/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1005_a_novel_portfolio_construction_strategy/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1006_portfolio_optimisation_bridging_the_gap/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1007_time_consistent_asset_allocation_for_ris/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1008_optimal_portfolio_under_ratio_type_perio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1010_mean_variance_portfolio_selection_in_jum/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1011_optimizing_sparse_mean_reverting_portfol/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1012_robust_optimal_investment_and_consumptio/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1013_analysis_of_optimal_portfolio_on_finite/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1016_an_asymptotic_cvar_measure_of_risk_for_m/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1017_on_consistency_of_optimal_portfolio_choi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1018_eigenvector_overlaps_of_random_covarianc/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1019_mean_field_game_of_optimal_tracking_port/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1020_portfolio_time_consistency_and_utility_w/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1021_consumption_portfolio_choice_with_prefer/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1022_mitigating_extremal_risks_a_network_base/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1024_when_to_efficiently_rebalance_a_portfoli/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1025_time_limited_metaheuristics_for_cardinal/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1026_on_the_optimal_design_of_a_new_class_of/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1027_correlation_diversified_portfolio_constr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1029_counter_monotonic_risk_allocations_and_d/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1030_sample_average_approximation_for_portfol/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1031_risk_aggregation_and_allocation_in_the_p/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1032_optimal_consumption_under_relaxed_benchm/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1033_on_cost_sensitive_distributionally_robus/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1034_portfolio_optimization_in_a_market_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1035_on_merton_s_optimal_portfolio_problem_wi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1036_analysis_of_indian_foreign_exchange_mark/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1037_optimal_investment_with_insurable_backgr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1039_momentum_integrated_multi_task_stock_rec/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1041_some_properties_of_euler_capital_allocat/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1042_dissecting_multifractal_detrended_cross/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1043_beyond_trend_following_deep_learning_for/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1045_a_deep_neural_network_algorithm_for_line/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1047_a_portfolio_rebalancing_approach_for_the/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1054_optimal_entry_and_exit_with_signature_in/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1055_rank_dependent_predictable_forward_perfo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1061_portfolio_choice_in_dynamic_thin_markets/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1062_predictable_relative_forward_performance/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1063_explaining_exchange_rate_forecasts_with/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1065_hamilton_jacobi_bellman_equation_arising/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1066_generating_drawdown_realistic_financial/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1070_heterogenous_macro_finance_model_a_mean/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1071_bihrnn_bi_directional_hierarchical_recur/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1073_optimal_trading_under_instantaneous_and/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1074_macroeconomic_forecasting_and_sovereign/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1075_econometric_model_using_arbitrage_pricin/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1076_alphaforge_a_framework_to_mine_and_dynam/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1077_research_on_financial_multi_asset_portfo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1078_planning_for_the_efficient_updating_of_m/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1080_multivariate_garch_and_portfolio_varianc/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1081_forecasting_tangency_portfolios_and_inve/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1083_a_nonlinear_target_factor_model_with_att/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1084_action_space_entropy_regularization_in_b/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1085_nonlinear_factor_decomposition_via_kolmo/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1087_do_better_volatility_forecasts_lead_to_b/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1089_ewma_principal_eigenportfolios_of_equity/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1091_hierarchical_multi_task_learning_with_li/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1092_hyper_adaptive_momentum_dynamics_for_nat/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1093_iterative_detection_of_global_factors_ne/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1094_emergence_of_statistical_financial_facto/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1096_numerical_methods_for_lambda_quantiles_r/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1098_optimal_portfolio_choice_under_green_tra/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1100_decision_induced_ranking_explains_predic/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1101_a_global_optimal_theory_of_portfolio_bey/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1102_non_convex_portfolio_optimization_via_en/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1103_implementing_portfolio_risk_management_a/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1104_copula_based_deviation_measure_of_cointe/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1105_an_adaptive_volatility_method_for_probab/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1106_diversification_quotients_based_on_var_a/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1107_optimal_probabilistic_forecasts_for_risk/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1110_stock_market_forecasting_using_dragan_an/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1111_forecasting_the_turkish_lira_exchange_ra/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1112_volts_a_volatility_based_trading_system/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1113_principal_component_analysis_and_hidden/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1114_forecasting_the_performance_of_us_stock/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1115_hedging_forecast_combinations_with_an_ap/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1116_application_research_of_spline_interpola/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1119_stochastic_volatility_modelling_with_lst/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1120_the_hybrid_forecast_of_s_p_500_volatilit/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1122_correlation_structures_and_regime_shifts/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1123_dynamic_investment_strategies_through_ma/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1125_network_log_arch_models_for_forecasting/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1128_bayesian_forecasting_of_stock_returns_on/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1129_doubleadapt_a_meta_learning_approach_to/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1130_comparing_deep_learning_models_for_the_t/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1131_lsr_igru_stock_trend_prediction_based_on/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1132_ofter_an_online_pipeline_for_time_series/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1133_signal_inference_in_financial_stock_retu/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1137_leveraging_rnns_and_lstms_for_synchroniz/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1138_copula_analysis_of_risk_a_multivariate_r/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1139_it_looks_all_the_same_to_me_cross_index/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1140_modeling_and_evaluating_conditional_quan/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1141_neat_algorithm_based_stock_trading_strat/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1142_tcgpn_temporal_correlation_graph_pre_tra/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1144_tail_risk_forecasting_with_semi_parametr/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1145_caesar_conditional_autoregressive_expect/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1147_estimation_of_market_efficiency_process/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1148_copula_variational_lstm_for_high_dimensi/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1150_a_volume_price_adjusted_macd_trading_str/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1151_the_gt_score_a_robust_objective_function/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1153_transforming_investment_strategies_and_s/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1154_local_and_global_balance_in_financial_co/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |
| pending/1155_basis_immunity_isotropy_as_a_regularizer/ | Codex | not reviewed (pending); public free data; author-run results; not snapshot-embedded; see DEEP_REVIEW_FINDINGS.md |

<!-- storage-location -->
---

Storage: materials for this project that are not code (data, documents, large files), if any, are kept in the owner's Google Drive at `归档/quant/Quantative-Strategy/`.
