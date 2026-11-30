# REVIEW（Codex 自审）— 866_smart_predict_then_optimize_paradigm_for

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略。
- 审查时间：2026-11-28 04:41:04 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的正式复跑结果。本会话未重新运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/866_smart_predict_then_optimize_paradigm_for_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 04:36:57 CET（Europe/Oslo），耗时 3 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/866_smart_predict_then_optimize_paradigm_for_self/codex_rerun_logs/rerun_20261128_043711.log`，实算 SHA-256 为 `665bb141a0e0f635ebbd2b5e33bbe3e54156fddd8450ecee53167529d9ef0adf`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 记录原目录及其日志路径，工作目录和日志路径与复跑副本的记录不同。副本中保留的 `logs/run_20261128_043657.log`、正式复跑日志及结果文档内的日志正文逐字节一致。

## 数字核对

`backtest_results.md:15–28` 与复跑日志全文一致。逐项对照了样本内、样本外、全样本和 SPY 基准的分段指标与 `RESULTS_JSON`。样本内 292 笔、样本外 237 笔，合计 529 笔，与 `backtest_results.md:9` 一致。代码按单只 ETF 的买卖金额超过浮点阈值计一笔，初始建仓也计入。两个分段均有模拟成交，主入口也要求两段成交笔数均大于零（`strategy.py:248–255`、`strategy.py:318–323`、`strategy.py:371–379`）。三个区间的 CAGR 和夏普均低于同费用买入并持有的 SPY，样本外波动及最大回撤幅度低于 SPY。

官方日志第 3–10 行原文如下。

```text
ROBUSTNESS IS training_sessions_231: {"cagr": 0.033780907495756685, "ann_vol": 0.1558686899608539, "sharpe": 0.2923661880310841, "sharpe_excess": 0.228922951294031, "max_drawdown": -0.3477667694542075, "total_return": 0.18039679999043834, "turnover": 4.00943261703217, "n_trades": 284}
ROBUSTNESS IS training_sessions_273: {"cagr": 0.014608929383512326, "ann_vol": 0.1529403141354487, "sharpe": 0.17259653668267716, "sharpe_excess": 0.10797130746553643, "max_drawdown": -0.3546460523847552, "total_return": 0.0750865068993456, "turnover": 4.441514634474847, "n_trades": 289}
ROBUSTNESS IS higher_cost: {"cagr": 0.002583460560716677, "ann_vol": 0.14708330265969996, "sharpe": 0.09241503859373501, "sharpe_excess": 0.02526256418186622, "max_drawdown": -0.3228495116874526, "total_return": 0.012963475254375467, "turnover": 2.8071091170713496, "n_trades": 300}
ROBUSTNESS IS least_squares: {"cagr": -0.020001154537711563, "ann_vol": 0.14835478736337077, "sharpe": -0.06070013533264213, "sharpe_excess": -0.1271870156148879, "max_drawdown": -0.3432573721521509, "total_return": -0.09593957480382975, "turnover": 3.3176314314459816, "n_trades": 273}
IS: {"cagr": 0.015453403151939327, "ann_vol": 0.1574473070262536, "sharpe": 0.17739169048473813, "sharpe_excess": 0.11462035690377248, "max_drawdown": -0.3476128487579804, "total_return": 0.079560883133037, "turnover": 4.146583591463372, "n_trades": 292}
OOS: {"cagr": 0.06725204731936607, "ann_vol": 0.11785284795513494, "sharpe": 0.6113197246791986, "sharpe_excess": 0.37340271069260345, "max_drawdown": -0.19777205019126853, "total_return": 0.2963774692570027, "turnover": 2.798919229115317, "n_trades": 237}
FULL: {"cagr": 0.038139421911217, "ann_vol": 0.14121764491439603, "sharpe": 0.3365143224987695, "sharpe_excess": 0.20938141882142394, "max_drawdown": -0.3476128487579804, "total_return": 0.39951840558486795, "turnover": 3.5480848357586465, "n_trades": 529}
BENCHMARK SPY: {"is": {"cagr": 0.1528449817085007, "ann_vol": 0.1886307870598504, "sharpe": 0.8491414657486375, "sharpe_excess": 0.7967397149012293, "max_drawdown": -0.3371727036119301, "total_return": 1.0340626341010544, "turnover": 0.19928170018289632, "n_trades": 1}, "oos": {"cagr": 0.13547344290283503, "ann_vol": 0.16483809268823535, "sharpe": 0.8533756271741513, "sharpe_excess": 0.6832013926278259, "max_drawdown": -0.2449638204750687, "total_return": 0.6597820203731748, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14509770209280526, "ann_vol": 0.17841918692016495, "sharpe": 0.8491903666790799, "sharpe_excess": 0.7485594823647203, "max_drawdown": -0.3371727036119301, "total_return": 2.376100588393856, "turnover": 0.1107805474282296, "n_trades": 1}}
```

## 主要问题

1. **高｜资产池事后锁定。** `config.yaml:2` 固定七只 ETF，`strategy.py:55–58`、`strategy.py:122–127` 要求名单内标的全段报价完整，`strategy.py:259–264` 共用这一名单。基金在回测起点前已存在，但清单没有可追溯至起点的选取规则或名单记录，也缺少退市、清算及替补处理。结果受事后选择及幸存者偏差影响，影响幅度未知。`README.md:43–45` 已披露。
2. **中｜开盘成交和费用均为模拟假设。** `strategy.py:235–255`、`strategy.py:274–285` 按复权开盘价同时估值、定量和模拟成交，允许分数份额，按单边成交额计 50 bps 手续费与 2 bps 滑点（`config.yaml:10–11`）。买卖金额分别纳入费用，费用从现金预算扣除。模型未单独模拟开盘价差、部分成交、市场冲击、税费及分配实际到账和再投资时点。`README.md:30–31`、`README.md:46` 已披露。
3. **中｜样本外为回顾性滚动评估，训练标签重叠。** `strategy.py:197–231` 每次只拟合当时已成熟的样本。`strategy.py:327–331`、`strategy.py:371–375` 将同一条连续组合路径按 2021-01-01 分段，分界后按固定配置继续滚动拟合。日频训练行的 21 个交易日标签高度重叠，实际持有区间按月历变化，训练费用参考为漂移等权组合，信号端用策略自身持仓。现有结果无法说明配置在历史分界前已冻结（`config.yaml:7`、`config.yaml:13–15`、`strategy.py:294–300`、`README.md:45–47`）。
4. **低｜整日缺报可能通过日期校验。** `strategy.py:112–127` 校验首尾覆盖、日期顺序和已出现日期上的价格，缺少与交易所日历逐日比对。若供应商遗漏所有标的的同一交易日，按行推进的调仓日、成交滞后或标签跨度可因此移位（`strategy.py:202–207`、`strategy.py:262–269`、`strategy.py:294–300`）。
5. **低｜论文对应关系限于所实现的方法。** 本实现对应带换手惩罚的 SPO+ 配置。论文使用滚动时间顺序验证、Optuna 和成交量特征，正文未给出 ETF 代码、行情供应商及准确成交时点。本实现采用固定超参数、不含成交量，并按模拟的开盘名义成交额扣费，另计滑点。差异与 README 的说明相符，官方日志评估的是这套配置（`README.md:9–17`、`README.md:48`、`strategy.py:131–149`、`strategy.py:223–231`、`strategy.py:274–299`）。[论文第 3–4 节](https://arxiv.org/html/2601.04062v3)

## 数据与滞后

唯一行情来源是免费公开的 Yahoo Finance 日线。数据入口先读本地快照，缺失时才通过 `yfinance.download` 下载 `config.yaml:2–8` 指定的美国 ETF（`strategy.py:31–67`、`strategy.py:81–109`）。缓存首行的获取时间与日志第 1 行一致。所审入口无 CRSP、WRDS、PERMNO、加密资产行情、付费接口、券商 API 或真实下单代码。

价格特征按日收盘计算。常规行情的可用时点按当日收盘后处理，执行延至下一交易日开盘。没有宏观发布、财报、成分公告等需要另设公布滞后的特征。BIL 只用于计算事后超额夏普（`strategy.py:131–149`、`strategy.py:294–300`、`strategy.py:307–319`、`strategy.py:355–377`）。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)

## 第二遍：滞后与幸存者偏差

- **时序与标签。** 单独沿入口重读：每月首个交易日收盘后把目标放入 `pending[t+lag]`，`lag` 至少为 1。对应交易日先按开盘成交，再读取收盘估值。信号日为 `t` 时，训练行 `r` 的标签终点 `r+lag+horizon` 至多为 `t` 日开盘，标准化只用这些训练行。滚动及指数均值均向后取历史，所审代码拒绝已有日期上的无效开收盘报价，未对报价前向或后向填充（`config.yaml:9`、`strategy.py:100–101`、`strategy.py:49–58`、`strategy.py:112–149`、`strategy.py:197–231`、`strategy.py:277–300`）。
- **发布时点。** 普通收盘行情与训练标签的日内顺序相符。快照为事后取得，没有各历史日的发布时戳或修订版本。`auto_adjust=True` 按同日 `Adj Close / Close` 将开盘价换算成总回报口径。若某次未来公司行动对截至当时的每只 ETF 历史价格只施加常数缩放，该缩放在特征、标签及已有仓位的开盘市值中抵消。数据修订及公司行动历史版本仍无法从这个快照逐日重建（`strategy.py:49–51`、`strategy.py:131–149`、`strategy.py:223–231`、`strategy.py:235–255`、`README.md:36–37`）。[yfinance 复权实现](https://raw.githubusercontent.com/ranaroussi/yfinance/1.8.0/yfinance/utils.py)
- **名单与上市。** 缓存中七只组合 ETF 和 BIL 从 2014-06-02 预热首日到 2024-12-31 末日，所有记录行都有有限且为正的开、收盘价。发行方资料也表明各基金在预热前已成立。代码直接使用 ETF 份额行情，未按事后指数成分选股，所见数据未显示模拟持有上市前或退市后标的。回顾性固定名单和全期完整报价要求仍依赖事后信息，实时无法事先保证未来无缺报或退市（`config.yaml:2–8`、`strategy.py:55–58`、`strategy.py:122–127`、`strategy.py:259–265`、`README.md:44`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[EFA](https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf)、[IEF](https://www.ishares.com/us/products/239456/ishares-short-treasury-bond-etf)、[TLT](https://www.ishares.com/us/literature/fact-sheet/tlt-ishares-20-year-treasury-bond-etf-fund-fact-sheet-en-us.pdf)、[GLD](https://www.spdrgoldshares.com/usa/gld/)、[DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)、[VNQ](https://advisors.vanguard.com/investments/products/vnq/vanguard-real-estate-etf)、[BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:280–286` 将先前目标、旧份额、现金、费率和成交日 `opens[session]` 传给数量求解器。`strategy.py:235–255` 按开盘价估算旧持仓和开盘组合价值，以开盘名义额二分求解扣费后的目标市值，再除以同一开盘价得到新份额。买卖名义额为新旧市值之差的绝对值，现金余量也由这些开盘输入求出。函数返回后才在 `strategy.py:288–292` 按成交日收盘估值。信号收盘权重只供之后的成交使用（`strategy.py:294–300`）。判定针对复权等效份额的回测执行逻辑。数据层的复权、修订和到账限制见第二遍。

