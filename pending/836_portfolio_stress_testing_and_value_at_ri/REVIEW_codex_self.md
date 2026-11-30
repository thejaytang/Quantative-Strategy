# REVIEW（Codex 自审）— 836_portfolio_stress_testing_and_value_at_ri

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写受审策略副本。
- 审查时间：2026-11-28 04:12:51 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的正式复跑，已回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/836_portfolio_stress_testing_and_value_at_ri_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 04:09:47 CET（Europe/Oslo），耗时 6 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/836_portfolio_stress_testing_and_value_at_ri_self/codex_rerun_logs/rerun_20261128_041006.log`，实测 SHA-256 为 `9c2e30f1812fa9c84a5e6aefb7eae9587d72f39d771f0ae7a68113cb2f9dfdd0`，与 `backtest_results.md:8` 一致。该文件第 5、7 行记录原策略目录下的命令和日志路径，工作目录及日志路径的记载有差异，正文和数字逐字节一致。本会话未复跑策略。

## 数字核对

`backtest_results.md:15–38` 的 24 行与复跑日志全文逐字节一致，覆盖样本内、样本外、全样本、SPY 基准、风险诊断、样本内对照和末行 `RESULTS_JSON`。第 9 行记录的全样本成交数 1440 与日志相同。样本内 714 笔、样本外 726 笔，成交由每个资产当日的非零模拟买卖计数，代码还要求成交发生在至少两个交易日（`strategy.py:283–296,324–333,402–405`）。

```text
DATE RANGE: 2012-01-03 to 2025-12-31
IS_END: 2018-12-31  OOS_START: 2019-01-02
REGIME_FIT_LIMIT_HITS: 0/731
IS: {"cagr": 0.09281620178217764, "ann_vol": 0.10589682256753923, "sharpe": 0.8913402351921136, "sharpe_excess": 0.8609285870315243, "max_drawdown": -0.1536346439284011, "total_return": 0.858737310576227, "turnover": 0.69943233178067, "n_trades": 714}
RISK_FORECAST_IS: {"mean_target_equity_weight": 0.8122202942411779, "var_forecasts": 363, "var_breach_rate": 0.05234159779614325, "stress_forecasts": 356, "stress_breach_rate": 0.05056179775280899}
OOS: {"cagr": 0.08539246991031302, "ann_vol": 0.13836776887853572, "sharpe": 0.6620603429011, "sharpe_excess": 0.4791989192252027, "max_drawdown": -0.3089264944300173, "total_return": 0.7723225365871924, "turnover": 1.0691814618926976, "n_trades": 726}
RISK_FORECAST_OOS: {"mean_target_equity_weight": 0.6609598116310231, "var_forecasts": 363, "var_breach_rate": 0.05785123966942149, "stress_forecasts": 356, "stress_breach_rate": 0.05898876404494382}
FULL: {"cagr": 0.08909801047029897, "ann_vol": 0.12318921314502629, "sharpe": 0.7549277509576375, "sharpe_excess": 0.6392368879337857, "max_drawdown": -0.3089264944300174, "total_return": 2.2942820251296823, "turnover": 0.8843068968366837, "n_trades": 1440}
RISK_FORECAST_FULL: {"mean_target_equity_weight": 0.736693514278515, "var_forecasts": 729, "var_breach_rate": 0.05486968449931413, "stress_forecasts": 722, "stress_breach_rate": 0.06371191135734072}
BENCHMARK_SPY_IS: {"cagr": 0.12321267519431212, "ann_vol": 0.12829829062152748, "sharpe": 0.970079824492134, "sharpe_excess": 0.9448168601916476, "max_drawdown": -0.1934890707801502, "total_return": 1.2512980025295657, "turnover": 0.143110263050293, "n_trades": 1}
BENCHMARK_SPY_OOS: {"cagr": 0.17223660220534986, "ann_vol": 0.19775763939912466, "sharpe": 0.9029496676711223, "sharpe_excess": 0.7749497860863024, "max_drawdown": -0.33717263923504426, "total_return": 2.0339712691843097, "turnover": 0.0, "n_trades": 0}
BENCHMARK_SPY_FULL: {"cagr": 0.14746285775347112, "ann_vol": 0.16667116477266827, "sharpe": 0.909049800056744, "sharpe_excess": 0.8234979997501283, "max_drawdown": -0.3371726392350439, "total_return": 5.830373458046779, "turnover": 0.0715551315251465, "n_trades": 1}
```

## 主要问题

1. **中｜宏观数据历史版本缺失**（`strategy.py:41–52,143–150,166–169`，`config.yaml:6–9`，`README.md:43,52`）。两交易日缓冲按观测日期计算，最新历史快照可能包含信号当时尚未发布或后来修订的数值。T10Y2Y 在 2019 年变更底层来源，本次资料无法量化这一局限对仓位或收益的影响。 [FRED 利差说明](https://fred.stlouisfed.org/series/T10Y2Y) · [FRED 与 ALFRED 口径](https://fred.stlouisfed.org/docs/api/fred/fred_vs_alfred.html)
2. **中｜ETF 选择与样本分界属回溯设计**（`config.yaml:2–5,10–14`，`strategy.py:153–163,366–373,381–403`，`README.md:45,50–51`）。程序连续模拟后按日期切分，样本外逐次用历史输入拟合，四项对照只评估样本内。固定配置和代码内的切分支持滚动样本外统计。三只基金的选择和样本分界缺少事前冻结的证据，结果依赖这组存续基金和这一段历史。
3. **低｜风险统计覆盖 SPY，执行按理想化开盘模拟**（`strategy.py:181–191,249–260,269–310,336–345,353–359`，`README.md:28–30,53–56`）。VaR 和压力损失只用 SPY 的开盘路径，超限率衡量的是 SPY 预测，组合风险预算未计入 SHV 损益或资产相关性。成交使用分数总回报单位和开盘价，每笔单边买卖合计收取 5 个基点（成本 2、滑点 3），滑点计入现金费用；文档已披露固定费率及未建模的价差变化、容量、部分成交和分派到账时间。
4. **低｜审查文件名记录不一致**（`backtest_results.md:4`）。该行预填 `REVIEW_codex_self.md`，本次交付按任务指定使用 `REVIEW_OUT.md`。

对照论文第 3、4 节与 `README.md:9–13,56`，实现保留历史损失重加权和压力窗口。代码用仅含特征的有限贝叶斯高斯混合加权 SPY 损失，再调配 SPY 与 SHV。论文联合估计市场状态与损益类别，并在股债组合示例中推导风险因子冲击。上述改编在文档中有明确交代（`strategy.py:170–191,205–213,234–260,373–385`）。在默认运行路径中，未发现与 README 所述信号、执行、费率、基准及样本切分相冲突的缺陷。 [Nagpal 论文全文](https://arxiv.org/html/2409.18970v1)

## 数据与滞后

- 价格和公司行动来自 Yahoo Finance 的公开日线接口（`yfinance`），宏观输入来自 FRED 的公开 CSV（VIXCLS、T10Y2Y）。副本中的五份带抓取时间的缓存与配置对应。默认路径只用免费公开数据。入口、下载器和配置均无付费接口、CRSP、WRDS、PERMNO、加密资产抓取、经纪商接口或发单代码（`strategy.py:24–34,40–118,349–362,435–436`，`config.yaml:2–9`）。 [Yahoo Finance](https://finance.yahoo.com/) · [FRED VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) · [FRED T10Y2Y](https://fred.stlouisfed.org/series/T10Y2Y)
- 信号用截至信号日收盘的 SPY 特征和延后两个 ETF 交易日的宏观数据。正式配置在每周首个交易日开盘使用上一交易日信号。BIL 收益仅用于报告超额夏普，SPY 与 SHV 进入持仓模拟（`config.yaml:6–18`，`strategy.py:164–177,216–247,316–328,369–385`）。

## 第二遍：滞后与幸存者偏差

- **成交时序。** 按 ETF 日历选取周首交易日，`signal = fill - lag`，默认间隔一个交易日。训练和标准化截至信号日前一行，信号日收盘特征仅用于当期状态推断。目标按成交日对齐，开盘先调仓，收盘才估值；未发现当日收盘信号在同一收盘成交（`strategy.py:170–177,222–247,257–265,299–313,349–354,369–373`，`config.yaml:15–16`）。
- **标签与报价。** 对信号行 `s`、成交滞后 `L` 和标签展望 `H`，最后一个获准进入估计的标签起始行是 `s-L-H`，对应的最后价格是 `s` 日开盘。全段预生成的未来损失因此被成熟标签切片隔离，事后超限统计只用于报告。ETF 开收盘不填充，分派复权累乘只用当日除息额及上一收盘。宏观序列只沿时间向后延用旧观测，再延迟两交易日，无后续观测反向回填。真实发布时间及历史修订仍受快照限制（`strategy.py:122–177,181–191,223–255,336–345,413–416`，`config.yaml:6–9`）。
- **标的范围。** 三只 ETF 均在 2007-06-01 数据起点前成立，副本缓存覆盖所需期间，未使用成立前价格。程序用基金自身历史报价，无事后重建的标普成分股名单。名单却是事后固定的存续基金，代码要求三只基金全段日历匹配，对停牌造成的缺行、退市或清算无持仓处置分支。未见逐日依赖事后成分信息的选取规则，可应用于这些既存基金的配置仍带有基金选择偏差（`config.yaml:2–5,10–14`，`strategy.py:104–112,153–165,363–379`，`README.md:50`）。 [SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [SHV 基金资料](https://www.ishares.com/us/literature/fact-sheet/shv-ishares-short-treasury-bond-etf-fund-fact-sheet-en-us.pdf) · [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `rebalance_at_open` 用成交日开盘价标记原持仓，与已有现金合计成开盘权益，再求满足双边现金费用的成交后权益。各资产成交金额取目标金额与开盘持仓市值之差，卖出所得及已有现金约束买入金额，最终用同一开盘价换算分数持仓单位（`strategy.py:269–296`）。开盘复权因子采用供应商记录的当日除息额与前一收盘价，按分派在开盘前已知处理（`strategy.py:127–140`）。成交日收盘价只在成交完成后计算收盘净值和日收益，未参与买卖金额、剩余仓位或成交数量，也不把收盘估值传入下一次定量函数（`strategy.py:299–313`）。

## 参数敏感性

- 主参数包括周度调仓与 1 日执行滞后、2 日宏观缓冲、单边 2 个基点成本和 3 个基点滑点。状态模型使用 60 日特征、756 日拟合窗、3 个共享协方差成分、Dirichlet 权重先验 1 和相当于 20 个观测的平滑。VaR 使用 10 日展望、250 个成熟样本与 4% 损失预算，压力风险使用 45 日展望、最长 15 日损失区间、1,000 个成熟样本与 10% 损失预算，两者均取 95% 分位数（`config.yaml:6–9,15–38`，`strategy.py:181–191,205–213,236–260,369–371`）。
- 正式日志第 15–23 行共报告 5 组配置，包括默认。样本内默认 CAGR 约 9.2816%，630 日和 882 日拟合窗分别约为 9.2848% 和 9.2816%，成本与滑点同时加倍后约为 9.2434%，均为 714 笔成交。这些对照显示默认结果在已测拟合窗和费用变化下稳定。无条件尾部分位数给出约 9.2882% 的样本内 CAGR，仅 3/366 次再平衡的目标权重与默认差异超过日志阈值。现有结果对状态条件化的增量价值支持很弱（`strategy.py:386–400,421–430`）。
- 两项风险预算与各自的风险估计共同决定权益仓位上限及哪项约束生效。日志未扰动预算、置信水平、尾部样本长度、调仓频率或宏观滞后，无法据此判断对这些参数的稳健性。重叠损失窗口还会降低尾部证据的独立性（`strategy.py:181–191,249–260,336–345`，`README.md:30,54`）。本节只使用正式复跑日志和代码，未追加参数探测或用样本外结果选参。

## 建议

- 保留研究策略的入库定位和现有正式参数。引用回测时同时列出 SPY 基准及超限率所针对的资产。样本外和全样本的策略波动与最大回撤均小于 SPY 基准，CAGR 与超额夏普也更低。
- 后续研究优先用逐日可得的宏观历史版本及发布时间检查仓位变化，记录 ETF 纳入日期、入选规则及停牌、退出和清算处理。以样本内的无条件分位数作为对照，优先检查风险预算和尾部设定对权益权重的影响。
- 后续维护结果索引时，将自审文件名指向 `REVIEW_OUT.md`，并明确原记录路径和归档副本路径。
