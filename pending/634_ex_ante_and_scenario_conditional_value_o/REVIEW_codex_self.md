# REVIEW（Codex 自审）— 634_ex_ante_and_scenario_conditional_value_o

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写策略的会话分开。
- 审查时间：2026-11-27 19:01:35 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/634_ex_ante_and_scenario_conditional_value_o_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 18:57:51 CET（Europe/Oslo），用时 1 秒，退出码 0，状态为已回测。本会话复用该官方日志。路径为 `/workspace/codex_runs/quant_burn/review_runs/634_ex_ante_and_scenario_conditional_value_o_self/codex_rerun_logs/rerun_20261127_185759.log`，实算 SHA-256 为 `e538a715cd49657a50a8d5591341766d11dbc0ca0f4d16b4196676c4d6f6e552`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 记录原目录的命令和日志路径，开始时间、耗时、退出码与编排器记录一致，嵌入的日志文本与官方日志逐字节一致。

## 数字核对

`backtest_results.md:15–31` 与官方日志全部 17 行逐字节一致，`RESULTS_JSON` 中的各组指标与单独打印的各组相同。`backtest_results.md:9` 的全样本成交笔数 615 等于样本内 327 与样本外 288 之和。`strategy.py:313–329、339–347、365–366、435–443` 按发生金额变动的 ETF 计笔，扣除摩擦后更新持仓和现金。两段均有模拟买卖，换手率均为正。以下指标行逐字引自官方日志。

