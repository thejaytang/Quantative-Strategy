# REVIEW（Codex 自审）— 622_portfolio_choice_with_competing_precauti

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-27 18:40:42 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/622_portfolio_choice_with_competing_precauti_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-27 18:31:15 CET（Europe/Oslo）启动，退出码 0，耗时 18 秒。本会话复用该正式复跑，未再次运行策略。日志为 `/workspace/codex_runs/quant_burn/review_runs/622_portfolio_choice_with_competing_precauti_self/codex_rerun_logs/rerun_20261127_183153.log`。实算 SHA-256 为 `98b33e272dbf09f4e635d4a4244495972e6eac2d0ad4d3a76774abf2247a20d4`，与 `backtest_results.md:8` 一致。结果文件第 5、7 行列的是原目录路径，运行时间、退出码及日志内容一致。

## 数字核对

`backtest_results.md:15–31` 的日志块与复跑文件逐字节一致。策略和基准的样本内、样本外、全样本三组指标均逐字段与 `RESULTS_JSON` 相符，实际回测日期为 2013-01-02 至 2025-12-31。策略在两个区间均有模拟成交，样本内 12 笔，样本外 68 笔，全期 80 笔，与 `backtest_results.md:9` 相符。成交计数按达到金额阈值的 ETF 腿累计（`strategy.py:154–162`、`strategy.py:242–243`）。

以下逐字摘录复跑日志第 3–16 行。

```text
ROBUSTNESS (IS ONLY)
  annual_shock_intensity=0.15: {"cagr": 0.11154913258548005, "ann_vol": 0.12746626582777074, "sharpe": 0.8936742092074447, "sharpe_excess": 0.8639278671153335, "max_drawdown": -0.19348930612829052, "total_return": 0.8845491623510184, "turnover": 0.29995190300347774, "n_trades": 8}
  annual_shock_intensity=0.25: {"cagr": 0.10733438707612852, "ann_vol": 0.1267071739192049, "sharpe": 0.8682695804729965, "sharpe_excess": 0.8383504523416414, "max_drawdown": -0.19348930612828974, "total_return": 0.8421343510018804, "turnover": 0.3612522430631387, "n_trades": 12}
  accumulation_priority=0.35: {"cagr": 0.12766476475660138, "ann_vol": 0.12219961114636071, "sharpe": 1.0446721006003488, "sharpe_excess": 1.0137580253026321, "max_drawdown": -0.1302293027107322, "total_return": 1.054309793099041, "turnover": 0.6948602734850137, "n_trades": 14}
  accumulation_priority=0.45: {"cagr": 0.11154913258548005, "ann_vol": 0.12746626582777074, "sharpe": 0.8936742092074447, "sharpe_excess": 0.8639278671153335, "max_drawdown": -0.19348930612829052, "total_return": 0.8845491623510184, "turnover": 0.29995190300347774, "n_trades": 8}
  cost_and_slippage_x2: {"cagr": 0.10713444764788882, "ann_vol": 0.12671082116151225, "sharpe": 0.8668225324394466, "sharpe_excess": 0.8369048503863069, "max_drawdown": -0.1934893061282904, "total_return": 0.8401422028118053, "turnover": 0.3611112422115665, "n_trades": 12}
IS: {"cagr": 0.10733438707612852, "ann_vol": 0.1267071739192049, "sharpe": 0.8682695804729965, "sharpe_excess": 0.8383504523416414, "max_drawdown": -0.19348930612828974, "total_return": 0.8421343510018804, "turnover": 0.3612522430631387, "n_trades": 12}
BENCHMARK IS: {"cagr": 0.07233765557919503, "ann_vol": 0.075531550714191, "sharpe": 0.9625770751834889, "sharpe_excess": 0.912267843564756, "max_drawdown": -0.11343494263939835, "total_return": 0.5196676324178722, "turnover": 0.32077197354725545, "n_trades": 144}
OOS: {"cagr": 0.10200517692645805, "ann_vol": 0.17907607014919188, "sharpe": 0.6323298718708482, "sharpe_excess": 0.49098570833219596, "max_drawdown": -0.33717247290895835, "total_return": 0.970678876875112, "turnover": 1.6445016549117637, "n_trades": 68}
BENCHMARK OOS: {"cagr": 0.11341097999917249, "ann_vol": 0.11635483689682644, "sharpe": 0.9817194463900414, "sharpe_excess": 0.7642500027066877, "max_drawdown": -0.2010482303706398, "total_return": 1.1176195379957021, "turnover": 0.2377482962489129, "n_trades": 168}
FULL: {"cagr": 0.10446287130825094, "ann_vol": 0.15705555840281626, "sharpe": 0.7115228806410727, "sharpe_excess": 0.6136676312842441, "max_drawdown": -0.3371724729089588, "total_return": 2.630255253885442, "turnover": 1.0519308255871693, "n_trades": 80}
BENCHMARK FULL: {"cagr": 0.09425246143641308, "ann_vol": 0.09959931740736887, "sharpe": 0.9543603374516121, "sharpe_excess": 0.8001426925313747, "max_drawdown": -0.20104823037064012, "total_return": 2.2180778696677503, "turnover": 0.276086446927964, "n_trades": 312}
PARAM_COMBOS_TRIED: 6
已回测
```

