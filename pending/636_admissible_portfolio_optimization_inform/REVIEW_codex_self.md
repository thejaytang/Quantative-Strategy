# REVIEW（Codex 自审）— 636_admissible_portfolio_optimization_inform

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话只审查副本，副本策略由另一会话编写。
- 审查时间：2026-11-27 19:02:23 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/636_admissible_portfolio_optimization_inform_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 18:58:25 CET（Europe/Oslo）启动，退出码 0，耗时 3 秒。日志 `/workspace/codex_runs/quant_burn/review_runs/636_admissible_portfolio_optimization_inform_self/codex_rerun_logs/rerun_20261127_185840.log`。本会话复用该次官方复跑，实算 SHA-256 为 `04ab92d875049e0bea95964cb4e279cd68adc5d641635e613822e8f5d6205dc1`，与 `backtest_results.md:8` 一致。结果文件记录原目录命令和日志归档路径（`backtest_results.md:5–7`），其中的时刻、耗时和退出码与编排器记录一致。

## 数字核对

`backtest_results.md:15–33` 的日志区块和指定复跑日志逐字节一致，副本内的 `logs/run_20261127_185825.log` 也完全相同。分期指标、等权基准和 `RESULTS_JSON` 的对应字段一致。样本内 834 笔、样本外 500 笔，合计 1334 笔，与 `backtest_results.md:9` 一致。成交笔数来自开盘实际变动的模拟头寸，按标的逐笔计数，代码还要求两段均有成交（`strategy.py:211–229`、`strategy.py:242–249`、`strategy.py:367–368`）。

```text
IS lookback=90: {"cagr": 0.11604583749092012, "ann_vol": 0.12316867870861399, "sharpe": 0.9533024030413771, "sharpe_excess": 0.918623952501278, "max_drawdown": -0.15780316831586894, "total_return": 1.991398338838568, "turnover": 7.855391367081923, "n_trades": 828}
IS lookback=150: {"cagr": 0.11111118517981389, "ann_vol": 0.12249904016413109, "sharpe": 0.9216488083430779, "sharpe_excess": 0.8869051412951406, "max_drawdown": -0.1685117310827644, "total_return": 1.8619847006986312, "turnover": 6.733381483457453, "n_trades": 822}
IS cost=10bps slippage=10bps: {"cagr": 0.10916565307932258, "ann_vol": 0.12299040323694269, "sharpe": 0.9042122365431988, "sharpe_excess": 0.8695545826892486, "max_drawdown": -0.16789440163321145, "total_return": 1.8123627666422975, "turnover": 7.447933989808506, "n_trades": 834}
IS diagonal residual: {"cagr": 0.1118632873159413, "ann_vol": 0.1224396706674421, "sharpe": 0.9275733791531737, "sharpe_excess": 0.8927751957526087, "max_drawdown": -0.1603423583632897, "total_return": 1.8813776731265026, "turnover": 7.332884961502617, "n_trades": 822}
PARAM_COMBOS_TRIED: 5
FACTOR_SCREEN: {"signals": 192, "above_residual_correlation_tolerance": 191, "median_full_to_diagonal_variance": 0.9937626417921098}
IS: {"cagr": 0.11746485655857408, "ann_vol": 0.12286838054177932, "sharpe": 0.9656840294446352, "sharpe_excess": 0.9309444476995795, "max_drawdown": -0.1662104469421556, "total_return": 2.0295750568518436, "turnover": 7.450869353587827, "n_trades": 834}
OOS: {"cagr": 0.08876105381810473, "ann_vol": 0.17345501332990532, "sharpe": 0.577412059171042, "sharpe_excess": 0.42651913129289226, "max_drawdown": -0.3061672009391454, "total_return": 0.663448011840023, "turnover": 5.879493022453575, "n_trades": 500}
FULL: {"cagr": 0.10661777896010771, "ann_vol": 0.1439089848568151, "sharpe": 0.7763137611753427, "sharpe_excess": 0.6896744265415566, "max_drawdown": -0.3061672009391456, "total_return": 4.039540605040287, "turnover": 6.861847353252146, "n_trades": 1334}
BENCHMARK (equal_weight_sectors): {"is": {"cagr": 0.12442189716411978, "ann_vol": 0.14277809859334653, "sharpe": 0.8930490606607236, "sharpe_excess": 0.8631504863592664, "max_drawdown": -0.18505188896069713, "total_return": 2.2231642951312165, "turnover": 0.34425528900553554, "n_trades": 1080}, "oos": {"cagr": 0.12464218851644193, "ann_vol": 0.19818193071211418, "sharpe": 0.6923713529018142, "sharpe_excess": 0.5602493676644869, "max_drawdown": -0.36709738696964933, "total_return": 1.019651677737063, "turnover": 0.3446230367812443, "n_trades": 648}, "full": {"cagr": 0.12450446714124963, "ann_vol": 0.1657065724953538, "sharpe": 0.7914393705404097, "sharpe_excess": 0.7161651719337935, "max_drawdown": -0.36709738696964955, "total_return": 5.509669176283898, "turnover": 0.34439313728934584, "n_trades": 1728}}
```