## 参数敏感性

主参数是月度调仓、1 个交易日滞后、252 日滚动训练窗口、21 日标签、30% 单项目标权重上限、50 bps 手续费及 2 bps 滑点。训练使用 Adam，20 轮、批量 63、学习率 0.001、固定种子 866。技术特征的固定窗口也会影响预测（`config.yaml:9–22`、`strategy.py:131–149`、`strategy.py:169–194`）。

- **窗口敏感。** 官方样本内日志中，窗口从 252 日缩至 231 日，CAGR 约由 1.55% 升至 3.38%，延至 273 日约为 1.46%。改用最小二乘在相同特征和配置求解器下约为 −2.00%。缩短窗口和更换预测方法都明显改变结果，两个窗口扰动不足以确定稳定区间（日志第 3、4、6、7 行）。
- **费用敏感。** 手续费升至 100 bps 后，样本内 CAGR 约为 0.26%，年化换手同步下降。费用变体也提高了 SPO+ 训练和信号优化中的换手惩罚，因此是配置和执行费用的联合敏感性（`strategy.py:229–231`、`strategy.py:274–299`、`strategy.py:340–349`，日志第 5、7 行）。
- **覆盖有限。** 默认规格及四项样本内变体合计五种，SPY 固定基准另列。变体输入在分界前已截断。`label_sessions`、权重上限、滞后、独立滑点和训练超参数的敏感性未被这组对照覆盖。分段线性配置按净边际收益排序，接近排序阈值时，小幅预测变化可改变权重分配（`strategy.py:152–166`、`strategy.py:335–351`、`strategy.py:371–373`，日志第 12 行）。本会话仅使用正式日志和代码，未做额外探测、调参或样本外选择。

## 建议

1. 后续研究预先冻结并记录候选池、规则和生效日期，保留当时可见的上市、退市和清算信息。将报价完整性按逐日交易日历检查。
2. 用未作分配复权的开盘报价及单独的公司行动和现金账复核成交时点、数量与成本。将执行费用变动与优化惩罚变动的影响分开测量。
3. 使用事先冻结的配置和新的留出期评估；比较同资产池的简单固定配置，补足窗口、标签跨度和权重上限的样本内敏感性证据。
