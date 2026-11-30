# REVIEW（Codex 自审）— 920_precision_versus_shrinkage_a_comparative

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写本版策略。
- 审查时间：2026-11-28 06:13:45 CET (Europe/Oslo)
- 结论：PASS
- 复跑：编排器在审查副本运行 `cd /workspace/codex_runs/quant_burn/review_runs/920_precision_versus_shrinkage_a_comparative_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-28 06:09:53 CET（Europe/Oslo）启动，退出码 0，耗时 6 秒。已回测，本会话复用官方日志，未再次运行策略。
- 日志路径：`/workspace/codex_runs/quant_burn/review_runs/920_precision_versus_shrinkage_a_comparative_self/codex_rerun_logs/rerun_20261128_061007.log`
- 日志 SHA-256：`27312ad405472636b81badeba50435224e212cdb5d5c50870afa3bc116526bd3`，与 `backtest_results.md:8` 一致。结果文档的日志正文与官方复跑日志逐字节一致。`backtest_results.md:5–7` 记录原目录命令和日志路径，复跑命令与日志实际交付路径如上，起始时间、耗时和退出码一致。

## 数字核对

`backtest_results.md:15–25` 的完整日志块与官方复跑日志第 1–11 行逐字节比对一致，`RESULTS_JSON` 与日志中四组独立指标行一致。正式组合 IS 模拟成交 414 笔，OOS 模拟成交 494 笔，合计 908 笔，与 `backtest_results.md:9` 一致。基准全样本模拟成交 1013 笔。代码按非零实际买卖额逐标的计数，并检查正式组合两个区间均有模拟成交（`strategy.py:194–210`、`strategy.py:306–318`）。

```text
CALIBRATION: alpha=0.01, validation dates end 2009-12-31, losses={"0.01": 3.907657361331974e-05, "0.025": 3.9235665344006255e-05, "0.05": 3.959054937010309e-05, "0.1": 4.0340664830451755e-05, "0.2": 4.218046381714254e-05}
PARAM_COMBOS_TRIED: 9
BENCHMARK: Ledoit-Wolf long-only minimum variance (same universe and execution)
IS: {"cagr": 0.12860172108906176, "ann_vol": 0.11090164751595584, "sharpe": 1.14662958362911, "sharpe_excess": 1.1408477677594888, "max_drawdown": -0.11493408245834458, "total_return": 1.6284527909523496, "turnover": 2.3004042929944135, "n_trades": 414}
OOS: {"cagr": 0.07154080163666743, "ann_vol": 0.15557563263228757, "sharpe": 0.5222523560562724, "sharpe_excess": 0.366108268127379, "max_drawdown": -0.32201751024826153, "total_return": 0.7356985054073975, "turnover": 2.522705589864633, "n_trades": 494}
FULL: {"cagr": 0.09971540759564435, "ann_vol": 0.13507802320729112, "sharpe": 0.7715380541522727, "sharpe_excess": 0.6795015803201597, "max_drawdown": -0.3220175102482614, "total_return": 3.5622015807899405, "turnover": 2.4114996975684724, "n_trades": 908}
BENCHMARK: {"cagr": 0.10433672903896829, "ann_vol": 0.135382694353853, "sharpe": 0.8010966247119342, "sharpe_excess": 0.709240213300805, "max_drawdown": -0.3248911363510014, "total_return": 3.878159126598402, "turnover": 2.2711809127121403, "n_trades": 1013}
ROBUSTNESS (IS ONLY): {"alpha_x0.65": {"cagr": 0.12878246454940712, "ann_vol": 0.11092060371252889, "sharpe": 1.1478967585766566, "sharpe_excess": 1.1421150057016582, "max_drawdown": -0.11502438993505615, "total_return": 1.6318171963838894, "turnover": 2.3221330603439037, "n_trades": 417}, "alpha_x1.5": {"cagr": 0.12837296001164034, "ann_vol": 0.11087684471673835, "sharpe": 1.1450322881888075, "sharpe_excess": 1.1392474800187322, "max_drawdown": -0.1148087092804082, "total_return": 1.6241999682422663, "turnover": 2.276228128947857, "n_trades": 414}, "friction_stress": {"cagr": 0.12730879610798573, "ann_vol": 0.11090632019223304, "sharpe": 1.1362457460882018, "sharpe_excess": 1.1304758536021955, "max_drawdown": -0.1150992459425908, "total_return": 1.6044954757718322, "turnover": 2.299403426621621, "n_trades": 414}}
```

## 主要问题

1. **中｜资产池与评估边界均为回顾性设定。** 固定池由原九只行业 ETF 构成，样本初期已可列出这些基金，但配置的事前冻结缺少同期证据，也没有退市、替换和纳入新基金的规则。IS/OOS 的时间切割约束了代码内的选参和评估，仍无法排除研究设计层面的选择偏差。README 已披露这些限制（`config.yaml:2–8`、`strategy.py:248–255`、`README.md:43–44`）。
2. **中｜公司行动依赖供应商事后处理，开盘成交模型简化资金可用性。** 脚本假设分配在除息日开盘再投、卖款即时可用，并在同一开盘价按分数头寸成交。样本中的 XLF 实物分派提供了具体例子。缓存于 2016-09-19 将其标为 `Stock Splits`，`Dividends` 和 `Capital Gains` 均为零。基金公告列明分派资产为 XLRE，付款日在除权之后。脚本沿用供应商处理过的价格序列，未单独记账 XLRE 应收、到账或处置。README 披露了付款日及成交模型限制，对这一特殊事件仍可补充说明（`strategy.py:85–105`、`strategy.py:194–222`、`README.md:24`、`README.md:35–45`）。[基金招募说明书补充文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [基金发行人分派记录](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
3. **低｜整日行情缺失时，月初信号和执行日期可能顺延。** 下载分支只检查所列字段和起止日期差，缓存读取和价格入口检查日期排序、唯一性及有效值。若原始表整体漏掉某个交易日，代码没有用独立交易所日历检测，滞后按下一数据行计算。本次为潜在缺口，未确认快照存在整日遗漏（`strategy.py:62–80`、`strategy.py:85–97`、`strategy.py:180–190`）。
4. **低｜校准目标与主回测的收益口径有差异。** 每折对后来一段日对数总收益应用固定权重后求方差，未模拟下一交易日开盘建仓、持仓漂移或交易摩擦。该损失可用于比较估计器，精确口径应在 README 中写清。正式组合仍按开盘成交和成本模型计算（`strategy.py:164–177`、`strategy.py:194–225`、`strategy.py:270–274`、`README.md:11`）。

论文与 README 的核心描述对得上。论文使用 Nifty 500 数据、日频 150 观测窗和次日盘中收益评估，文档已交代本实现改用美国行业 ETF、按月调仓、仅做多，并省略 CV2、MCS 和 SPA。原作者公开 R 脚本的相应 `cv1` 片段确实在训练折求方差，本实现明确在其后的验证块求方差。未发现论文移植范围或策略主逻辑的其他实质错配（`README.md:7–18`、`README.md:46`、`strategy.py:134–190`、`strategy.py:300–304`）。[论文第 5 节](https://arxiv.org/pdf/2305.11298#page=23) · [作者 R 脚本相应片段](https://github.com/sumanjaydutta/Gaussian-Graphical-Models_Codes/blob/main/newcrossval_daily.r#L1145-L1171)

## 数据与滞后

- **来源。** 唯一行情路径是 `yfinance.download` 的免费公开 Yahoo Finance ETF 日线与公司行动，以及同一表格的本地 CSV 缓存。快照时间戳与官方日志一致。配置的十个标的全部是美国 ETF，BIL 只进入超额夏普。检查导入、网络和入口路径，未发现 CRSP、WRDS、PERMNO、付费数据接口、加密资产抓取、券商连接或实际下单代码（`strategy.py:22–32`、`strategy.py:38–81`、`strategy.py:229–241`、`strategy.py:248–274`、`config.yaml:2–3`）。[Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html)
- **时点与样本。** 每月首个交易日收盘形成信号，配置滞后一交易日，于下一交易日开盘模拟成交。IS 为 2010-01-04 至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31，并延续 IS 期末仓位。固定惩罚强度仅用截至 2009-12-31 的早期数据选择，之后滚动估计权重；敏感性情景只用 IS。脚本断言单独算出的 IS 与全样本 IS 前缀逐日一致（`config.yaml:4–17`、`strategy.py:180–190`、`strategy.py:268–308`、`README.md:23`、`README.md:35–38`）。
- **摩擦。** 每边按成交名义金额计收成本 2 bps 和滑点 3 bps，共 5 bps。卖出所得扣减摩擦，买入将摩擦计入现金约束，必要时按比例缩减买入额。基准使用相同机制。参数、实际扣费与 README 披露一致（`config.yaml:12–13`、`strategy.py:194–210`、`strategy.py:258–259`、`strategy.py:300–303`、`README.md:24`、`README.md:45`）。

## 第二遍：滞后与幸存者偏差

- **信号与执行。** 单独复读下标和账本。信号切片 `[i + 1 - lookback:i + 1]` 的最后一行为信号日收盘，键使用 `dates[i + lag]`，入口拒绝 `lag < 1`。开盘只读前收、当日开盘及当日生效分配；同日收盘只在成交后进入账本。未见收盘信号同日收盘成交或以当日收盘定量（`strategy.py:99–105`、`strategy.py:180–190`、`strategy.py:213–225`、`strategy.py:257–266`、`config.yaml:11`）。
- **补价、标签与公布时点。** 报价无前向或反向填充，缺失或无效价格会报错。校准的训练切片止于验证块前，验证值只用于早期网格评分，无未来收益进入评估期拟合。未使用财报、宏观发布或其他需要另加发布滞后的字段。公司行动仅有生效日，缺公告时戳及历史版本，因此逐条开盘可得时点无法重建。按缓存日期和调仓规则复核，本次九只组合基金的计划成交日没有非零分红、资本利得或拆分记录。XLF 实物分派发生在该月调仓之后，其供应商处理仍会影响后续持仓估值和收益输入（`strategy.py:52–69`、`strategy.py:85–105`、`strategy.py:164–190`、`strategy.py:268–274`、`README.md:36–44`）。
- **基金存续与成分历史。** 原九只行业 ETF 在 1998 年成立，样本内持续存续。XLRE、XLC 后来成立，固定规则全程未纳入。以样本开始前公开的原九只基金名单固定配置在当时可实施，此版本是否当时锁定名单无同期证据，代码也无法处理退市后的仓位。策略直接使用基金历史行情，不读取或以今日标准普尔成分股名单回填历史。基金随历史指数规则发生行业暴露变化，固定存续基金样本仍有选择偏差（`config.yaml:2–8`、`strategy.py:62–69`、`strategy.py:248–274`、`README.md:43–44`）。[发行人行业基金资料及成立日期](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs#page=6)

## 成交数量检查

**判定：PASS。** 前收市值乘以 `(当日开盘价 + 生效分配) / 前收价` 得到开盘旧仓位市值。`fill_open` 用该市值加开盘现金求组合价值，再乘滞后目标权重，减旧仓位，按卖出净额和买入摩擦约束买入名义金额。代码以金额模拟可分割头寸，换算份额使用同一开盘价。`当日收盘价 / 当日开盘价` 只在成交完成后乘到新仓位上。在保持开盘数据与滞后权重不变的条件下，变动成交日收盘价只改变成交后估值及之后的路径，当次买卖金额和隐含份额不变。正式组合与基准共用这一路径（`strategy.py:99–105`、`strategy.py:194–225`、`strategy.py:300–303`）。

## 参数敏感性

- **主参数。** 150 个交易日估计窗、每月首个交易日收盘更新、1 个交易日执行滞后、仅做多且目标权重和为 1、原九只行业 ETF、固定摩擦。校准为五个各 21 交易日的前向验证块，网格为 `0.01、0.025、0.05、0.10、0.20`，正式 `alpha=0.01`。官方日志给出 9 个组合，含五个早期校准点、两个 IS 惩罚倍数情景、一个 IS 摩擦情景及一个 Ledoit–Wolf 基准（`config.yaml:2–20`、`strategy.py:134–190`、`strategy.py:285–304`、`README.md:31`）。
- **局部扰动。** 官方 IS 日志显示，正式年化复合收益约 12.86%、超额夏普约 1.141。惩罚乘 0.65 或 1.50 后，年化复合收益约 12.88% 或 12.84%，超额夏普约 1.142 或 1.139。摩擦翻倍时分别约 12.73% 和 1.130。三个情景下的 IS 波动与回撤变动较小，支持这些扰动下的样本内局部稳定。`alpha=0.01` 处于校准网格下边界，最邻近点的校准损失很接近；`0.65` 倍情景在 IS 上略优，不据此另选正式值（官方复跑日志第 3–4、6、10 行）。
- **脆弱性与比较范围。** 现有日志缺少对估计窗、调仓频率、执行滞后、校准时期和资产池的扰动。正式 OOS 相较 IS 的年化波动约从 11.09% 升至 15.56%，超额夏普约从 1.141 降至 0.366。全样本年化波动仅略低于 Ledoit–Wolf，年化复合收益和超额夏普均低于基准；日志仅给出全样本基准指标。这些结果不足以确立稀疏精度估计的普遍优势或 OOS 参数稳健性。本节沿用官方日志和现有代码，未做新增探针或依据 OOS 选参（官方复跑日志第 6–10 行，`strategy.py:285–318`）。

## 建议

- 将结论限定在固定原九只 ETF 与所披露的开盘模拟假设。后续研究可预先冻结资产池及纳入、退出规则，并保存交易日历与带公告、生效及付款时间的公司行动记录，优先逐笔复核 XLF 实物分派的估值口径。
- 若继续检验估计器差异，可先在 IS 预定小规模窗口和调仓时点情景，并同时报告两个估计器各自的 IS 与 OOS 指标。保留本次正式规格和日志作为比较基线。
