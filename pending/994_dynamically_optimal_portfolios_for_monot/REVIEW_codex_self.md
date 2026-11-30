# REVIEW（Codex 自审）— 994_dynamically_optimal_portfolios_for_monot

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 20:45:20 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方已回测日志。本会话未再运行策略。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/994_dynamically_optimal_portfolios_for_monot_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 20:06:06 CET（Europe/Oslo），耗时 84 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/994_dynamically_optimal_portfolios_for_monot_self/codex_rerun_logs/rerun_20261128_200800.log`，实算 SHA-256 为 `cc7e9ffa0cde98b0b75c367ad49a071fadbf79b0acb0a9410932bb150082a77b`。该值与 `backtest_results.md:8` 一致，其第 15–35 行也与日志逐字节一致。`backtest_results.md:5–7` 记载原目录的命令和日志位置，编排器提供的是副本的执行位置，副本内的两份日志字节相同。

## 数字核对

策略及 SPY 基准的 IS、OOS、全样本逐项指标均与结果文档及日志末行 JSON 一致。策略在 IS 和 OOS 分别发生 1379 和 757 笔模拟成交，合计 2136，和 `backtest_results.md:9` 一致。成交计数来自开盘调仓的非零名义额变动，并剔除数值残差。SPY 基准在计分首日开盘建仓后持有，因此 OOS 成交为零。见 `strategy.py:188–203`、`strategy.py:219–225`、`strategy.py:265–267`、`strategy.py:349–356`。

```text
LOOK_AHEAD_CHECK: IS prefix matches; windows end at lagged closes; ex-date actions; open-only sizing
TRUNCATION_ACTIVE_SIGNALS: IS 23/522, FULL 134/887
QUARTERS_WITH_TARGET_HIT: 2
IS: {"cagr": 0.060726532753545115, "ann_vol": 0.06536428688772904, "sharpe": 0.9347545539082392, "sharpe_excess": 0.900639013512413, "max_drawdown": -0.11758689323842664, "total_return": 0.801052276468883, "turnover": 8.42088732661292, "n_trades": 1379}
BENCHMARK SPY IS: {"cagr": 0.1272312046865527, "ann_vol": 0.1644480460480335, "sharpe": 0.8107619941732276, "sharpe_excess": 0.7965288799529084, "max_drawdown": -0.27131700309354945, "total_return": 2.3044411566850287, "turnover": 0.10009870844860906, "n_trades": 1}
OOS: {"cagr": 0.073218496538062, "ann_vol": 0.06728748788656061, "sharpe": 1.0839085386960128, "sharpe_excess": 0.7089247523175681, "max_drawdown": -0.16832420942551962, "total_return": 0.6380604676728241, "turnover": 7.306613124268553, "n_trades": 757}
BENCHMARK SPY OOS: {"cagr": 0.17223969091307656, "ann_vol": 0.19775918282342786, "sharpe": 0.902957595356775, "sharpe_excess": 0.7749890788098686, "max_drawdown": -0.3372273754869104, "total_return": 2.0340271018741776, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.06585171750520669, "ann_vol": 0.06615602836829698, "sharpe": 0.9972113197953455, "sharpe_excess": 0.8204708553276107, "max_drawdown": -0.1683242094255184, "total_return": 1.95023253429585, "turnover": 7.962145198864127, "n_trades": 2136}
BENCHMARK SPY FULL: {"cagr": 0.1455478665566059, "ann_vol": 0.17889793295464296, "sharpe": 0.8493855541400965, "sharpe_excess": 0.7835151198395772, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05888847994111152, "n_trades": 1}
PARAM_COMBOS_TRIED: 8
RESULTS_JSON: {"strategy": "994_ dynamically_optimal_portfolios_for_monot", "data_range": {"start": "2009-01-05", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.060726532753545115, "ann_vol": 0.06536428688772904, "sharpe": 0.9347545539082392, "sharpe_excess": 0.900639013512413, "max_drawdown": -0.11758689323842664, "total_return": 0.801052276468883, "turnover": 8.42088732661292, "n_trades": 1379}, "oos": {"cagr": 0.073218496538062, "ann_vol": 0.06728748788656061, "sharpe": 1.0839085386960128, "sharpe_excess": 0.7089247523175681, "max_drawdown": -0.16832420942551962, "total_return": 0.6380604676728241, "turnover": 7.306613124268553, "n_trades": 757}, "full": {"cagr": 0.06585171750520669, "ann_vol": 0.06615602836829698, "sharpe": 0.9972113197953455, "sharpe_excess": 0.8204708553276107, "max_drawdown": -0.1683242094255184, "total_return": 1.95023253429585, "turnover": 7.962145198864127, "n_trades": 2136}, "benchmark": {"ticker": "SPY", "is": {"cagr": 0.1272312046865527, "ann_vol": 0.1644480460480335, "sharpe": 0.8107619941732276, "sharpe_excess": 0.7965288799529084, "max_drawdown": -0.27131700309354945, "total_return": 2.3044411566850287, "turnover": 0.10009870844860906, "n_trades": 1}, "oos": {"cagr": 0.17223969091307656, "ann_vol": 0.19775918282342786, "sharpe": 0.902957595356775, "sharpe_excess": 0.7749890788098686, "max_drawdown": -0.3372273754869104, "total_return": 2.0340271018741776, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.1455478665566059, "ann_vol": 0.17889793295464296, "sharpe": 0.8493855541400965, "sharpe_excess": 0.7835151198395772, "max_drawdown": -0.3372273754869104, "total_return": 9.025764025930895, "turnover": 0.05888847994111152, "n_trades": 1}}}
```

## 主要问题

1. **中｜事后选定并持续存续的 ETF 池。** 风险池固定为 SPY、QQQ、IWM、TLT、GLD，数据入口要求整段共同历史，无法纳入期间成立、终止或退市的候选产品，也无历史候选池或可按当时信息重建的选取规则。README 已披露，结论适用于所列基金的历史路径。见 `config.yaml:2–8`、`strategy.py:103–131`、`strategy.py:303–325`、`README.md:51–53`。
2. **中｜分配时点与开盘成交假设。** 分红及资本利得分配在除息日开盘计入旧头寸，随即进入调仓资金，忽略实际到账时点。快照只有事后抓取时间和事件生效日期，无法判断更正前的分配值及其首次公开时间。开盘价既用于估值又作为即时成交价，并假定各标的可按各自开盘报价成交。固定摩擦覆盖佣金和滑点假设，部分成交、冲击、税费及整数份额等限制已在 README 披露。见 `strategy.py:88–97`、`strategy.py:117–132`、`strategy.py:188–203`、`strategy.py:217–242`、`README.md:28–29`、`README.md:36–38`、`README.md:56–57`。
3. **中｜OOS 的证据限于回顾性时间切分。** 代码用截至 IS 终点的输入计算敏感性分支，正式路径跨分割日延续头寸和季度状态。部分 OOS 早于论文首次公开，材料无法证明研究设计在当时已冻结。日志中策略 OOS 普通夏普较 SPY 高，以 BIL 为基准的超额夏普较 SPY 低。跨资产组合还与纯股票基准有不同的风险暴露。见 `strategy.py:248–275`、`strategy.py:279–299`、`strategy.py:337–351`、`README.md:52–55`、`codex_rerun_logs/rerun_20261128_200800.log:16–17`。[arXiv 提交记录](https://arxiv.org/abs/2503.08272)
4. **低｜文档所述扰动检查缺少随附记录。** README 描述了修改成交日收盘价及按标的改变计价单位的检查。本次随附脚本实际执行的是截到 IS 终点的模拟与正式路径相同区间的逐日相等断言。该断言能发现跨 IS 边界影响，同一日的泄漏若同时存在于两条路径，仍可能通过。本次成交数量判断依据执行代码的输入和调用顺序。见 `README.md:36–39`、`strategy.py:337–345`。
5. **低｜策略标识多出空格。** 配置值为 `994_ dynamically_optimal_portfolios_for_monot`，README 标题和日志 JSON 沿用了该拼写，与目录标识不同。按精确策略名关联结果的程序可能受影响。见 `config.yaml:1`、`README.md:1`、`strategy.py:357–369`、`codex_rerun_logs/rerun_20261128_200800.log:21`。

论文式 (1.5) 的效用可写成常数减去截断平方缺口，代码最小化等价的情景平均损失。实现用滚动 ETF 历史情景和带约束的数值优化取得局部敞口，再按季度目标差额进行周度反馈。季度重置、多头与资金上限，以及固定交易成本属于本实现。README 已将连续时间独立增量模型与全局 MMV 理论解列为未复现范围，与原文第 2.4 节、定理 2.16 及第 4 节一致。见 `strategy.py:135–180`、`strategy.py:226–240`、`README.md:7–13`、`README.md:54–55`。[论文 v1 全文](https://arxiv.org/html/2503.08272v1)

## 数据与滞后

- 正式配置只使用 Yahoo Finance 经 yfinance 提供的免费公开 ETF 日线和分配数据。有缓存即读本地 CSV，缺少缓存时才调用 Yahoo 日线接口。六份缓存的日期序列一致，覆盖 2007-06-01 至 2025-12-31。审查范围内的正式路径无 CRSP、WRDS、PERMNO、收费或加密货币数据请求，无券商 API、对外委托或凭证读取。BIL 只用于超额夏普，组合现金收益为零。见 `config.yaml:2–8`、`strategy.py:41–97`、`strategy.py:206–217`、`strategy.py:248–263`、`strategy.py:324–333`。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/)
- 单边佣金和滑点各 5 bp，合计 10 bp，按买卖绝对名义额扣减。资金平衡求根将摩擦计入资金约束，SPY 基准使用同一调仓函数及费率。见 `config.yaml:14–15`、`strategy.py:188–203`、`strategy.py:217–225`、`README.md:27–30`。
- 计分 IS 为 2009-01-05 至 2018-12-31，OOS 为 2019-01-02 至 2025-12-31。每周首个交易日开盘模拟成交，正式信号使用上一交易日收盘及此前的组合状态和情景。没有宏观、财报或成份名单输入，故无相应的发布滞后需要施加。见 `config.yaml:5–11`、`strategy.py:163–185`、`strategy.py:226–242`、`strategy.py:324–344`、`codex_rerun_logs/rerun_20261128_200800.log:21`。

## 第二遍：滞后与幸存者偏差

- **价格时间与情景。** 从正式模拟调用回溯，执行行开盘因子为当日开盘加当日分配再除以前收盘。滚动五日情景取向后窗口，以 `fill_row - 1` 为最后情景日期，反馈也读取该滞后行的组合收盘值。没有用未来收益作标签，也没有前填、回填或插值；报价缺失或标的日历不一致时会报错。全体标的同一交易日共同缺行仍可能漏检。未发现当日收盘触发当日收盘成交的路径。见 `strategy.py:107–132`、`strategy.py:163–181`、`strategy.py:217–243`、`strategy.py:342–345`、`config.yaml:9`。
- **发布时点。** 程序按公司行动生效日使用金额，未按公告时间施加滞后，也没有当时可见的行情或分配版本。历史 `Adj Close` 未用于模拟；拆股调整单位在相邻一致计价的比值中抵消。复读未找到引用未来生效事件的代码，但现有快照无法逐笔排除事后修订或实际公布晚于模拟使用时点。见 `strategy.py:50–57`、`strategy.py:88–97`、`strategy.py:115–132`、`README.md:36–38`、`README.md:56–57`。
- **标的范围。** 六只基金均在预热起点前已经成立，缓存首尾未见成立前报价或样本内终止。程序直接用基金自身历史，未用指数成份名单重构历史。QQQ 的同一基金历史沿用现用代码，2011-03-23 之前当时的代码为 QQQQ。材料未提供用当时信息重建固定名单的规则，整段数据覆盖只能事后确认。程序也没有退市退出、替换或按当时代码维护标的的规则。见 `config.yaml:2–8`、`strategy.py:49–58`、`strategy.py:103–131`、`strategy.py:303–333`、`README.md:52`。[SPY](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) · [IWM](https://www.ishares.com/us/literature/fact-sheet/iwm-ishares-russell-2000-etf-fund-fact-sheet-en-us.pdf) · [TLT](https://www.ishares.com/us/products/239454/ishares-1020-year-treasury-bond-etf) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [Nasdaq 代码变更公告](https://ir.nasdaq.com/node/70761)

## 成交数量检查

**PASS。** 旧头寸名义额先按执行日开盘因子更新，季度目标差额取滞后收盘净值。以开盘头寸和已有现金合计的资金为上限，`rebalance` 求解扣费后资金，再乘目标权重确定新头寸名义额。交易名义额是新头寸与开盘旧头寸的差额，对应分数份额可用执行日开盘价换算。策略及基准都在调仓结束后才乘以执行日收盘价与开盘价之比，故当日收盘及之后的价格均不进入本次规模或成交。见 `strategy.py:117–132`、`strategy.py:188–203`、`strategy.py:219–243`、`config.yaml:9`。

## 参数敏感性

正式参数为 252 个交易日的情景窗口、5 个交易日的情景长度、20 的单位目标差额敞口上限、5% 的季度目标、每周首日调仓、1 个交易日的信号滞后、满仓上限，以及各 5 bp 的佣金与滑点。截断效用、动态目标差额和固定 ETF 池也影响结果。见 `config.yaml:2–19`、`strategy.py:135–180`、`strategy.py:226–240`。

- **窗口、季度目标和摩擦均会改变结果。** 官方 IS 基准配置 CAGR 约 6.07%，BIL 超额夏普约 0.901。窗口改为 189 和 315 日时，超额夏普分别约 0.809 和 0.688，最大回撤分别约 −9.84% 和 −15.27%。季度目标为 4% 和 6% 时，CAGR 分别约 4.82% 和 7.05%，年化波动分别约 5.43% 和 7.53%。双倍摩擦下 CAGR 约 5.34%，超额夏普约 0.781。见 `codex_rerun_logs/rerun_20261128_200800.log:3–8`、`codex_rerun_logs/rerun_20261128_200800.log:14`。
- **截断的增量效果在 IS 很小，反馈会改变风险暴露。** 不截断时，CAGR 约 6.07%，超额夏普约 0.901，和正式配置接近。固定差额时，CAGR 约 7.26%，年化波动约 8.92%，超额夏普约 0.806。日志记录 IS 有 23/522 次、全样本有 134/887 次信号触发情景截断，正式路径仅 2 个季度在周度检查时达到目标。因此 IS 对照不足以推断截断在全部市场情形中的贡献。见 `codex_rerun_logs/rerun_20261128_200800.log:9–14`。
- 官方日志共列 8 组（含正式配置），敏感性比较仅用 IS。窗口及季度目标的改动足以改变收益或回撤，规格对这些参数有明显敏感性。情景长度、敞口上限、执行频率、滞后、标的更换以及参数联动没有专项对照。本次仅用该日志和代码评估，未追加敏感性探针或用 OOS 选择参数。见 `strategy.py:279–299`、`strategy.py:337–344`、`codex_rerun_logs/rerun_20261128_200800.log:20`。

## 建议

- 保存逐周信号日期、执行日开盘价、成交前后名义额和公司行动来源。将收盘扰动检查做成小型可重复检查，直接断言当次名义额不随成交日收盘变化。对分配分别记录公告日、除息日和到账日，并比较到账时点、统一开盘报价及固定滑点假设对结果的影响。
- 后续研究先冻结可按当时信息重建的基金池规则和历史代码映射，显式处理基金成立、停牌、清盘与退市。对照完整交易所日历，并用同风险池的简单配置辅助解读 SPY 对照。设计与参数筛选限于 IS，使用预先锁定的后续样本评估。
- 后续统一配置、README 和机器可读结果中的策略标识，保留本次官方复跑元数据和原始结果。