```text
FRED_VINTAGE_DIFFERENCES: 440
MACRO_CALIBRATION: 65 intervals ending 2012-12-04
IS: {"cagr": 0.013137888245505769, "ann_vol": 0.08245371843936727, "sharpe": 0.19960042922108942, "sharpe_excess": 0.12606631988378827, "max_drawdown": -0.22525676845142328, "total_return": 0.09555682826644096, "turnover": 61.91631555946615, "n_trades": 327}
OOS: {"cagr": 0.11898480112028698, "ann_vol": 0.10982745500773637, "sharpe": 1.0788656223276296, "sharpe_excess": 0.8413625466691717, "max_drawdown": -0.13645943418952855, "total_return": 0.959612219226865, "turnover": 51.68680741052832, "n_trades": 288}
FULL: {"cagr": 0.060645606534140306, "ann_vol": 0.09608976239000364, "sharpe": 0.6609522985553189, "sharpe_excess": 0.5019347309229507, "max_drawdown": -0.22525676845142328, "total_return": 1.146866547528362, "turnover": 113.60312296999447, "n_trades": 615}
BENCHMARK: {"name": "SPY buy and hold", "is": {"cagr": 0.14282631786004196, "ann_vol": 0.1278154889074357, "sharpe": 1.1087997652693813, "sharpe_excess": 1.0611142954188235, "max_drawdown": -0.19348896250293635, "total_return": 1.5433227205289444, "turnover": 0.999000999000998, "n_trades": 1}, "oos": {"cagr": 0.1503429990460472, "ann_vol": 0.20744340545455695, "sharpe": 0.779324332633295, "sharpe_excess": 0.653093502546865, "max_drawdown": -0.33717263786002827, "total_return": 1.3120573839665806, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14628660420283834, "ann_vol": 0.16923049803529358, "sharpe": 0.8917964586209354, "sharpe_excess": 0.8010173963957591, "max_drawdown": -0.33717263786002827, "total_return": 4.880308075808947, "turnover": 0.999000999000998, "n_trades": 1}}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **中｜事后选池与存续筛选。** `config.yaml:2–4` 固定六只基金，`strategy.py:59–74、141–161、409–410` 要求固定池覆盖整段行情，缺价即终止，未建模退市或清算。`README.md:26` 已披露这项偏差。结果应解释为给定这六只 ETF 的历史模拟。
2. **中｜信息增益证据有限。** `strategy.py:210–234、275–277、299–304` 以早期少量月度区间拟合宏观观点，噪声取同一拟合样本的残差协方差。`strategy.py:420–440` 仅在样本内比较固定信念、纯价格更新和宏观更新。默认组合样本外的结果无法拆出宏观信号的增量贡献，样本内固定信念的收益和超额 Sharpe 均高于默认组合。
3. **低｜开盘执行采用简化模型。** `config.yaml:13–16`、`strategy.py:313–329、332–345、414`、`README.md:30、41` 一致披露每边 5 bps 成本及 5 bps 滑点，对买卖参考金额合计扣 10 bps。模拟允许分割总回报份额，以同一开盘参考价估值和成交。固定摩擦未覆盖开盘撮合、成交容量和大额冲击，税费也未建模。
4. **低｜数据完整性和时间溯源。** `strategy.py:53–55、149–161` 检查索引和已读入日期行的开收盘价，各基金若共同缺失同一交易日则无法靠这些检查发现。此次六个缓存的日期行完全对齐。`strategy.py:52、185` 的 `DATA_FETCHED_AT` 取最晚缓存文件的修改时间，无法据此确定供应商下载时间。`README.md:24` 应明确该字段口径。

## 数据与滞后

- **数据来源。** `strategy.py:34–35、40–56、59–83、149–168` 的价格路径为 Yahoo Finance 的免费公开 ETF 日线（经 yfinance），宏观路径为圣路易斯联储 FRED/ALFRED 的公开 CSV。取数调用限于这两类，未使用 CRSP、WRDS、PERMNO、付费接口或加密资产行情，也没有券商 API 或下单代码。 [yfinance 数据来源](https://github.com/ranaroussi/yfinance#readme) · [核心 CPI](https://fred.stlouisfed.org/series/CPILFESL) · [联邦基金有效利率](https://fred.stlouisfed.org/series/FEDFUNDS) · [ALFRED 版本说明](https://alfred.stlouisfed.org/help/downloaddata)
- **信号与样本。** `strategy.py:191–201、266–310、332–345、385–387` 取每月首个交易日收盘形成权重，按 `config.yaml:14` 顺延一个交易日并以开盘价执行。宏观拟合截止界限为 2012-12-31，官方日志记录末个标签终点为 2012-12-04。`config.yaml:6–11`、`strategy.py:210–235、370–375、413、427–440` 先冻结拟合，再对 2013-01-02 至 2019-12-31 的样本内和 2020-01-02 至 2025-12-31 的样本外作连续持仓分段统计。样本内对照在分界处截断，样本外只计默认策略与 SPY 基准。代码可核对切分方式，参数的事前锁定仅有 `README.md:33` 的声明。
- **与论文及 README 的对应。** `README.md:5–11、28–41` 对核心设定和成交路径的描述与 `strategy.py:238–263、266–310、313–348、420–440` 一致。论文研究单股票与无风险资产下的连续时间 CARA 效用及确定性等价，用数值例子讨论信息价值。这里借用先验与精度更新思路，使用多 ETF、滚动协方差和约束均值–方差配置，输出历史收益指标。研究范围与 README 声明一致。`strategy.py:453` 的前视检查行是固定输出，本文结论依据执行路径和缓存日期检查。 [原论文第 2–5 节](https://arxiv.org/html/2610.14821#S2)

## 第二遍：滞后与幸存者偏差

- **价格时序。** 单独沿信号、权重、成交、计价重读。`strategy.py:270–287` 的历史切片止于信号日，权重索引为 `signals + lag`，`strategy.py:332–345` 的调仓先于当日收盘计价。`strategy.py:149–161、332–343` 对价格不做前填或后填，价格对齐后拒绝无效值，未安排调仓的日期保留旧仓。六个价格缓存从预热首日到样本终点拥有相同日期行，开收盘均为有限正值。
- **发布时间及标签。** `strategy.py:89–130、163–184、196–201` 使用月首前两个日历日的 ALFRED 历史版本，只取该版本中已经出现且月份已结束的观测，CPI 同比基期取同一版本。逐月核对了缓存中的版本日、观测月份和陈旧度。当前版 FRED 值只用于修订差异统计。`strategy.py:210–234、413、427–436` 的标签以相邻成交日开盘计算，其终点早于首个计分日，拟合及标准化在计分阶段冻结。未见成交后价格或后续发布值回流至当期信号。
- **上市、退市及指数成分。** `config.yaml:2` 中六只 ETF 在 2007-06-01 预热首日前均已成立，最晚的 BIL 于 2007-05-25 上市。缓存里没有基金成立前的报价。`strategy.py:59–74、141–161、409–410` 直接使用 ETF 本身的行情，无个股指数成分表的事后回填。历史上可以持有这六只基金，但代码和 `README.md:26` 未给出可在当时复现的选池规则，也没有纳入同期后来退市或清算的替代基金。全期有行情的要求带有事后可知条件，幸存者偏差仍在。 [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [EFA](https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf) · [IEF](https://www.ishares.com/us/products/239456/ishares-710-year-treasury-bond-etf) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [DBC](https://www.invesco.com/us/en/financial-products/etfs.html) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:332–344` 中，成交日 `d` 先以 `Open[d] / Close[d-1]` 把前收盘持仓市值重估至开盘。`strategy.py:313–329` 只用这些开盘市值、现金、已滞后的目标权重及摩擦率，求扣费后的总资产，再求目标头寸金额及买卖金额。等价的份额变化由该金额差除以 `Open[d]` 得到，现金余额由同一次开盘资金求解决定。`Close[d] / Open[d]` 在开盘调仓完成后才用于损益。基准走同一估值和求解路径（`strategy.py:438–440`）。

