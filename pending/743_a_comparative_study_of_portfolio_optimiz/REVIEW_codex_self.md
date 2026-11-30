# REVIEW（Codex 自审）— 743_a_comparative_study_of_portfolio_optimiz

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，未编写本策略副本。
- 审查时间：2026-11-27 19:38:10 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式复跑。本会话未启动第二次回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/743_a_comparative_study_of_portfolio_optimiz_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:34:51 CET（Europe/Oslo），耗时 2 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/743_a_comparative_study_of_portfolio_optimiz_self/codex_rerun_logs/rerun_20261127_193506.log`，实算 SHA-256 为 `b31cec52cb0213272b839bdb76b31e6d2bafa6c7392d5af61bfcdeb707610b57`，与 `backtest_results.md:8` 一致。结果文件记录的是原目录命令和原日志路径，审查副本中保留的 `logs/run_20261127_193451.log` 与正式复跑日志字节相同（`backtest_results.md:5–8`）。

## 数字核对

`backtest_results.md:15–38` 的完整日志与正式复跑文件逐字一致。`RESULTS_JSON` 的三个 HERC 分段及 SPY 基准字段也与对应日志行完全一致。正式策略在 IS 和 OOS 各有 63 笔模拟成交，全期 126 笔，与 `backtest_results.md:9` 一致。代码按每次调仓各标的的净成交名义额计数，并要求两个分段均有成交（`strategy.py:291–298, 342–343, 406–408`）。以下为关键日志原文。

```text
  HERC lookback 630: {"cagr": 0.13794907953947821, "ann_vol": 0.12515533535760312, "sharpe": 1.0954712115627894, "sharpe_excess": 1.0895775994638934, "max_drawdown": -0.14983959954078108, "total_return": 1.4671279485799418, "turnover": 0.25972662775579025, "n_trades": 63}
  HERC lookback 882: {"cagr": 0.13914805362918714, "ann_vol": 0.1246992884288949, "sharpe": 1.1074679378484311, "sharpe_excess": 1.1015311853114778, "max_drawdown": -0.15027235032663255, "total_return": 1.4853504387979637, "turnover": 0.25173828187006153, "n_trades": 63}
  HERC costs x2: {"cagr": 0.13760762738098942, "ann_vol": 0.12487392656580891, "sharpe": 1.0952531284692766, "sharpe_excess": 1.0893416044911897, "max_drawdown": -0.15003639744775, "total_return": 1.4619594146125316, "turnover": 0.25633667535825017, "n_trades": 63}
