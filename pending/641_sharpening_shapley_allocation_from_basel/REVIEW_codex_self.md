# REVIEW（Codex 自审）— 641_sharpening_shapley_allocation_from_basel

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查在单独的 Codex 会话中进行，本会话未编写策略副本。
- 审查时间：2026-11-27 19:00:35 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/641_sharpening_shapley_allocation_from_basel_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始时间为 2026-11-27 18:56:36 CET（Europe/Oslo），耗时 1 秒，退出码 0，已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/641_sharpening_shapley_allocation_from_basel_self/codex_rerun_logs/rerun_20261127_185654.log`，实算 SHA-256 为 `33541d74228f46c08f259257826c1b24f9a722ea6669d840be63f9ad440b94d8`，与 `backtest_results.md:8` 一致。本会话复用该官方复跑日志，未再次执行策略。

## 数字核对

日志全文与 `backtest_results.md:15–30` 逐行一致，也与审查副本内 `logs/run_20261127_185636.log` 逐字节一致。`backtest_results.md:5–7` 记录的是原目录的命令和日志路径，复跑命令及路径见上。`RESULTS_JSON` 中四组指标与各自独立输出行一致。`backtest_results.md:9` 的全样本成交数 1616 与日志相同，等于 IS 的 768 笔加 OOS 的 848 笔。成交按每只 ETF 超过数值容差的非零成交额计数。两段均发生了模拟成交（`strategy.py:153–169、194–198、229–230、301–302`）。

```text
PARAM_COMBOS_TRIED: 7
BENCHMARK: Monthly equal-weight ETF portfolio with the same opening fills and costs
IS {"cagr": 0.04683108252118329, "ann_vol": 0.05951042655418132, "sharpe": 0.7988912718381292, "sharpe_excess": 0.7892663249672625, "max_drawdown": -0.09452573232234474, "total_return": 0.4413725521338603, "turnover": 0.8239138299844556, "n_trades": 768}
OOS {"cagr": 0.06134132473690945, "ann_vol": 0.0793751921894904, "sharpe": 0.7898185597324869, "sharpe_excess": 0.4700341526277299, "max_drawdown": -0.1978174438040884, "total_return": 0.6895493961638872, "turnover": 0.6341840133698892, "n_trades": 848}
FULL {"cagr": 0.05441607849796659, "ann_vol": 0.07062219369565473, "sharpe": 0.7856963544198802, "sharpe_excess": 0.5935478353034817, "max_drawdown": -0.19781744380408828, "total_return": 1.4352701251049282, "turnover": 0.7244098864729183, "n_trades": 1616}
BENCHMARK {"cagr": 0.06799823275436245, "ann_vol": 0.10505176024280453, "sharpe": 0.6789739396779505, "sharpe_excess": 0.5496495910252236, "max_drawdown": -0.22862189914681008, "total_return": 2.0193742505359387, "turnover": 0.35779762988226294, "n_trades": 1616}
```

## 主要问题

1. **中｜资产池受产品存续及事后选池影响。** 回测全程使用当前固定篮子，并要求所有代码都有完整历史。README 已披露事后选池与未建模清盘。结果衡量这组基金的历史表现，不能据此估计在当时全体合格基金中应用同一规则的表现。`config.yaml:2–4`、`strategy.py:38–40、59–67、234–242`、`README.md:41`。
2. **中｜OOS 是回顾性切分。** IS 截至 2017-12-31，OOS 延续原有持仓和历史窗口。代码把单项敏感性试验截断于 IS 末日，正式配置直接从 YAML 读取。多数 OOS 数据早于论文公开，现有材料只能核对运行时配置，无法确认研究规则或基金池在观察 OOS 前已冻结。`config.yaml:4–7`、`strategy.py:245–250、280–299`、`README.md:26、33、37`。[论文提交记录](https://arxiv.org/abs/2511.12391)
3. **中｜成交与现金到账采用简化假设。** 买卖两边均按各自成交名义额扣除 3 bps 手续成本和 5 bps 滑点，披露与代码一致。模型允许小数份额并按组合净额在开盘成交，滑点采用固定费率。分配在除息后固定 20 个交易日释放为现金，可能早于或晚于实际派付日。`config.yaml:10、15–16`、`strategy.py:153–169、180–204`、`README.md:27–28、41`。
4. **低｜交易日历的描述比实现更严格。** README 称交易日取自 SPY 日线。实现使用批量行情返回的日期索引，要求每个保留日均有 SPY 及其他基金报价。若所有代码同缺一个开市日，首尾和空值检查不会发现这项缺失，月末信号及下一交易日的判定可能随之偏移。`strategy.py:49–65、126–135`、`README.md:25`。

来源核对发现，精确子集边际加权符合论文式 (18)，逐日同情景的损益先相加再算 ES，取绝对值来自论文第 2.4.2 节。固定名义权重、尾部概率边界分数计权、倒数配权与限权符合 README 所述的 ETF 改编。Double Quant 的子集内等权及分位数阈值尾部均值、pyDVL 的逆二项系数与 README 的对照描述一致（`README.md:7–14、19–21`、`strategy.py:82–117、139–149`）。[论文 v3](https://arxiv.org/pdf/2511.12391v3) · [Double Quant 风险归因](https://raw.githubusercontent.com/11D-Beyonder/double-quant/main/src/double_quant/application/risk.py) · [Double Quant ES](https://raw.githubusercontent.com/11D-Beyonder/double-quant/main/src/double_quant/common/metric.py) · [pyDVL 精确枚举](https://raw.githubusercontent.com/aai-institute/pyDVL/v0.7.0/src/pydvl/value/shapley/naive.py)

## 数据与滞后

- 运行数据仅来自本地 Yahoo Finance 行情快照或缓存缺失时的 yfinance 免费公开接口。行情请求限于配置中八只 ETF 与 BIL 的日线，回测读取开、收盘价及分配。无付费 API、CRSP、WRDS、PERMNO、加密货币行情、券商接口或实盘下单代码。缓存头的抓取时间与日志一致。BIL 只进入事后超额夏普（`config.yaml:2–3`、`strategy.py:28–32、36–55、172–209、212–225、271–275`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 月末使用当日收盘和除息分配计算截至该日的历史收益，下一交易日开盘成交。无宏观、财报或其他额外发布滞后的信号来源。分配按隔夜份额在除息日收盘确认应收，模拟到账前不能用于定量。快照来自回测期后，历史修订和分配首次发布时间无法由快照还原（`config.yaml:8–11`、`strategy.py:124–149、187–204、234–242`、`README.md:34–36`）。

## 第二遍：滞后与幸存者偏差

- **前视。** 重新沿数据读取、收益、权重、成交核对。收益只用当日及前一日数据，窗口截在信号收盘日，滞后必须为正。识别月末只读取后一条日期的月份，下一行的报价和收益不进入信号。成交读取未来一日的开盘报价仅用于该日开盘，收盘报价在成交后才进入估值。缺项报错，未向前或向后填充价格。无未来收益标签或全样本拟合，IS 变体先截断行情。除息数据按当日收盘已知处理，现金另行延迟入账，BIL 只用于事后统计。未发现同收盘信号与成交或常规发布滞后绕过，供应商历史修订仍无法排除（`strategy.py:57–67、124–149、187–205、234–242、255–259、271–289`）。
- **幸存者偏差。** 发起人资料及公开申报显示，篮子基金及 BIL 均在预热开始前已成立，缓存中各标的在所有保留日均有开、收盘报价，未见上市前回填或样本内清盘。代码按固定基金代码取历史行情，未用当前指数成分回筛历史。该组基金当时可以识别，但依照其后来长期存续选择基金、要求全期历史齐全，属于事后条件。清盘和替换未建模（`config.yaml:2–7`、`strategy.py:38–40、57–67、234–242、248–254`、`README.md:41`）。[SPY 发起人资料](https://www.ssga.com/library-content/pdfs/etf/us/us-spy-brochure.pdf) · [iShares 产品资料](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [GLD 发起人资料](https://www.spdrgoldshares.com/usa/gld/) · [DBC 上市申报](https://www.sec.gov/Archives/edgar/data/1328237/000119312506116016/d10q.htm) · [VNQ 发起人资料](https://advisors.vanguard.com/investments/products/vnq/vanguard-real-estate-etf) · [BIL 发起人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**结论：PASS。** 成交日开盘，先用前收盘价把上一日收盘持仓市值还原为隔夜份额，再按当日开盘价计算旧持仓市值。`fill_at_open` 只用这些开盘市值、当时可用现金、已滞后的目标权重和费率，求扣除费用后的目标名义额和剩余现金。隐含成交数量为目标名义额除以开盘价，再减隔夜份额。开盘时，应收分配计入换手和成交计数的参考市值，到账后才成为定量可用的现金。成交日收盘价及当天新增分配在成交之后才参与估值和记账，定量未读取成交日收盘价或更晚报价（`strategy.py:153–169、187–205`）。

## 参数敏感性

- 正式配置采用 252 个交易日窗口、97.5% ES 置信度、平均绝对贡献的 25% 作为风险下限、单只 30% 上限、月度调仓、1 个交易日信号滞后、20 个交易日分配到账滞后、每边 3 bps 手续成本加 5 bps 滑点。官方日志记录正式配置及六组单项变动，变动只跑 IS（`config.yaml:8–20`、`strategy.py:280–291`、官方复跑日志第 3–10 行）。本会话未补跑、调参或按 OOS 选择参数。
- 正式 IS 夏普为 0.799。窗口改为 210／294 日时分别为 0.750／0.857，年化复合收益分别为 4.42%／4.97%。在已考察的数值改动中，窗口对 IS 夏普的影响最大。ES 置信度改为 97%／98% 时夏普为 0.817／0.785。滑点提高到 15 bps 时夏普为 0.785，年化复合收益从 4.68% 降到 4.60%（官方复跑日志第 4–8、12 行）。
- 单资产 ES 倒数对照的 IS 夏普为 0.823，高于正式配置的 0.799，最大回撤为 −11.03%，深于正式配置的 −9.45%。现有证据不足以认定精确 Shapley 在风险调整收益上有独立增益。尾部由少量观测决定，接近零的贡献经取倒数会放大估计误差。风险下限和权重上限可以限制集中度，现有试验未测其敏感性，也未覆盖组合参数变动、替代基金池或不同市场状态下的表现（`strategy.py:96–117、139–149、280–289`，官方复跑日志第 9、12 行）。

## 建议

1. 保留固定篮子结论的适用范围。下一轮研究预先冻结按当时信息可执行的 ETF 入池、清盘和替换规则，记录配置冻结时间，并用独立交易日历核对整日缺失。
2. 继续以固定配置报告样本外结果，补充等权的同期指标与单资产 ES 对照。若扩展成交模型，优先核对实际派付日和开盘流动性，并在 IS 内检查风险下限及权重上限。