## 主要问题

1. **严重度 中｜样本外是回溯切分。** 2013–2018 年为样本内，2019–2025 年为样本外，组合跨切分日续跑。扰动用截断后的样本内行情，基准配置在代码中固定，但日志无法证明开发过程中先冻结了配置再查看样本外表现。论文于 2026 年首次发布，整个评价区间均早于发布日。样本外策略的 CAGR、Sharpe 和超额 Sharpe 均低于同成本的 60/40 基准，回撤更深（`config.yaml:6–10`、`strategy.py:247–251`、`strategy.py:262–286`、复跑日志第 11–12 行）。[arXiv 版本记录](https://arxiv.org/abs/2606.03158)
2. **严重度 中｜固定基金选择带来幸存者偏差。** 回测从历史起点沿用三只现存基金，缺少当时留档的选品依据和对已清算基金的覆盖。偏差方向及规模无法由单一组合衡量，README 已披露（`config.yaml:2–7`、`strategy.py:29–36`、`README.md:31`）。
3. **严重度 低｜缓存复用绕过行情校验。** 缓存命中后直接返回。下载分支会检查现有记录的有限性、正值、日期顺序和末端新鲜度，缺少交易日历核对，整日行情缺失可能令下一条记录被当作下一交易日。本次只读检查确认缓存日期严格递增且三只基金的开收盘值均有限、为正（`strategy.py:36–40`、`strategy.py:49–60`、`strategy.py:174–179`）。
4. **严重度 低｜开盘成交与现金流作了简化。** 回测假设可分割的合成份额可以按单一开盘标记完成全部调仓，按双向名义金额扣固定摩擦。盘口深度、部分成交、税务及股息实际到账时间均未建模。开盘定量、固定费用及合成份额口径与 README 相符（`strategy.py:139–162`、`strategy.py:185–195`、`README.md:24–25`）。

论文与 README 的核心描述一致。论文第 5 节先处理单目标延续价值，再比较应急可负担时必付与积累到期时可选择支付的分支。代码保留这两种支付规则，使用月度离散 Bellman 递推、经验行情和有限应急尾期替代论文的连续模型。历史组合按周期重置目标基准，提款只进入求解情景。论文第 7 节的家庭校准与这里的无提款 ETF 收益是两种不同的评估口径（`strategy.py:75–136`、`strategy.py:197–219`、`README.md:7–13`）。[论文第 5 节](https://arxiv.org/html/2606.03158v2#S5) · [论文第 7 节](https://arxiv.org/html/2606.03158v2#S7)

## 数据与滞后

- 行情来源限于 `yfinance` 获取的 Yahoo Finance 免费公开日线，标的为 SPY、SHY 与 BIL。缓存快照的拉取时间为 `2026-11-27T17:29:12+00:00`，与日志一致。SPY 和 SHY 参与模拟成交，BIL 用于财富计价、情景相对收益及超额 Sharpe。代码无 CRSP、WRDS、PERMNO、加密货币抓取、付费 API、券商接口或外部下单路径（`config.yaml:2–5`、`strategy.py:11–21`、`strategy.py:28–50`、`strategy.py:178–198`、`strategy.py:225–243`）。[Yahoo Finance 公开历史日线](https://finance.yahoo.com/quote/BIL/history/)
- 默认在每月首个共同报价日收盘生成目标权重，下一共同报价日开盘成交，滞后一交易记录。策略与 60/40 基准共用执行路径。成本为 2 bp、滑点为 3 bp，买入和卖出的绝对开盘名义金额均合计扣 5 bp。滑点按费用建模，Bellman 转移中未计执行摩擦。日末估值及 Sharpe 口径与 README 披露相符（`config.yaml:11–16`、`strategy.py:139–162`、`strategy.py:171–219`、`strategy.py:225–243`、`strategy.py:286–288`、`README.md:13`、`README.md:23–27`）。

## 第二遍：滞后与幸存者偏差

- **信号与执行。** 单独重读取价、情景切片、信号入队和成交路径。收盘估值进入当期信号后，只写入 `pending[day + lag]`，后续交易日开盘先执行，随后才读取当天收盘。预先形成的月度收益数组以 `searchsorted(day, side="right") - 1` 截取，切片中最后一段收益的结束开盘索引为 `fill_indices[completed]`，至多等于信号日。按官方缓存的日期复核了全部调仓时点的索引关系。代码无前向填充、未来收益标签或需另外滞后的宏观、财报、家庭支出输入。复权历史的可用性限制见成交数量检查（`strategy.py:44–60`、`strategy.py:171–180`、`strategy.py:191–219`）。
- **基金与指数。** SPY、SHY、BIL 的成立日期分别为 1993-01-22、2002-07-22 和 2007-05-25，均早于缓存首日 2007-07-02。三只基金在快照期间均有开收盘值，程序没有上市前回填、退市替换或按今日指数成分回建历史。按代码中的固定代码配置，当时就能观察这些 ETF 的行情。缺少事前选品记录以及退市基金覆盖的偏差仍然存在（`config.yaml:2–10`、`strategy.py:29–60`、`README.md:31`）。[SPY 发行人](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [SHY 发行人](https://www.ishares.com/us/products/239452/ishares-132026-treasury-bond-etf) · [BIL 发行人](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `execute` 接收上一期持仓、现金、已排队的权重和成交日 `opening[day, :2]`。它用当前合成份额乘开盘价，计算调仓前资产金额及总值，通过二分法求扣除买卖摩擦后的目标金额，再以目标金额除以同一开盘价得到新份额。成交金额为目标与原持仓开盘金额的绝对差，剩余现金也在开盘计算完毕。成交日收盘仅在执行之后进入日末估值及后续信号，未用于当日成交的数量、名义金额或剩余现金（`strategy.py:139–162`、`strategy.py:191–219`）。

`auto_adjust` 上游用同日复权收盘与原收盘之比换算开盘。标准分红或拆股对截至成交时点的同一资产历史施加共同倍数时，合成份额按倒数缩放，开盘持仓金额和成交名义金额不变，月度相对收益及归一化财富也不变。缓存仅保留复权值，无法逐笔比对裸开盘定量或排除供应商非比例修订。上述判断适用于披露的复权开盘模拟（`strategy.py:44–50`、`strategy.py:142–162`、`strategy.py:178–180`、`strategy.py:208–218`、`README.md:25`）。[yfinance 复权实现](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py) · [Yahoo Finance 复权口径](https://finance.yahoo.com/quote/BIL/history/)

## 参数敏感性

- 主要参数包括 60 个月情景回看、36 个月积累周期、0.20 年应急强度、0.40 积累优先级、两组目标金额区间（周期起始财富的 65%–95% 与 104%–126%）、60 个月应急尾期、0% 至 100% 的六档股票权重、财富上界 4.0、801 点财富网格和 31 点目标求积。执行相关参数为 1 日滞后和 2 bp 成本加 3 bp 滑点（`config.yaml:11–32`、`strategy.py:75–136`）。
- 仅采用正式日志的五项单因素样本内扰动。应急强度为 0.15 时，样本内 CAGR 由 10.7334% 变为 11.1549%，成交笔数由 12 降至 8。强度 0.25 的各项指标与基线相同。积累优先级 0.35 时，CAGR 为 12.7665%，Sharpe 为 1.0447，年化换手由 36.13% 升至 69.49%。优先级 0.45 的指标与强度 0.15 的变体相同。费用和滑点同倍增加至两倍时，CAGR 为 10.7134%，成交仍为 12 笔（复跑日志第 3–9、15 行，`strategy.py:262–279`）。
- 样本内扰动显示，积累优先级影响配置路径和换手，应急强度的影响较小，固定摩擦翻倍的影响在样本内有限。样本外基线换手明显更高，无法把样本内费用结论外推。短窗口下情景依赖市场阶段，离散权重与达标阈值会令配置跳档，尾期结算及财富网格也会影响临界决策。正式日志未覆盖这些参数或其交互，样本外稳健性缺少证据。本会话未做额外探测、调参或样本外搜索（`strategy.py:75–136`、`strategy.py:262–279`、复跑日志第 3–11 行）。

## 建议

- 入库时保留“已回测”口径，附原始日志及哈希，注明样本外为回溯切分、固定基金选择及相对基准的样本外表现。
- 若后续开展前瞻评估，事前冻结基金选择依据、模型参数与成本假设。归档带哈希的行情和公司行动数据，复用缓存时按交易日历核查，并以未做分红复权的开盘、当时已知的公司行动及实际股数口径复核定量。