## 主要问题

1. **中｜代码无法识别整日缺行。** 数据校验拒绝已存在行内的缺值和无效价格，只检查日期唯一性和首尾覆盖。若供应商漏掉所有标的的某个交易日，调仓索引和日收益都可能错位。README 关于缺口触发报错的表述过宽。第二遍核对随附缓存的日期，未发现该问题在本次回测中出现（`strategy.py:83–92`、`strategy.py:176–180`、`strategy.py:232–234`、`README.md:28`）。
2. **中｜固定原始基金名单的适用范围有限。** 九只 SPDR 作为初始名单可以事前确定，但样本要求整个固定面板均有有效行情，没有基金清算、退市或替换处理。结果适用于这组持续有行情的基金。它无法说明采用当时全部可用行业基金、并随行业变更纳入新基金时的表现（`config.yaml:2–9`、`strategy.py:83–92`、`strategy.py:300–322`、`README.md:29`）。
3. **中｜开盘和费用假设简化了成交条件。** 成本与滑点均按买卖两边的成交额扣减，各 5 bps，合计 10 bps，披露与实现一致。滑点作为额外费用扣款，模型允许分数份额，并假设开盘观察到的价格可用于同步定量和撮合。日线缺少标的首笔成交时点、竞价排队和可成交量。NYSE Arca 的开盘竞价存在申报截止，这限制了从模拟开盘价推断实际执行的结论（`config.yaml:17–18`、`strategy.py:211–229`、`strategy.py:242–249`、`strategy.py:298–299`、`README.md:27`）。[NYSE 开盘竞价规则](https://www.nyse.com/trade/auctions)
4. **中｜残差筛选很少达到预设阈值，论文指标的口径也不同。** 官方日志的 192 次信号中有 191 次超过 0.30。阈值仅用于诊断，超限仍使用最小残差相关缺口的子集，符合 README。论文第 4.6 节在认证窗口按最小方差规则比较残差设定，本实现用估计窗口的协方差和正式均值–方差目标权重计算方差比。该比率仅描述本实现。论文的授权个股与驱动面板、窗口及配置规则与此处公开 ETF 规格不同，README 已披露主要差异（`config.yaml:19–27`、`strategy.py:126–137`、`strategy.py:195–206`、`strategy.py:375–381`、`README.md:5–11`）。[论文 v2，第 4.6 节、声明与附录 D](https://arxiv.org/html/2610.00147v2)

## 数据与滞后

- 唯一行情入口为 yfinance 的 Yahoo Finance 免费公开日线或其本地缓存。缓存列与配置的行业 ETF、因子腿和 BIL 一致，缓存首行时间与官方日志首行一致。信号由 ETF 收盘收益或两只 ETF 收益差组成。BIL 只进入超额 Sharpe 统计。未发现 FRED 等宏观数据接入、CRSP／WRDS／PERMNO、加密行情抓取、付费 API、经纪商接口或下单代码（`config.yaml:2–9`、`strategy.py:58–115`、`strategy.py:256–274`、`strategy.py:316–326`、`strategy.py:362–366`）。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 每月第一交易日收盘定权，下一交易日开盘撮合。信号使用届时已经形成的 ETF 收盘数据，宏观公告时点和修订版本不进入输入。开收盘一致复权。同一标的后续公司行动造成的共同乘数在历史价格比中抵消，跨除权日的比率仍反映相应调整。缓存是事后快照，供应商历史更正或分红的总收益处理仍会影响结果（`config.yaml:15–16`、`strategy.py:75–79`、`strategy.py:176–207`、`strategy.py:232–249`、`README.md:28–29`）。[yfinance 下载与复权参数](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 样本内为 2010-01-05 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。正式持仓连续越过切分点，样本外按当时已有历史滚动更新。四个变体仅在样本内运行，也没有回写配置。代码把截断样本与全程运行的样本内因子、权重和逐日结果作精确比较。该检查覆盖本次运行的时间切分，配置在研究过程中的预先登记缺少独立证据（`config.yaml:11–16`、`strategy.py:277–283`、`strategy.py:323–360`、`backtest_results.md:33`）。

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独沿读价、取样、定权和撮合重读执行路径。日期排序后没有前填或后填，`pct_change(fill_method=None)` 直接用原序列，隔夜计算只用当日开盘与前一行收盘。筛选窗和回归窗在信号收盘时均已结束，回归只用同期已知收益，无未来收益标签。正滞后移到次日开盘，收盘价在成交后才进入当天估值。执行路径未发现同日收盘信号按该收盘价成交、收益标签穿越、补价泄漏或忽略宏观发布时间的情形。另以常规节假日及历史临时休市规则重建交易日，随附缓存无额外日期或整日缺行（`strategy.py:75–92`、`strategy.py:106–115`、`strategy.py:176–207`、`strategy.py:232–252`、`strategy.py:296–302`）。
- **幸存者。** 配置直接锁定上市早于预热期的九只原始基金，历史上可按原始发行名单确定，未借助今日标普成分回挑个股，也无基金上市前的模拟持仓。后推出的 XLRE 和 XLC 未进入固定名单。基金和因子腿一旦退市或长期缺价，代码没有按当时信息执行退出或接纳替代的规则，且完整面板要求依赖全期持续报价。基金内行业重分类会改变暴露，即便沿用原基金代码。保留固定存续样本的限制，偏差方向与大小无从由此次回测确定（`config.yaml:2–11`、`strategy.py:64–92`、`strategy.py:183–187`、`strategy.py:300–322`、`README.md:25–29`）。[State Street 基金成立日期](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf)、[S&P GICS 分类沿革](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-gics.pdf)

## 成交数量检查

**PASS。** 成交日先以当日开盘价除以前一交易日收盘价，滚动旧仓的美元价值，再以开盘组合价值、现金、已知目标权重和费率求解扣费后总头寸。新旧开盘美元头寸之差就是成交金额，回测允许分数份额，金额隐含的数量按当日开盘价确定。成交函数接收的头寸已经在开盘估值，现金余量也在此时求解。即使 `intraday` 预先计算，成交日收盘价也只在撮合后的收益更新步骤进入头寸。成交数量、金额和目标剩余头寸均未读取当日收盘价或更晚价格（`strategy.py:211–229`、`strategy.py:232–252`）。

## 参数敏感性

- **主要参数。** 筛选窗 120 交易日，估计窗 120 交易日，五个候选因子中最多选三个，残差相关 0.30 仅作诊断。指数权重半衰期 21 日，因子均值缩放 0.15，风险厌恶 5，单标的上限 30%，使用完整残差协方差。成交侧设每月首日收盘定权、滞后一交易日开盘、成本与滑点各 5 bps（`config.yaml:3–8`、`config.yaml:15–31`、`strategy.py:126–168`、`strategy.py:195–206`）。
- **官方样本内对照。** 默认、90 日窗、150 日窗、成本和滑点同时翻倍、对角残差的 Sharpe 依次约为 0.9657、0.9533、0.9216、0.9042、0.9276。翻倍费用将年化复合收益从约 11.75% 降到 10.92%。有限扰动下收益仍为正，费用影响最明显。调整估计窗同时移动筛选窗的日期边界，因此该对照衡量两阶段取样的联合变化（`strategy.py:189–198`、`strategy.py:328–347`、官方日志第 4–8、14 行）。
- **稳健性边界。** 正式样本外年化复合收益约 8.88%，Sharpe 约 0.5774，低于同规则等权基准的 12.46% 和 0.6924。策略的样本外年化波动和最大回撤幅度较小，换手较高。官方日志缺少半衰期、因子数、风险厌恶、权重上限和成交延迟的对照，样本内结果不足以支持样本外参数稳健性或完整残差设定的样本外优势。参数判断仅使用官方日志和代码，未运行附加探针，也未用样本外结果择参（官方日志第 4–8、13–17 行）。

## 建议

1. 在入库描述中明确写作固定原始九只行业 ETF 的研究回测，附同规则等权基准的样本外比较与残差筛选超阈值计数。将 `backtest_results.md:4` 中的审查文件名与实际交付 `REVIEW_OUT.md` 对齐。
2. 将整日缺失检测加入交易日历校验，继续记录行情快照时间。若扩展资产范围，按当时发行与退市记录定义纳入、退出及现金处置规则。
3. 如需进一步评估开盘可执行性，预先固定以此前价格定量或在开盘价形成之后撮合的规则，并在样本内先检验成本与成交时点敏感性。
