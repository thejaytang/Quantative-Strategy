# REVIEW（Codex 自审）— 751_single_period_portfolio_selection_via_in

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话进行，本会话未编写此策略副本。
- 审查时间：2026-11-27 19:43:18 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/751_single_period_portfolio_selection_via_in_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录的开始时间为 2026-11-27 19:39:54 CET（Europe/Oslo），耗时 3 秒，退出码 0。复用官方日志 `/workspace/codex_runs/quant_burn/review_runs/751_single_period_portfolio_selection_via_in_self/codex_rerun_logs/rerun_20261127_194014.log`，重算 SHA-256 为 `8588a30fdde33b8fcf9e60c1924a43128c1e09fd280cc447ecd6b739706657e8`，与 `backtest_results.md:8` 一致，且日志正文与 `backtest_results.md:15–31` 逐字节一致。结果文件第 5、7 行登记原目录路径，命令的工作目录和日志位置与所提供的复跑副本不同。开始时间、退出码和耗时一致。本会话未再次运行策略。

## 数字核对

六行策略及基准指标与日志末行 `RESULTS_JSON` 逐字段一致。全样本成交笔数与 `backtest_results.md:9` 一致。样本内 63 笔、样本外 61 笔、合计 124 笔，来自模拟持仓实际变化，按超过名义金额阈值的 ETF 买卖逐笔计数（`strategy.py:214–220,224–239,339–341`）。

```text
IS strategy {"cagr": 0.029912369357884216, "ann_vol": 0.14304088312561952, "sharpe": 0.2778167623746463, "sharpe_excess": 0.27386239918831407, "max_drawdown": -0.26059684927068083, "total_return": 0.26546404006914104, "turnover": 6.407096047748136, "n_trades": 63}
IS benchmark {"cagr": 0.06850282434350574, "ann_vol": 0.08829684679687246, "sharpe": 0.7946559758616244, "sharpe_excess": 0.7872758046856625, "max_drawdown": -0.09927200632829736, "total_return": 0.6977073470575097, "turnover": 0.4051766909626383, "n_trades": 384}
OOS strategy {"cagr": 0.10033392175715905, "ann_vol": 0.15803320719790517, "sharpe": 0.6843247298719242, "sharpe_excess": 0.5309593990030644, "max_drawdown": -0.29737166354096445, "total_return": 1.1447274783114056, "turnover": 5.531235961694358, "n_trades": 61}
OOS benchmark {"cagr": 0.09969353580988405, "ann_vol": 0.10376029212599429, "sharpe": 0.9679711553653078, "sharpe_excess": 0.7340201110885091, "max_drawdown": -0.19779007410345106, "total_return": 1.1347867334820125, "turnover": 0.27297505600416017, "n_trades": 384}
FULL strategy {"cagr": 0.06452349156258275, "ann_vol": 0.15071651866553354, "sharpe": 0.490494302585484, "sharpe_excess": 0.40821007779080254, "max_drawdown": -0.29737166354096445, "total_return": 1.7140754995512695, "turnover": 5.969383663788358, "n_trades": 124}
FULL benchmark {"cagr": 0.08397824946057542, "ann_vol": 0.09632823949233969, "sharpe": 0.885449284146092, "sharpe_excess": 0.7562370614888939, "max_drawdown": -0.19779007410345117, "total_return": 2.624243121833356, "turnover": 0.33910872677240483, "n_trades": 768}
BACKTEST_STATUS: 已回测（待审阅）
PARAM_COMBOS_TRIED: 5
```

## 主要问题

