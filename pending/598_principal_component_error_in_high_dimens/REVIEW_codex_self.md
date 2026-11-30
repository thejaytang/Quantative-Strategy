# REVIEW（Codex 自审）— 598_principal_component_error_in_high_dimens

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话与编写会话分开，未编写此策略副本。
- 审查时间：2026-11-27 18:40:05 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/598_principal_component_error_in_high_dimens_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-27 18:30:06 CET（Europe/Oslo），退出码 0，耗时 7 秒。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/598_principal_component_error_in_high_dimens_self/codex_rerun_logs/rerun_20261127_183019.log`，实算 SHA-256 为 `3f2e0dcef7590e30fb8dc7ca3421a78869273cf5aa4237973640e511af0f0ca4`，与给定摘要及 `backtest_results.md:8` 一致。结果页记录的命令工作目录和日志路径不同（`backtest_results.md:5–7`），日志正文逐字一致。本会话沿用该正式复跑日志，未再次执行策略。

## 数字核对

`backtest_results.md:15–29` 与正式日志第 1–15 行逐字一致。各期指标也与末行 `RESULTS_JSON` 对应字段一致。样本内 670 笔、样本外 484 笔，合计 1154 笔，与 `backtest_results.md:9` 一致。代码按变动名义额超过数值容差的 ETF 逐笔计数，买卖均扣摩擦，有实际的模拟调仓（`strategy.py:185–191`、`strategy.py:241–242`、`strategy.py:314–315`）。

```text
PARAM_COMBOS_TRIED: 7
IS: {"cagr": 0.14688866126775268, "ann_vol": 0.20291510862142953, "sharpe": 0.7777390185408969, "sharpe_excess": 0.732217146789019, "max_drawdown": -0.3487097832396221, "total_return": 0.7301550965700461, "turnover": 4.27839212804534, "n_trades": 670}
OOS: {"cagr": 0.08354424150905526, "ann_vol": 0.12859813323686453, "sharpe": 0.6883611730271384, "sharpe_excess": 0.3244719075206387, "max_drawdown": -0.17331551440939574, "total_return": 0.2705355576103379, "turnover": 3.8254368324130934, "n_trades": 484}
FULL: {"cagr": 0.11938239141657991, "ann_vol": 0.17503449951860886, "sharpe": 0.7324725896019993, "sharpe_excess": 0.5879190522439426, "max_drawdown": -0.3487097832396221, "total_return": 1.1982235703730026, "turnover": 4.084856683547926, "n_trades": 1154}
BENCHMARK SPY: {"cagr": 0.1747753483710257, "ann_vol": 0.19784669379471406, "sharpe": 0.9135738162687822, "sharpe_excess": 0.7857251920893626, "max_drawdown": -0.33722737548691006, "total_return": 2.0801607226915655, "turnover": 0.14306736429038586, "n_trades": 1}
```

## 主要问题

1. **中｜研究开发过程的样本外隔离缺少留痕**（`README.md:31`、`README.md:40`、`strategy.py:270–282`、`strategy.py:295–312`）。代码确实将六个变体限在样本内，并通过单次连续模拟将默认组合的持仓和现金延续到样本外。样本外区间早于论文公开，属于历史留出。配置与日志无法证明研究开发期间何时锁定默认规格或首次查看样本外结果。[论文提交记录](https://arxiv.org/abs/2609.20550)
2. **中｜开盘成交和现金分派采用简化假设**（`strategy.py:106–113`、`strategy.py:172–191`、`strategy.py:267–269`、`README.md:30–32`、`README.md:46`）。组合用各 ETF 的开盘价定量并在该价模拟成交，允许零碎份额。每边按成交名义额扣 3 bps 成本和 5 bps 滑点，滑点作为现金扣减。模型未逐笔计入实际开盘价差、容量或冲击，也未等到分派到账后再投资。实现与 README 的成交和成本口径一致。
3. **中｜固定基金池依赖全区间行情覆盖**（`config.yaml:2–29`、`strategy.py:44–61`、`strategy.py:258–262`、`strategy.py:293`）。已公布的历史文件支持池内标的，但代码没有退市、清算、停牌或代码变更的处理分支。某只基金历史不完整会使模拟中止。若今后只保留能跑完全期的基金，结果会受到幸存者筛选的影响。
4. **低｜日线完整性检查可能漏掉共同缺日**（`strategy.py:44–55`、`strategy.py:195–215`）。日期边界、排序和已有行的报价都被检查，未与交易所日历核对。若同一交易日从所有标的的报价中一起消失，信号回看和月首调仓都会按缺日后的索引推进。

论文定理给出固定观测数、高维极限下的子空间外误差估计。受这项估计启发，策略用 ETF 相关矩阵的谱尾均值设定 Marchenko–Pastur 型筛选线，再重建协方差并求有上限的只做多配置。实现符合 README 所述的有限样本设定及论文、skfolio 的引用范围（`README.md:11–23`、`strategy.py:116–169`）。[论文定理 2 及模拟](https://arxiv.org/html/2609.20550v3) · [论文模拟代码](https://github.com/alexbstl/factor_lab_pc_concentration_code) · [skfolio 协方差去噪源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py)

## 数据与滞后

- 运行时唯一的行情来源是 Yahoo Finance 经 `yfinance` 提供的免费公开 ETF 日线及公司行动。缺缓存时调用 `yf.download`，现有快照的抓取时间与正式日志一致（`strategy.py:64–90`、`strategy.py:284–289`、正式日志第 1–2 行）。代码及配置不含 CRSP、WRDS、PERMNO、加密货币抓取、付费 API、券商接口或下单调用。SPY 是同费率开盘建仓并持有的基准，BIL 只用于事后计算超额夏普（`config.yaml:2–31`、`strategy.py:207–222`、`strategy.py:225–242`、`strategy.py:289–312`）。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 默认滞后一交易日，以前一交易日收盘为信号窗口末端，在月首交易日开盘模拟成交。样本内为 2019-01-02 至 2022-12-30，样本外为 2023-01-03 至 2025-12-31（`config.yaml:32–39`、`strategy.py:205–221`、`strategy.py:264–266`、`strategy.py:295–312`、`README.md:31–32`）。

## 第二遍：滞后与幸存者偏差

- **信号、成交和行情传播。** 沿实际调用再次追查。`pct_change(fill_method=None)` 只构造当期与前期收盘总收益，目标权重只读到 `i - lag`，且入口要求 `lag >= 1`。开盘调仓完成后才读当日收盘估值。窗口估计与优化没有未来收益标签。已有行的缺失报价会报错，代码没有前填或后填开收盘价（`strategy.py:44–61`、`strategy.py:116–169`、`strategy.py:194–222`、`strategy.py:264–266`）。
- **发布时间。** 分派调整因子按除息日向前累乘，未来除息金额不会反向改写早期收益，开盘调整因子也不读取同日收盘。缓存没有逐事件公告时刻或行情修订历史，因此只能按除息日可知的建模假设评估。只读检查现有快照，策略各模拟调仓日及 SPY 建仓日均无相应标的当日分派，未见用当日分派决定数量的实例。除息日再投资仍早于实际现金到账（`strategy.py:67–75`、`strategy.py:91–98`、`strategy.py:106–113`、`strategy.py:207–219`、`README.md:30`、`README.md:38–39`）。[发行人分派资料](https://www.ssga.com/us/en/institutional/resources/documents/etf-dividend-distributions)
- **标的入池与退出。** 逐项对照后，9 只板块 ETF 见于 2011 年文件，18 只细分行业 ETF 同时见于 2012 年招股书和 2018 年附件。后者于 2018-08-07 随主件提交，早于配置的预热起点。名单按这一历史规则当时即可构造，缓存中全部配置标的自预热起点至期末在已有日期行中均有开收盘报价。代码不读取事后指数成分名单，也未把基金成立前的报价填入样本。此结论限于所列固定基金池与现有快照，退市处理和行情覆盖仍有上述限制（`config.yaml:2–35`、`strategy.py:44–61`、`strategy.py:258–262`、`strategy.py:293`、`README.md:29`）。[2011 年基金报告](https://www.sec.gov/Archives/edgar/data/1064641/000095012311101705/b89324a1nvcsr.htm) · [2012 年招股书](https://www.sec.gov/Archives/edgar/data/1064642/000119312512437488/d429564d485bpos.htm) · [2018 年主件](https://www.sec.gov/Archives/edgar/data/1064642/000119312518241260/d595761d485apos.htm) · [基金名单附件](https://www.sec.gov/Archives/edgar/data/1064642/000119312518241260/d595761dex99hv.htm)

## 成交数量检查

**判定：PASS。** `simulate` 把成交日的 `open_values[i]`、已有仓位、现金及滞后目标权重交给 `rebalance`。函数先用开盘价计算旧仓市值与可用金额，再二分求解扣除买卖摩擦后的目标名义额，最后用同一开盘价换算新持仓单位。成交名义额是目标名义额与旧仓开盘估值之差的绝对值。数量、名义额和剩余现金都不依赖成交日收盘或之后的价格。`previous_value` 只用于收益率分母，当日收盘只在调仓返回后用于净值计算（`strategy.py:106–113`、`strategy.py:172–191`、`strategy.py:215–221`）。

## 参数敏感性

- 默认参数为过滤 PCA、63 个交易日窗口、最多 3 个候选主成分、12% 单标的目标上限、0.25 等权惩罚、月首调仓、滞后 1 个交易日、每边 3 bps 成本与 5 bps 滑点。候选数也改变参与谱尾均值计算的区间，谱阈值附近的方向可能随数据或窗口变动突然纳入或剔除（`config.yaml:37–52`、`strategy.py:127–139`、`strategy.py:149–169`、`strategy.py:205–215`）。
- 正式日志的六个变体均限于样本内。42 日与 84 日窗口的夏普分别约为 0.791、0.731，默认 0.778。对应年化换手约为 5.31、3.56，默认 4.28。窗口变化对换手更明显。候选数改为 2 或 4 时，夏普约为 0.783、0.775。改用样本协方差约为 0.769，摩擦加倍约为 0.761。这些结果说明默认规格在已测范围内没有单点尖峰，但只显示了有限的样本内差异，无法据此确认 PCA 过滤的增益（正式日志第 3–11 行）。
- 上限、等权惩罚、调仓频率与滞后没有变体结果。默认的样本外 BIL 超额夏普约为 0.324，样本内约为 0.732。全区间策略年化波动约为 17.50%，低于 SPY 的 19.78%，但最大回撤约为 34.87%，深于 SPY 的 33.72%。这些历史结果不足以判断风险配置在其他区间的稳定性。敏感性判断仅使用正式日志和代码，未运行额外探针或调整参数（正式日志第 11–14 行）。

## 建议

归档正式行情快照、配置与源码的摘要，以及默认参数的锁定日期和首次查看留出期结果的记录。后续复核可先补交易日历校验和基金停牌、清算、代码变更的处理，再分别检查开盘成交假设与分派到账时点对结果的影响。
