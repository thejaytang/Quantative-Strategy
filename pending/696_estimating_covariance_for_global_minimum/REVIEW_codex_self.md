# REVIEW（Codex 自审）— 696_estimating_covariance_for_global_minimum

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写该策略副本。
- 审查时间：2026-11-27 19:20:59 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方已回测日志，本会话未另跑。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/696_estimating_covariance_for_global_minimum_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 19:16:17 CET（Europe/Oslo），耗时 46 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/696_estimating_covariance_for_global_minimum_self/codex_rerun_logs/rerun_20261127_191709.log`，实算 SHA-256 为 `1de7db54edff88fac7f846b895838db5343315ccc4d7bd55844f5f0b4e6ae6c8`，与 `backtest_results.md:8` 一致。

## 数字核对

`backtest_results.md:15–35` 的内嵌日志与复跑日志逐字节相同。策略与等权基准的 IS、OOS、全样本各项指标均与 `RESULTS_JSON` 一致。策略 IS 有 937 笔、OOS 有 708 笔，全样本 1645 笔与 `backtest_results.md:9` 一致。成交数按每次调仓中成交金额非零的 ETF 计数，金额进入持仓与现金账本，手续费与滑点随成交扣除（`strategy.py:307–349`、`strategy.py:354–368`、`strategy.py:464–476`）。

```text
LOOKAHEAD_CHECK: {"signal_to_fill_sessions": 1, "signal_data": "close and ex-date actions", "size_price": "fill-session open", "IS_prefix_matches": true, "last_training_label_before_oos": "2019-12-02", "oos_coefficients_frozen": true}
IS: {"cagr": 0.08037614925266823, "ann_vol": 0.05538843766648379, "sharpe": 1.4236804074816936, "sharpe_excess": 1.3147078821566949, "max_drawdown": -0.07620269757916531, "total_return": 0.7169531615310951, "turnover": 1.826439306259177, "n_trades": 937}
BENCHMARK IS (monthly equal weight): {"cagr": 0.10313861908008115, "ann_vol": 0.08751355063079962, "sharpe": 1.165660816383629, "sharpe_excess": 1.0961126508134431, "max_drawdown": -0.12850578484088304, "total_return": 0.9864255267486721, "turnover": 0.4363329783695433, "n_trades": 1008}
OOS: {"cagr": 0.04500994756001764, "ann_vol": 0.08824132375722009, "sharpe": 0.543148711000074, "sharpe_excess": 0.2467338266817238, "max_drawdown": -0.17168297782971498, "total_return": 0.30142471057836007, "turnover": 1.8980653807819414, "n_trades": 708}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.10807856915941993, "ann_vol": 0.14823465609331513, "sharpe": 0.7667908267474826, "sharpe_excess": 0.5901864943192632, "max_drawdown": -0.27058801252876474, "total_return": 0.8480591342227712, "turnover": 0.36524388164101707, "n_trades": 864}
FULL: {"cagr": 0.06392029017525847, "ann_vol": 0.07240973476080197, "sharpe": 0.8920478515112652, "sharpe_excess": 0.6802024063904482, "max_drawdown": -0.17168297782971542, "total_return": 1.2344852713222192, "turnover": 1.859470535733284, "n_trades": 1645}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.10541399452027522, "ann_vol": 0.11939655932031476, "sharpe": 0.8994014124119845, "sharpe_excess": 0.7707790510111322, "max_drawdown": -0.27058801252876474, "total_return": 2.6710318391611483, "turnover": 0.4035493826916786, "n_trades": 1872}
PARAM_COMBOS_TRIED: 7
已回测
RESULTS_JSON: {"strategy": "696_ estimating_covariance_for_global_minimum", "data_range": {"warmup_start": "2008-01-02", "start": "2013-01-02", "is_end": "2019-12-31", "oos_start": "2020-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.08037614925266823, "ann_vol": 0.05538843766648379, "sharpe": 1.4236804074816936, "sharpe_excess": 1.3147078821566949, "max_drawdown": -0.07620269757916531, "total_return": 0.7169531615310951, "turnover": 1.826439306259177, "n_trades": 937}, "oos": {"cagr": 0.04500994756001764, "ann_vol": 0.08824132375722009, "sharpe": 0.543148711000074, "sharpe_excess": 0.2467338266817238, "max_drawdown": -0.17168297782971498, "total_return": 0.30142471057836007, "turnover": 1.8980653807819414, "n_trades": 708}, "full": {"cagr": 0.06392029017525847, "ann_vol": 0.07240973476080197, "sharpe": 0.8920478515112652, "sharpe_excess": 0.6802024063904482, "max_drawdown": -0.17168297782971542, "total_return": 1.2344852713222192, "turnover": 1.859470535733284, "n_trades": 1645}, "benchmark": {"name": "monthly_equal_weight", "cagr": 0.10541399452027522, "ann_vol": 0.11939655932031476, "sharpe": 0.8994014124119845, "sharpe_excess": 0.7707790510111322, "max_drawdown": -0.27058801252876474, "total_return": 2.6710318391611483, "turnover": 0.4035493826916786, "n_trades": 1872, "is": {"cagr": 0.10313861908008115, "ann_vol": 0.08751355063079962, "sharpe": 1.165660816383629, "sharpe_excess": 1.0961126508134431, "max_drawdown": -0.12850578484088304, "total_return": 0.9864255267486721, "turnover": 0.4363329783695433, "n_trades": 1008}, "oos": {"cagr": 0.10807856915941993, "ann_vol": 0.14823465609331513, "sharpe": 0.7667908267474826, "sharpe_excess": 0.5901864943192632, "max_drawdown": -0.27058801252876474, "total_return": 0.8480591342227712, "turnover": 0.36524388164101707, "n_trades": 864}, "full": {"cagr": 0.10541399452027522, "ann_vol": 0.11939655932031476, "sharpe": 0.8994014124119845, "sharpe_excess": 0.7707790510111322, "max_drawdown": -0.27058801252876474, "total_return": 2.6710318391611483, "turnover": 0.4035493826916786, "n_trades": 1872}}}
```

## 主要问题

1. **中 · 固定基金名单带来选择与幸存者偏差**（`config.yaml:3–5`、`strategy.py:109–127`、`strategy.py:396–398`、`README.md:30`）。入选基金在预热开始前已经存在，且均覆盖本次回测。研究回顾性地固定这组存续产品，缺少可复核的事前选取记录和清盘、合并或退市时的处理规则。整段报价校验会在单只基金缺报价时报错。同池等权基准共享这一限制。
2. **中 · 开盘成交与分配再投资有理想化假设**（`strategy.py:144–167`、`strategy.py:307–347`、`README.md:28–29`）。模型在正式开盘价已知后定量，并以该开盘价为成交基准扣固定滑点。这个口径满足本次的开盘定量规则。开盘竞价订单须在成交价形成前提交，回测也未模拟价差波动、市场冲击、成交量限制或部分成交。除权日开盘前把应收分配折算为份额会提前反映再投资效应，实际付款日、结算与税费均未建模。[NYSE Arca 竞价规则](https://www.nyse.com/trade/auctions)
3. **中 · OOS 的风险调整后表现下降**（`README.md:27`、`strategy.py:267–303`、`codex_rerun_logs/rerun_20261127_191709.log:13–16`）。策略夏普从 IS 的 1.424 降至 OOS 的 0.543，低于同期等权的 0.767。OOS 年化波动为 8.82%，低于等权的 14.82%，同期 CAGR 为 4.50%，等权为 10.81%。该历史切分隔离了系数拟合。研究设计参考了 2025 年论文，因而 OOS 仍属于回顾性评估。
4. **低 · 公司行动的供应商标记比 README 描述更宽**（`strategy.py:144–167`、`README.md:29,36`）。缓存中 XLF 在 2016-09-19 的公司行动记入 `Stock Splits`，当日股息与资本利得分配字段均为零。发行人文件将该事件列为向持有人实物分配 XLRE。回测因此依赖供应商已处理的报价基准来衔接该事件，代码没有单独计入收到的 XLRE 份额。影响幅度未单独测算。[发行人提交的 XLF 说明](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [发行人 Form 8937](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
5. **低 · 运行记录的路径与缓存读取兼容性**（`backtest_results.md:4–8,15`、`strategy.py:94–98`、`codex_rerun_logs/rerun_20261127_191709.log:1–2`）。结果文档记录了原目录下的命令和日志路径，日志中的 Pandas 警告也显示原目录路径，编排器提供的复跑命令指向审查副本。副本中的两份日志与结果文档内嵌日志一致，命令路径差异保留为元数据差异。结果文档列出的审查文件名与本次指定文件名也有出入。缓存读取用到已弃用的 `float_precision`，当前仅产生警告。
6. **低 · 结果标识多出空格**（`config.yaml:1`、`README.md:1`、`strategy.py:480–481`）。`RESULTS_JSON` 中的策略标识在 `696_` 后有一个空格。按目录名精确匹配的入库程序可能无法识别该标识。

## 数据与滞后

- 唯一行情入口是 Yahoo Finance 的免费公开日线和公司行动，经 `yfinance` 下载并缓存。官方日志显示本次走缓存读取分支。配置仅含美国行业 ETF、IEF、TLT、GLD 和用作超额夏普参照的 BIL。策略和等权基准均走同一执行函数。代码没有 CRSP、WRDS、PERMNO、加密资产数据抓取、付费行情接口、券商接口或实盘下单路径（`config.yaml:3–5`、`strategy.py:86–106`、`strategy.py:396–398`、`strategy.py:423–425`、`strategy.py:464–471`）。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 信号使用截至前一交易日收盘的收益窗，月初首个交易日开盘成交。每边对实际成交金额扣 5 bps 成本及 5 bps 滑点，先卖后买，采用零碎份额，余留现金不计息。代码与 README 的执行口径一致（`config.yaml:13–16`、`strategy.py:183–190`、`strategy.py:267–303`、`strategy.py:307–349`、`strategy.py:378–382`、`README.md:28`）。
- IS 为 2013-01-02 至 2019-12-31，按年扩展训练。OOS 为 2020-01-02 至 2025-12-31，首次 OOS 调仓前最后一次拟合使用的最晚标签结束于 2019-12-02，此后系数冻结，协方差估计继续滚动。脚本比对完整路径与截断路径的 IS 权重及拟合日期（`strategy.py:267–304`、`strategy.py:427–431`、`strategy.py:445–462`）。
- 论文采用 DLinear、解析无权重上下限的 GMVP 与事后最优差额损失。此处采用双窗 PCA、对角收缩、仅做多且设上限的 GMVP，以持有期实现协方差计算目标权重的方差损失。基准为同池月度等权。README 将其表述为论文思路在 ETF 上的简化应用，与实现一致（`README.md:7–11,26`、`strategy.py:171–245`、`strategy.py:468–471`）。[论文第 3 节和第 5 节](https://arxiv.org/html/2508.10776v1)

## 第二遍：滞后与幸存者偏差

- **行情与标签。** 沿 `load_prices → prepare_market → make_targets → simulate` 复读。窗口截于 `fill - lag`，默认晚一交易日到开盘成交，无同收盘成交。开盘与收盘报价均拒绝缺失或非正值，未作前填或后填，只有资本利得分配字段缺失时补零。开盘至开盘标签按结束日索引，使用结束日开盘和前一日数据。拟合只接收结束索引不晚于信号日或 IS 截止日中较早者的标签（`strategy.py:109–127`、`strategy.py:144–167`、`strategy.py:183–190`、`strategy.py:267–303`、`strategy.py:337–349`）。
- **发布时点。** 代码无宏观或财报发布序列。公司行动按除权日生效，成交日分配可进入开盘前份额调整。缓存仅有整批抓取时间，无逐条公告或供应商修订时间，无法逐笔证明历史数据在所用时点已公开。以 IEF、TLT 为例，发行人的分配日程说明在除权日前一营业日收盘后公告。这个例子支持相应除权日开盘可知的假设，记录仍未覆盖全样本的逐条首次可用时间（`strategy.py:94–107`、`strategy.py:144–167`、`strategy.py:337–344`）。[iShares 分配日程](https://www.blackrock.com/us/individual/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- **资产池。** 本地缓存中全部配置代码均有 2008-01-02 至 2025-12-31 的首末开收盘记录，未发现上市前回填。九只原始行业基金、IEF、TLT、GLD 和 BIL 均在预热前推出。策略读取基金自身报价，无历史成分股重建或用今日指数成员回填的步骤。基金名单在当时具备可列出性，但没有证据表明选取过程仅使用当时的信息，退市基金也未进入样本（`config.yaml:3–11`、`strategy.py:109–127`、`strategy.py:396–398`、`README.md:30`）。[行业基金年报](https://www.sec.gov/Archives/edgar/data/1064641/000095012312013525/b30061a1nvcsr.htm) · [IEF 与 TLT 基金名录](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [GLD 上市资料](https://www.spdrgoldshares.com/usa/gld/) · [BIL 上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:337–344` 先用前收盘及当日除权分配调整已持份额，再将份额乘以成交日开盘价得到旧持仓市值。日志的开盘定量说明与代码一致。调仓函数以该市值和现金求开盘组合价值，再用 `brentq` 求扣除摩擦后可投资的金额比例。目标开盘金额减旧持仓开盘金额决定买卖差额，并按卖出所得和可用现金约束买入（`strategy.py:307–327`）。成交后金额除以同一开盘价得到新份额，成交日收盘价到 `strategy.py:347–349` 才进入净值和当日收益。成交金额、份额及买入缩减均不依赖成交日收盘或更晚的报价。

## 参数敏感性

- 主参数为快慢窗 63/252 个交易日、3 个主成分、单资产目标权重上限 25%、最少 36 个训练月、状态截断 ±2、系数界限 ±4、L2 惩罚 0.01，以及月度调仓、滞后 1 个交易日与每边成本和滑点各 5 bps（`config.yaml:13–33`）。官方日志的 7 组包括默认组和 6 个 IS 变体。变体仅在截断至 IS 的数据上模拟，OOS 输出使用默认配置（`strategy.py:427–446`、`strategy.py:464–479`）。
- 在已测的 2/4 个主成分及 210/294 日慢窗变体中，IS 年化波动为 5.51%–5.63%，夏普为 1.410–1.443，默认值为 5.54% 和 1.424。已测范围内，波动率与夏普对这两项的小幅改动相对平稳，回撤和换手仍有变化（`codex_rerun_logs/rerun_20261127_191709.log:6–9,13`）。
- 只用慢窗 PCA、关闭学习时，IS CAGR 为 8.50%、夏普 1.492、年化双边换手约 1.382 倍，默认值为 8.04%、1.424 和 1.826 倍。默认组的波动与最大回撤略低。这一消融同时移除了快窗混合和可学习的对角收缩，无法归因给某一个系数。成本和滑点各翻倍时，IS CAGR 从 8.04% 降至 7.84%，夏普从 1.424 降至 1.390（`strategy.py:292–303`、`codex_rerun_logs/rerun_20261127_191709.log:10–13`）。
- 官方变体未单测快窗、权重上限、训练月数、正则强度、系数边界、状态截断或执行滞后。权重上限会改变优化的活跃约束，风险状态变化会影响快慢窗混合的价值，已测结果只支持有限的 IS 判断。现有输出也不足以将 OOS 的低波动归因于学习模块。本次只使用官方日志和静态审查，未另跑参数探针或按 OOS 表现挑选参数。

## 建议

1. 把固定基金池的事前选取依据与适用起点写入研究记录，后续用历史可用的基金名单与清盘规则复核幸存者偏差。
2. 为公司行动留存公告时点和数据快照，对特殊实物分配单独对账。将开盘竞价的定量时点和分配由应收到可用的时间差纳入后续执行敏感性检验。
3. 若需评估学习模块是否改善低波动目标，预先锁定与无学习慢窗 PCA 的比较口径，使用新的留出区间。统一运行记录、审查文件名与策略标识，并在依赖更新前复核缓存读入精度。