HERC_CLUSTER_COUNTS: {1: 14}
HERC IS: {"cagr": 0.13789951399356548, "ann_vol": 0.12487310268083038, "sharpe": 1.097314998118338, "sharpe_excess": 1.0914037379468142, "max_drawdown": -0.1500363974477502, "total_return": 1.4663771025016623, "turnover": 0.2564736561383125, "n_trades": 63}
HERC OOS: {"cagr": 0.10383635865086749, "ann_vol": 0.1769755807733562, "sharpe": 0.6471869677761549, "sharpe_excess": 0.5233070163849896, "max_drawdown": -0.34492547381983263, "total_return": 0.9944451378425236, "turnover": 0.10713702175714675, "n_trades": 63}
HERC FULL: {"cagr": 0.12073853152162473, "ann_vol": 0.15313609594169006, "sharpe": 0.8213655192704088, "sharpe_excess": 0.7475136106238351, "max_drawdown": -0.3449254738198331, "total_return": 3.9190538201705447, "turnover": 0.18180533894772966, "n_trades": 126}
HRP OOS: {"cagr": 0.09828441203331084, "ann_vol": 0.1771111919305995, "sharpe": 0.6182982747398411, "sharpe_excess": 0.49454747209448396, "max_drawdown": -0.34706390574023704, "total_return": 0.9253914442957523, "turnover": 0.32632117834698543, "n_trades": 63}
MIN_VARIANCE OOS: {"cagr": 0.06798072102038066, "ann_vol": 0.1684717520750366, "sharpe": 0.47494619072459654, "sharpe_excess": 0.34484459229713815, "max_drawdown": -0.346502681869014, "total_return": 0.5834481614745728, "turnover": 0.42298476624850334, "n_trades": 39}
SPY OOS: {"cagr": 0.13744668573963414, "ann_vol": 0.1945729077800502, "sharpe": 0.7597780051770101, "sharpe_excess": 0.6471043107245521, "max_drawdown": -0.3372273754868046, "total_return": 1.4595264730276671, "turnover": 0.0, "n_trades": 0}
SPY FULL: {"cagr": 0.1363593604018396, "ann_vol": 0.1699016556885205, "sharpe": 0.8378435710057316, "sharpe_excess": 0.7712964206248998, "max_drawdown": -0.3372273754868048, "total_return": 4.968949561521792, "turnover": 0.07147875890795768, "n_trades": 1}
MIN_CASH: {"HERC": 1.000088900582341e-12, "HRP": 9.999778782798785e-13, "MIN_VARIANCE": 9.999778782798785e-13, "SPY": 9.999778782798785e-13}
PARAM_COMBOS_TRIED: 6
RESULTS_JSON: {"strategy": "743_ a_comparative_study_of_portfolio_optimiz", "data_range": {"start": "2011-01-03", "end": "2024-12-31"}, "is": {"cagr": 0.13789951399356548, "ann_vol": 0.12487310268083038, "sharpe": 1.097314998118338, "sharpe_excess": 1.0914037379468142, "max_drawdown": -0.1500363974477502, "total_return": 1.4663771025016623, "turnover": 0.2564736561383125, "n_trades": 63}, "oos": {"cagr": 0.10383635865086749, "ann_vol": 0.1769755807733562, "sharpe": 0.6471869677761549, "sharpe_excess": 0.5233070163849896, "max_drawdown": -0.34492547381983263, "total_return": 0.9944451378425236, "turnover": 0.10713702175714675, "n_trades": 63}, "full": {"cagr": 0.12073853152162473, "ann_vol": 0.15313609594169006, "sharpe": 0.8213655192704088, "sharpe_excess": 0.7475136106238351, "max_drawdown": -0.3449254738198331, "total_return": 3.9190538201705447, "turnover": 0.18180533894772966, "n_trades": 126}, "benchmark": {"cagr": 0.1363593604018396, "ann_vol": 0.1699016556885205, "sharpe": 0.8378435710057316, "sharpe_excess": 0.7712964206248998, "max_drawdown": -0.3372273754868048, "total_return": 4.968949561521792, "turnover": 0.07147875890795768, "n_trades": 1}}
```

## 主要问题

1. **中｜正式结果的 HERC 每年均退化为逆方差配置。** 日志记录 14 次调仓全部选中一簇，根节点直接进入簇内逆方差分支，簇间风险分配在正式样本中从未触发。这限制了对分层配置有效性的判断（`strategy.py:143–146, 174–194, 259–262`，`codex_rerun_logs/rerun_20261127_193506.log:8`）。
2. **中｜派发现金与成交条件采用简化模型。** 除息日开盘即按派发价值给旧仓计入再投资，未等待实际付款。各 ETF 按各自当日开盘价同时完成分数份额定量和模拟成交。代码已扣固定佣金和不利滑点，开盘流动性、点差变化、市场冲击、交收和税费仍在模型范围外。XLF 的历史实物派发依赖 Yahoo 价格调整，单独持有、处置及收取 XLRE 份额的过程未建模（`strategy.py:110–115, 133–140, 274–298`，`README.md:23–24, 36`）。[SEC 的 XLF 重组公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
3. **中｜固定基金家族限制样本代表性。** 正式标的可由样本前公告确定。配置始终只接受这九只老基金，缺任一标的开盘或收盘报价即中止，无新基金纳入、退市退出或清算规则。对基金家族、长期存续产品和行业定义变化的敏感性仍在（`config.yaml:2–8`，`strategy.py:79–85, 105–121`，`README.md:21, 36`）。
4. **低｜自查记录和策略标识有追溯缺口。** README 描述了扰动建仓日收盘价及截断 OOS 的检查，交付脚本与正式日志未附这两项检查输出。本审查通过静态依赖复查这两条路径。另外，配置及 JSON 的策略标识在 `743_` 后多一个空格，与目录名及结果标题拼写不一致。该字段只用于输出（`README.md:31, 34`，`strategy.py:355–419`，`config.yaml:1`，`backtest_results.md:1, 38`）。

## 数据与滞后

- 实现的唯一路径是读取本地 Yahoo Finance 日线快照，缓存缺失时通过 `yfinance.download` 获取同类免费公开数据。只使用九只行业 ETF、SPY 和 BIL 的开盘、收盘及派发字段。未使用 CRSP、WRDS、PERMNO、加密资产行情、付费接口、券商 API 或下单代码（`config.yaml:2–4`，`strategy.py:29, 79–130, 301–320, 355–362`）。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 年末收盘确定权重，默认下一交易日开盘成交。每笔买卖均计 5 bps 佣金和 5 bps 不利滑点，卖出净回款和买入总支出均计入成交后资金求解。SPY 仅在起始日按同一成本模型建仓。BIL 的同期日总回报只用于超额夏普（`config.yaml:10, 14–15`，`strategy.py:237–249, 274–305, 323–339, 394–400`，`README.md:22–25`）。
- IS 自 2011-01-03 至 2017 年末，OOS 自 2018 年首个交易日至 2024-12-31。正式账户连续模拟后再切分计分，OOS 内各年仍按当时可得窗口更新权重。稳健性变体只读取 IS，正式输出固定取配置中的默认 HERC。代码能说明这次运行的选择流程，无法追溯设计者何时锁定参数（`config.yaml:5–18`，`strategy.py:234–270, 347–351, 366–390, 406–419`）。
- 与研究来源的差异已披露。原论文使用训练期末附近公布的印度指数名单选股，用固定权重汇总收益，并以随机组合中最高夏普作为 MVP。这里用美国行业 ETF，以年度滚动、开盘成交及持仓漂移回测，并用长仓全投资最小方差作对照。HRP 的叶序递归及 HERC 的分支风险分配与 README 描述相符。比较结论应限于此改编及其资产池（`README.md:7–16`，`strategy.py:178–231, 234–270, 301–320`）。[原论文](https://arxiv.org/pdf/2310.14748) · [Riskfolio-Lib](https://riskfolio-lib.readthedocs.io/en/latest/_modules/HCPortfolio.html) · [PyPortfolioOpt](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/hierarchical_portfolio.html)

## 第二遍：滞后与幸存者偏差

- 单独沿行情、信号和成交路径复查。窗口右端为 `signal + 1` 的不含端点索引，权重只用截至信号日收盘的收益。目标按 `signal + lag` 的日期存放，配置要求至少滞后一日。执行在该日开盘，收盘价只在成交后盯市。报价缺失时抛错，既无前填也无后填。`gross.fillna(1.0)` 给缺少前收的首日设定累计基准，首日原始收益不进入估计窗口。无未来收益标签或财报等需另加发布滞后的信号。公司行动按历史除息日入账，快照仅记录统一抓取时点，无法重建逐事件的首次公告或事后修订时点（`strategy.py:70–71, 86–120, 133–140, 234–270, 301–320, 357–362`）。
- 2007 年 SEC 年报已列出配置中的同九只 ETF，SPY 与 BIL 也在行情起点前成立。此固定候选池在当时可定义，没有用后来才确定的个股指数成分回填，也没有对基金成立前补价。后来推出的行业基金不进入这条固定池规则。全期完整行情是本脚本的运行条件，遇基金停牌缺价或退市会中止，故仍存在长期存续样本的选择局限（`config.yaml:2–8`，`strategy.py:79–85, 105–121`，`README.md:21`）。[SEC 2007 年基金报告](https://www.sec.gov/Archives/edgar/data/1064641/000095013507007332/b67232a1nvcsr.txt) · [SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日 `quotes` 来自开盘总回报价格，计算式为 `前一日累计收盘水平 × (当日开盘价 + 当日除息派发额) / 前一日收盘价`。函数用已有份额与这组开盘价计算旧仓价值，以已有现金、卖出净收入、买入总支出及滞后目标权重求解可投资金额，再以开盘价除出目标份额并计算净成交名义额。成交日的收盘价仅供之后的盯市与收益记录，`previous_value` 也只用于收益分母。数量、名义额和成交后的目标敞口均未使用成交日收盘或之后的价格（`strategy.py:133–140, 240–249, 270, 274–298, 306–319`）。

## 参数敏感性

- 主参数包括固定九只 ETF、年末信号与年初调仓、1 个交易日的信号滞后、756 日协方差窗口、Ward 连接、Gap 搜索 1–4 簇、64 个参照样本、种子 743，以及各 5 bps 的佣金和滑点。正式日志的 6 项是默认 HERC、两种固定配置法对照和三项仅 IS 的扰动，SPY 是固定基准（`config.yaml:2–18`，`strategy.py:149–175, 237–262, 366–410`）。
- 正式日志显示，IS 默认 HERC 的 CAGR 约为 13.79%，夏普约为 1.097。630 日和 882 日窗口下，CAGR 约为 13.79% 和 13.91%，夏普约为 1.095 和 1.107。两项成本同时翻倍后，CAGR 约为 13.76%，夏普约为 1.095。已记录的 IS 扰动幅度内，绩效变化较小。变体未输出簇数，无法判断这些扰动是否保持了单簇结构（`strategy.py:366–380`，`codex_rerun_logs/rerun_20261127_193506.log:3–9`）。
- 正式 14 次调仓均为单簇，对分簇上限、种子、参照样本数、估计与调仓时点以及资产池变化的稳健性均缺乏现有证据。Gap 在临界值附近可能离散切换，样本内收益接近不足以说明分层结构稳定。默认 HERC 的 OOS CAGR 约为 10.38%，夏普约为 0.647，均低于 SPY 的约 13.74% 和 0.760。OOS 仅用于结果评估。本会话仅用正式日志和代码作判断，未运行额外探针或选参（`strategy.py:159–194, 366–380, 406–419`，`codex_rerun_logs/rerun_20261127_193506.log:8–10, 19`）。

## 建议

1. 在研究摘要中注明所有正式年度均为单簇，并在后续仅 IS 的诊断中同步报告每次调仓的簇数及 Gap 判定余量。
2. 留存输入快照哈希、年度信号日期及开盘成交日志。将扰动成交日收盘价、截断 OOS 及复核派发时点的检查结果与正式日志一同归档。
3. 如需评估固定基金家族之外的适用性，预先定义当时可执行的基金纳入、退出与公司行动处理规则，并保留原 OOS 口径。
