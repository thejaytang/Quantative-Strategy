# REVIEW（Codex 自审）— 749_signature_trading_a_path_dependent_exten

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话单独审查副本，未编写该策略。
- 审查时间：2026-11-27 19:45:11 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器的官方复跑。本会话未再次运行策略。编排器记录的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/749_signature_trading_a_path_dependent_exten_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-27 19:41:14 CET（Europe/Oslo）开始，退出码 0，耗时 2 秒，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/749_signature_trading_a_path_dependent_exten_self/codex_rerun_logs/rerun_20261127_194148.log`，实算 SHA-256 为 `6a2ab8e70b64595627e37118c4aae8fec50f9ef861b003f64efc3496ec5cd491`。该散列与 `backtest_results.md:8` 一致，内嵌日志与官方日志逐字节一致。

## 数字核对

以下为官方日志第 10–17 行原文。

```text
IS: {"cagr": 0.0025447846834960597, "ann_vol": 0.0942076927141247, "sharpe": 0.07425113139194953, "sharpe_excess": 0.03460272171927129, "max_drawdown": -0.20583245319906862, "total_return": 0.01534569646928663, "turnover": 22.140304975444142, "n_trades": 2970}
OOS: {"cagr": 0.10952875313892507, "ann_vol": 0.13512486817453992, "sharpe": 0.8369452967336506, "sharpe_excess": 0.6496690136039196, "max_drawdown": -0.20558683147484935, "total_return": 1.0665858159177128, "turnover": 24.41791905176271, "n_trades": 3481}
FULL: {"cagr": 0.05877690226332777, "ann_vol": 0.11803675901212154, "sharpe": 0.5430450244598996, "sharpe_excess": 0.4130327079787722, "max_drawdown": -0.20583245319906862, "total_return": 1.0982990145765004, "turnover": 23.366176771872485, "n_trades": 6451}
BENCHMARK: {"cagr": 0.07874771454020646, "ann_vol": 0.09288299255625204, "sharpe": 0.8626576077426689, "sharpe_excess": 0.6976803593263932, "max_drawdown": -0.22778013013535592, "total_return": 1.674082150906179, "turnover": 0.28319469549961485, "n_trades": 150}
BENCHMARK: Equal-weight SPY, TLT, GLD, same fill and cost rules
BENCHMARK_IS: {"cagr": 0.036109784673257206, "ann_vol": 0.07439106569053111, "sharpe": 0.5141089881011303, "sharpe_excess": 0.46378941892325515, "max_drawdown": -0.10488311404066764, "total_return": 0.23683675385673575, "turnover": 0.34024176235630016, "n_trades": 60}
BENCHMARK_OOS: {"cagr": 0.1167249054002566, "ann_vol": 0.10618213364424968, "sharpe": 1.0930116045019365, "sharpe_excess": 0.8549669428990052, "max_drawdown": -0.22778013013535603, "total_return": 1.162033221092282, "turnover": 0.23425090518507222, "n_trades": 90}
PARAM_COMBOS_TRIED: 7
```

`backtest_results.md:15–33` 的行情缓存时间、六个样本内场景、各区间及等权基准指标、组合数和 `RESULTS_JSON` 全部匹配。日志第 19 行的 JSON 与第 10–13 行对应指标一致。样本内 2970 笔、样本外 3481 笔，合计 6451 笔，与 `backtest_results.md:9` 一致。成交笔数按应用现金约束后实际发生的单资产买卖计数，两个区间的策略确有模拟成交（`strategy.py:200–219`、`strategy.py:253–259`、`strategy.py:341–351`）。

## 主要问题

1. **中｜固定资产池含回溯选品和存续偏差。** 直接指定 SPY、TLT、GLD，要求行情日期一致，缺失时拒绝运行，缺少按当时信息定义的候选范围和退市处理。三只 ETF 在评估开始前已存在，但没有证据表明这些标的在评估起点以一套事前规则确定。README 已披露该偏差，结论限于这组固定标的（`config.yaml:2–9`、`strategy.py:41–64`、`strategy.py:67–93`、`README.md:44`）。
2. **中｜开盘成交及分配再投资依赖简化假设。** 模型以观测到的开盘价计算数量并以该价格为基准同时模拟成交。每边 3 bps 滑点和 2 bps 手续费确实计入，先卖出再按可用现金缩减买入。5% 阈值作用于缩减买入前的目标名义换手。模型允许零碎份额，使用固定滑点，未建模开盘可成交量或随下单规模变动的冲击。除息分配立即计入已有持仓估值，可影响同日开盘资金分配，简化了应收款与实际到账时点（`strategy.py:104–115`、`strategy.py:200–219`、`config.yaml:21–24`、`README.md:15`、`README.md:28–29`、`README.md:44`）。
3. **低｜完整性检查可漏掉各标的共同缺失的交易日。** 拉取路径比较各标的日期索引，缓存校验检查排序、重复、边界和有限数值。两条路径均没有与交易所日历逐日核对。如果各标的同时缺失同一日，持有期、特征滞后和成交日期会按剩余记录推进。这是代码的校验盲点，本次未逐日核对缓存与交易所日历（`strategy.py:48–64`、`strategy.py:75–93`、`strategy.py:230–235`）。
4. **低｜复跑目录的记录口径不同。** `backtest_results.md:5–8` 记录原策略目录的命令及归档日志路径，编排器交给本次审查的命令和日志指向副本。副本中 `logs/run_20261127_194114.log` 与交付的复跑日志逐字节相同，退出码和耗时取自编排器记录。这项路径差异不影响数字核对或结论。

对照原论文和 `README.md:7–15`，代码保留了路径签名与均值–方差配置思路，以一阶净变动、二阶面积和协变坐标作为特征，用已结束区块直接估计损益矩，惩罚区块内累计损益方差并对协方差矩阵作岭正则化。论文的高阶期望签名、shuffle 乘积及 TLT 动量示例与此处采用的三资产日频配置不同。README 已说明这些改动，代码与其对模型和执行规则的描述实质一致（`strategy.py:125–187`、`strategy.py:190–219`）。[原论文第 3–5 节](https://arxiv.org/html/2308.15135)

## 数据与滞后

- 唯一行情入口是 `yfinance.download` 获取的免费公开 Yahoo Finance 日线及分配记录。缓存的标的、日期和首次取数时间与配置及日志一致。持仓标的是 SPY、TLT、GLD，`^VIX` 仅作特征，BIL 仅用于事后超额夏普，闲置现金按零收益处理。代码无 CRSP、WRDS、PERMNO、加密货币抓取、付费数据接口或券商下单接口（`strategy.py:20–23`、`strategy.py:41–99`、`strategy.py:102–122`、`strategy.py:239–281`、`config.yaml:2–11`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/) · [Yahoo Finance 历史行情](https://finance.yahoo.com/quote/SPY/history/)
- ETF 在交易日 t 收盘形成的信号用于下一交易日开盘。VIX 先以 `diff().shift(1)` 滞后一日，再随组合特征滞后一日，因此交易日 t 的 VIX 日终值最早影响 t+2 开盘。这覆盖了 VIX 常规时段可能晚于 ETF 收盘的时差。ETF 分配按除息日开盘已知处理，缓存中的分配记录只含除息日期和金额，未带原始公告时刻或历史修订版本（`strategy.py:59–62`、`strategy.py:104–122`、`strategy.py:226–255`、`config.yaml:10–11`）。[Cboe 指数方法](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf) · [NYSE 交易时段](https://www.nyse.com/trade/trading-information)
- 样本内为 2013-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。评估前的历史用于预热和初始拟合，样本内按季度扩展训练。首个样本外开盘按 2018-12-31 截止重拟合一次，随后冻结标准化参数与系数，仓位和现金延续。六项替代设定只在截到样本内末日的数据上运行。代码确实隔开拟合与样本外评估，现有材料无法确认研究阶段是否在选定默认参数前已看过样本外历史（`config.yaml:5–11`、`strategy.py:150–164`、`strategy.py:222–259`、`strategy.py:322–349`、`README.md:27`）。

## 第二遍：滞后与幸存者偏差

- 独立于首遍，重新沿取数、特征、标签、拟合和撮合复读。签名窗口最后一行是信号日，`filled_features[lag:] = features[:-lag]` 是整行滞后。交易在后续开盘执行，收盘估值在撮合之后，未见同一收盘信号按该收盘价成交。行情路径没有前填或后填缺价，同日缺口及分配的限制见上节（`strategy.py:41–64`、`strategy.py:75–93`、`strategy.py:125–146`、`strategy.py:226–257`）。
- 训练第 `i` 行的收益标签从第 `i` 日开盘到第 `i+1` 日开盘。训练切片右端 `stop` 不含在内，且 `stop <= cutoff <= signal`，故最后纳入的标签最晚在信号日开盘已完成。样本外 `cutoff` 封顶于样本内末日。VIX 的额外滞后与 BIL 的事后用途均已复查，日线缓存无法逐笔重建供应商更正及分配公告时点（`strategy.py:114–121`、`strategy.py:150–164`、`strategy.py:230–251`、`strategy.py:262–278`）。
- 资产池逐只使用 ETF 历史行情，不读取当前或事后指数成分名单。SPY、TLT、GLD 与参照 BIL 均在 2007-06-01 下载起点前已成立，未见上市前价格回填。固定清单仍以现存标的回看全期，代码未覆盖退市、替换或实时筛选，完整覆盖要求也不能作为当年的入池规则（`config.yaml:2–9`、`strategy.py:41–93`、`README.md:44`）。[SPY 资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [TLT 资料](https://www.ishares.com/us/products/239454/ishares-202026-treasury-bond-etf) · [GLD 资料](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [BIL 资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日开盘持仓按昨收持仓金额乘以 `今日开盘价 / (昨收价 - 今日除息分配)` 得到。开盘权益为这部分持仓加现金，目标名义金额差额为 `开盘权益 × 目标权重 - 开盘持仓金额`，除以今日开盘价得到拟成交份额。换手阈值、卖出回款、含摩擦买入金额和最终等比缩减均在开盘口径下计算。成交日收盘价直到撮合后的 `positions = at_open * market.intraday[day]` 才进入持仓估值。拟成交份额、实际成交名义金额及调仓后开盘仓位均未用成交日收盘价或后续价格反推（`strategy.py:104–115`、`strategy.py:200–219`、`strategy.py:245–259`）。以开盘价同时定量和模拟撮合是此处接受的模型假设。本结论来自执行路径静态检查，本会话未重复 `README.md:33–36` 的扰动试验。

## 参数敏感性

默认窗口为 60 个交易日、签名二阶、训练区块 20 日、最少 50 个区块、风险厌恶 6、中途风险权重 0.5、协方差岭系数 1、单资产目标上限 65%。执行参数为 5% 双边目标换手阈值、每边 2 bps 手续费和 3 bps 滑点，组合及 VIX 各滞后一日（`config.yaml:10–29`）。下表仅使用官方日志第 4–10 行，CAGR 转为百分比，各项四舍五入到三位小数。

| 样本内设定 | CAGR | 相对 BIL 的超额夏普 | 年化双边换手（倍） |
| --- | ---: | ---: | ---: |
| 基线（60 日、风险厌恶 6、二阶） | 0.254% | 0.035 | 22.140 |
| 窗口 45 日 | 0.698% | 0.081 | 29.852 |
| 窗口 75 日 | 0.321% | 0.039 | 21.959 |
| 风险厌恶 4 | -0.760% | -0.066 | 26.847 |
| 风险厌恶 8 | 0.853% | 0.098 | 17.953 |
| 仅一阶 | 0.623% | 0.072 | 19.327 |
| 手续费和滑点同时翻倍 | -0.849% | -0.083 | 22.129 |

样本内基线净收益很薄。费用与滑点同时翻倍，或把风险厌恶由 6 降至 4，均使样本内 CAGR 和超额夏普转负。45 日窗口提高换手。仅一阶的样本内表现优于默认二阶，现有检查未显示二阶带来增益。默认策略样本外有正收益，但 CAGR 和超额夏普仍低于同规则等权基准，换手明显更高（官方日志第 10–16 行）。区块长度、中途风险权重、岭系数、目标上限和换手阈值没有单独变化的结果，其敏感程度未知（`strategy.py:323–339`）。本次只使用既有样本内敏感性结果，未新增探针、未选新参数，也未用样本外结果调参。

## 建议

1. 入库沿用已回测状态并保留同规则等权对照。用事前可执行的资产池规则记录当时可用标的、上市及退市处理，以评估已披露的回溯选品影响。
2. 在后续执行研究中按交易所日历核对缺日，将除息应收与可用现金分开，并用可用报价及开盘成交量检验目前的固定滑点假设。
3. 如需继续评估参数，先在样本内确定检验范围，优先比较一阶与二阶、费用和换手阈值。继续以同资产等权作为对照。