`strategy.py:59–69` 使用供应商复权开收盘价。日内开收盘共用复权因子，隔夜比率中的共同历史缩放相消，除权日的相邻因子变化体现公司行动。上述通过结论基于缓存中的总回报价和模拟份额。历史行情修订与真实除权现金流未另行核对。 [yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py) · `README.md:32`

## 参数敏感性

`config.yaml:13–37` 的主设定包括 60 日价格窗口、21 日预测期限、4% 年化先验溢价和 30% 漂移标准差、注意力容量 0.5、协方差收缩 0.20、岭惩罚 10、风险厌恶 4、单只风险 ETF 上限 45%、一个交易日的成交滞后、月首前两日的宏观版本截点，以及合计每边 10 bps 摩擦。`strategy.py:210–234、238–263、266–309、414–437` 给出了这些参数的作用路径。

以下均为官方日志的样本内数据（日志第 6–10、12 行，表内四舍五入）。日志记录了默认加五组对照。

| 设定 | CAGR | 相对 BIL 的超额 Sharpe | 最大回撤 |
| --- | ---: | ---: | ---: |
| 默认（60 日，价格＋宏观） | 1.31% | 0.126 | -22.53% |
| 45 日窗口 | 2.24% | 0.234 | -14.93% |
| 75 日窗口 | 0.94% | 0.081 | -20.90% |
| 纯价格更新 | 0.97% | 0.085 | -23.20% |
| 固定漂移信念 | 3.12% | 0.492 | -12.67% |
| 双倍摩擦 | 0.42% | 0.019 | -24.09% |

默认方案对窗口长度和费用敏感。缩短到 45 日，样本内收益和回撤改善，延长到 75 日，收益下降。双倍摩擦下超额 Sharpe 接近零。默认方案在样本内小幅领先纯价格更新，落后于低换手的固定信念对照。固定信念仍以滚动窗口更新市场风险协方差（`strategy.py:287–306`）。官方对照未覆盖注意力容量、风险厌恶、先验、收缩和岭惩罚的独立变化。样本外只有默认策略和 SPY，无法判断这些效应的跨样本稳定性。本会话未启动额外回测或敏感性探测，未调整参数。

## 建议

- 按固定 ETF 池及开盘摩擦假设归档现有结果，保留样本内对照和选池偏差说明。若继续归因，先冻结候选设定，对相同持有期、成本和风险口径的固定信念、纯价格和宏观版本做前瞻对照。
- 后续将 ETF 纳入、退市及清算规则写成以当时可见信息为准的条件。为缓存记录来源快照的下载时间和哈希，并用独立交易日历核对缺日。将成交日收盘扰动测试固化为回归检查。