1. **严重度 中。固定 ETF 池有幸存者偏差。** 样本期全程使用同一组至今存续且历史完整的 ETF，缺少样本开始时的候选清单和退市处理。结论适用于这组事后选定的资产，无法衡量纳入同期其他或后来退市基金时的表现。README 已披露此局限（`config.yaml:2–3`、`strategy.py:242–247,299–309`、`README.md:38`）。
2. **严重度 中。样本外是历史留出，风险调整后表现弱于等权。** 完整模拟把样本内期末组合带入样本外，试参仅在截断的样本内执行，程序还逐日断言完整运行和截断运行的样本内结果完全一致。该断言检验这次运行的时间隔离，无法证明研究者在看到历史结果之前就确定了资产池和规格。样本外 CAGR 略高于等权，超额夏普更低、最大回撤更深，全样本 CAGR 也低于等权（`strategy.py:269–274,321–347`、`README.md:23,33`、`codex_rerun_logs/rerun_20261127_194014.log:11–14,17`）。[论文提交记录](https://arxiv.org/abs/2605.03184)
3. **严重度 中。开盘执行与分配入账采用简化假设。** 模拟允许按同一轮开盘价计算各腿成交金额，用卖出净收入支付买入款，并允许分数份额。除权日开盘把分配计入旧仓并立即再投资，当天调仓可使用这部分价值，省略了实际派息到账延迟与再投资本身的摩擦。固定滑点也无法反映开盘价差、市场冲击或成交容量随交易变化的情况。README 已描述这些执行约定及主要局限（`strategy.py:126–134,197–221,224–237`、`README.md:24–25,38`）。
4. **严重度 低。行情校验无法发现整日共同缺报。** 校验检查索引、端点和现有单元格，未与交易所日历逐日比对。如果所有标的同一交易日都缺失，该日会从信号与成交排程中消失，可能使月末信号和一日滞后的实际日期偏移。此项为代码边界条件，未据此认定官方快照有共同缺报（`strategy.py:67–80,175–188`）。

实现与论文的辅助概率更新式及固定概率目标一致。等概率历史情景按终值的 `1-rho` 次幂重加权，固定概率后在多头单纯形上求解加权对数目标。README 披露用 SLSQP 求解该子问题，论文算例则使用指数梯度与 Armijo 回溯。滚动历史估计、日收益情景与月度执行均为本回测的设计（`strategy.py:137–172,175–194,242–247`、`README.md:7–13,17–18`）。[论文第 IV 节](https://arxiv.org/html/2605.03184v2#S4) · [论文附录 B](https://arxiv.org/html/2605.03184v2#A2)

## 数据与滞后

- 唯一外部数据入口是 `yfinance.download`，使用无需付费订阅的 Yahoo Finance 公开日线和公司行动，或读其本地 CSV 快照。配置仅含 SPY、EFA、IEF、GLD 及 BIL。未见 CRSP、WRDS、PERMNO、加密货币数据抓取、付费 API、券商接口或实际下单路径。快照的抓取时间与日志一致，起止覆盖配置所需窗口（`strategy.py:83–123,299–319`、`config.yaml:2–8`、`codex_rerun_logs/rerun_20261127_194014.log:1–2`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/) · [Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/SLN2311.html)
- 月末收盘后确定目标，默认下一交易日开盘模拟成交。行情信号没有财报或宏观数据的发布滞后问题。BIL 当日收益只进入事后超额夏普，现金余额无计息分支。公司行动按除权日计入，快照没有逐事件的公告时间及历史版本（`strategy.py:126–134,175–194,224–239,250–265,318–319`、`config.yaml:12–15`、`README.md:30–32`）。
- 配置和 README 披露每边费用 5 bps、滑点 5 bps。模拟以卖出名义额乘 `1-rate`、买入名义额乘 `1+rate` 记现金，并按相同费率求可负担的目标规模。等权基准使用同一模拟器与调仓日期（`config.yaml:12–15`、`README.md:24–26`、`strategy.py:53–64,197–221,342–347`）。

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独重读报价、信号及模拟路径。收盘情景窗口止于信号日，`fill = signal + lag` 且 `lag >= 1`。滚动估计仅用已实现收益，无未来标签或全样本拟合。报价路径未前填或后填价格，现有日期行内的缺失值或非有限值会使校验报错。成交日收盘只在调仓后进入日内估值及之后的信号。未来拆股对同一标的较早开收盘价的统一缩放在比值中抵消。除权分配按当日生效处理，快照无法逐笔证明开盘前公告时点（`strategy.py:56–58,67–80,89–118,126–134,175–194,224–247`）。
- **幸存者偏差。** SPY、EFA、IEF、GLD 和统计用的 BIL 均在取数起点前已成立或上市，审查副本的快照从起点就有这些标的的开收盘价。未见成立前价格填充，代码也未读入指数成分表。固定名单本可在起点使用，但没有当时的选取记录，当前名单及全期数据完整性要求排除了后来退市或中途缺报价的基金，代码也未模拟退市清算或替代规则（`config.yaml:2–8`、`strategy.py:67–80,242–247,299–309`、`README.md:38`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [EFA](https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf?qt=EFA) · [IEF](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 设成交日为 `f`。旧仓先按 `(Open[f] + 当日除权分配) / Close[f-1]` 从上一日收盘估值滚到当日开盘估值（`strategy.py:126–134,224–234`）。二分法仅用该开盘估值、现金、滞后目标权重和摩擦率确定可负担的成交后持仓金额，买卖名义额为 `traded = positions - open_positions`。模型以金额记账，隐含份额变化为 `traded / Open[f]`，成交后的残余现金也在此步骤确定（`strategy.py:197–221`）。`Close[f] / Open[f]` 第一次作用于持仓是在调仓完成之后，`Close[f]` 或更晚的价格不参与此轮数量、成交金额或现金余额求解（`strategy.py:228–238`）。

## 参数敏感性

主规格为 `rho=0.5`、252 个交易日窗口、月末收盘信号、滞后 1 个交易日开盘执行，费用和滑点各 5 bps，资产池固定且权重仅做多并满配。官方日志含主规格和四个样本内单因素变动，以下数值均从该日志读取并四舍五入（`config.yaml:2–3,9–19`、`strategy.py:137–153,175–194,277–289,321–338`、`codex_rerun_logs/rerun_20261127_194014.log:3–8,16`）。

- **风险厌恶。** `rho=0.25`、`0.5`、`0.75` 的样本内 CAGR 分别为 2.72%、2.99%、3.11%，成交笔数分别为 55、63、68。在已测范围内，收益变化小于窗口测试，交易路径仍随参数变化。
- **回看窗口。** 缩短至 189 个交易日，样本内 CAGR 从 2.99% 升至 3.87%，年化双边换手由 6.41 倍升至 7.76 倍，成交笔数由 63 升至 82。窗口对收益与换手的影响较明显。
- **费用与滑点。** 两者均翻倍后，样本内 CAGR 由 2.99% 降至 2.33%，超额夏普由 0.274 降至 0.229。高换手使结果对摩擦敏感。

这些单因素结果不足以判断参数交互、调仓频率、延迟或换资产池后的稳健性。无最低分散度约束，样本收益估计变动可把权重推向角点。此次仅复用日志评估脆弱性，未新增探查、搜索样本外参数或改变主规格。

## 建议

- 将结论限定在该固定 ETF 池和历史留出期。若继续评估资产选择偏差，使用样本起点可追溯的候选规则、成立及退市记录，并以交易所日历校验报价完整性。
- 若进一步评估执行敏感性，可在样本内预设派息到账、开盘冲击和成交延时情景，保留当前主规格及本次官方结果，完整记录候选规则与参数确定时间。
