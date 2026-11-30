# REVIEW（Codex 自审）— 841_transfer_learning_for_portfolio_optimiza

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话进行，本会话未编写这份策略。
- 审查时间：2026-11-28 04:16:44 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器官方复跑已回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/841_transfer_learning_for_portfolio_optimiza_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 04:13:02 CET（Europe/Oslo），耗时 2 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/841_transfer_learning_for_portfolio_optimiza_self/codex_rerun_logs/rerun_20261128_041324.log`，实测 SHA-256 为 `692d1e7b4964d75c11bdaf18c78c40d60e547f1b179c44d1e8d2356252600087`。哈希、日志正文及指标与 `backtest_results.md:8–31` 一致。`backtest_results.md:5–7` 记载原目录命令及日志路径，编排器提供的命令指向审查副本。副本内 `logs/run_20261128_041302.log` 与官方复跑日志逐字节相同。本会话复用官方日志，未执行策略。

## 数字核对

`backtest_results.md:15–31` 的 17 行嵌入日志与官方复跑日志逐字节相同。已解析并核对 `RESULTS_JSON` 中策略和等权基准的 IS、OOS、全样本六组指标与逐行输出。策略的 IS 174 笔和 OOS 189 笔合计 363 笔，与结果文件摘要一致。`strategy.py:235–241,260–268,287–288,365–366` 按每只 ETF 超过阈值的非零模拟成交额计笔，并要求两个期间均有成交。

```
ROBUSTNESS (IS only)
  transfer_strength=0.1 {"cagr": 0.08433767590230978, "ann_vol": 0.14684354159767737, "sharpe": 0.6250798151006568, "sharpe_excess": 0.5756467465555196, "max_drawdown": -0.2152762389105346, "total_return": 0.6244569378974927, "turnover": 6.308655099148909, "n_trades": 164}
  transfer_strength=0.3 {"cagr": 0.09478823493998823, "ann_vol": 0.14818719969755367, "sharpe": 0.6855049761113134, "sharpe_excess": 0.6365497608804523, "max_drawdown": -0.21655375696782797, "total_return": 0.7205551032199373, "turnover": 5.611499839273481, "n_trades": 200}
  transfer_strength=0 {"cagr": 0.07984640596104331, "ann_vol": 0.14617001670061835, "sharpe": 0.5988788056245739, "sharpe_excess": 0.5492326891808634, "max_drawdown": -0.21278331332661526, "total_return": 0.5845543693099957, "turnover": 6.650042278302417, "n_trades": 148}
  cost_and_slippage_multiplier=2 {"cagr": 0.08138598707506683, "ann_vol": 0.14750470840850885, "sharpe": 0.6044580313105324, "sharpe_excess": 0.5552709974290386, "max_drawdown": -0.21997357236082726, "total_return": 0.5981396883638412, "turnover": 5.910424037720418, "n_trades": 174}
PARAM_COMBOS_TRIED: 5
TRANSFER_ACTIVE_REBALANCES: 144/144
BENCHMARK: Equal-weight target ETFs, monthly, matched fill timing and expenses
IS: {"cagr": 0.08780203653510799, "ann_vol": 0.1474781921873856, "sharpe": 0.6446630701275738, "sharpe_excess": 0.5954556399374572, "max_drawdown": -0.21607908425080513, "total_return": 0.6558047608672739, "turnover": 5.913227921004048, "n_trades": 174}
BENCHMARK_IS: {"cagr": 0.08267212739249286, "ann_vol": 0.1365725590598129, "sharpe": 0.6501609479243124, "sharpe_excess": 0.5971428791235006, "max_drawdown": -0.20490863819752136, "total_return": 0.6095628980613994, "turnover": 0.36369056293687996, "n_trades": 432}
OOS: {"cagr": 0.1909609053707113, "ann_vol": 0.23893209862179438, "sharpe": 0.8516969373488429, "sharpe_excess": 0.742045479178844, "max_drawdown": -0.308132734375268, "total_return": 1.845642318510754, "turnover": 4.42643140411026, "n_trades": 189}
BENCHMARK_OOS: {"cagr": 0.12863943077202022, "ann_vol": 0.20588580071992138, "sharpe": 0.6915372872255003, "sharpe_excess": 0.5643974270171426, "max_drawdown": -0.38186830286899254, "total_return": 1.0629899101089797, "turnover": 0.31716259267373675, "n_trades": 432}
FULL: {"cagr": 0.13817921094795604, "ann_vol": 0.1985096216650664, "sharpe": 0.7518517911796766, "sharpe_excess": 0.6676445696011456, "max_drawdown": -0.30813273437526834, "total_return": 3.7118280987154844, "turnover": 5.170322305538233, "n_trades": 363}
BENCHMARK_FULL: {"cagr": 0.10540163883876885, "ann_vol": 0.17465789095135462, "sharpe": 0.661683082247369, "sharpe_excess": 0.5660587048069028, "max_drawdown": -0.38186830286899287, "total_return": 2.3205120183864256, "turnover": 0.3404419946277945, "n_trades": 864}
```

## 主要问题

1. **中｜固定存续样本。** 行业配对回顾性选定并贯穿全期。代码要求固定名单在整张行情表中均有有效数据，基金若清盘后缺价会使回测中止。缺少回测起点可核验的行业纳入规则、历史候选名单与清盘处置，幸存者偏差的方向和幅度无法由现有日志量化。`config.yaml:4–11`，`strategy.py:97–109,304–306`，`README.md:45`。
2. **中｜公司行动的可用时间及现金口径。** 信号按 Yahoo 快照的除息日期使用每份分配额，快照只有总抓取时间，无法核对历史首次发布时间和事后修订。模拟在除息日收盘将应收分配记入可用现金，可能在实际派息前用于后续调仓。固定滑点和开盘一次成交也仅刻画简化执行。README 已披露这些局限。`strategy.py:61–79,97–102,254–265,329–335`，`README.md:28–29,47–48`。
3. **中｜样本外证据的范围。** 代码的备选参数计算和压力测试截断于 2019-12-31，主规格在 OOS 沿用同一参数滚动估计，持仓跨分界连续。OOS 在 2020 年开始，早于策略所引论文的 2023 年公开日期，因此是回顾性历史留出。OOS 日志中的对照为等权，同池无迁移规格只在 IS 输出，现有结果不能单独归因于迁移项。`config.yaml:13–21`，`strategy.py:292–298,339–364`，`README.md:7,36,40,46`。[原论文与公开日期](https://arxiv.org/abs/2307.13546)
4. **低｜执行诊断的含义和边界。** `TRANSFER_ACTIVE_REBALANCES` 统计有效迁移系数为正的日期，无法据此认定权重相对无迁移解发生变化。日期校验使用行情自身的索引，所有标的若同时缺失某个交易日，正滞后检查仍可能通过。`strategy.py:83–90,186–190,353–356,367`。

## 数据与滞后

- 数据路径为本地 Yahoo Finance 快照，缓存缺失时调用 `yfinance.download` 读取免费公开的日线及公司行动。名单只含美股行业 ETF、在美国上市的全球行业 ETF 和 BIL。未发现 CRSP、WRDS、PERMNO、加密资产数据请求、付费数据调用、经纪商接口或下单代码。`strategy.py:19–30,36–79,244–268,304–306`，`config.yaml:4–11`，`README.md:24–25`。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance)
- 代码关闭 `auto_adjust` 和 `repair`，取 Yahoo 拆股调整口径的 `Open` 和 `Close`。信号收益用当日 `Close` 加每份分配后除以上日 `Close`，再减 1。模型用日线与生效分配，两域窗口截至信号日收盘。BIL 仅用于绩效比较。未引入财报、宏观数据或相应发布滞后。费用和滑点各为每边 5 bps，按开盘买卖金额的绝对变动合计扣减，基准使用同一规则。`strategy.py:50–54,97–102,193–198,218–249,271–284,329–335,357–364`，`config.yaml:21–24`，`README.md:27–30,37–39`。
- 来源对照。实现保留论文式（2）和（3）的源组合夏普优化与目标权重平方惩罚。论文实验用固定惩罚，并以目标测试期数据计算迁移风险。本实现用历史滚动窗口计算源夏普和高斯 Wasserstein-2 距离，以此折减惩罚，另加收缩协方差、行业 ETF 配对和次日开盘执行。README 已交代这些改动。代码直接调用 scikit-learn 的 Ledoit–Wolf 估计和 SciPy 的 SLSQP 求解，与 README 的方法说明一致。README 对参考笔记本以此前收盘价定量、以当日收盘价估值的描述，与笔记本代码相符。`strategy.py:113–175,178–214,254–266`，`README.md:9–18,49`。[原论文第 2.2、3 节](https://arxiv.org/pdf/2307.13546) · [参考笔记本](https://github.com/Kali-Uga/etf-portfolio-optimization/blob/main/notebooks/01_etf_portfolio_optimization.ipynb)

## 第二遍：滞后与幸存者偏差

- 从行情字段、收益、滚动拟合到成交入口重新追踪。`Close.shift(1)` 取上一行，源域与目标域截片均止于信号收盘；模型未读入未来收益标签，迁移折减也只用这两个历史窗口。`fill = signal + lag` 要求正间隔，官方配置为 1 个交易日，成交用下一行 `Open`。价格缺失直接报错，无向前或向后填充。分配使用除息日字段而无历史发布版本，发布时间风险仍在。`strategy.py:97–109,178–215,254–266,316–318,329–335,349–359`，`config.yaml:21`。
- 静态核对本地快照，名单中的标的从预热期第一行即有有效开收盘价，目标基金发行人亦列示其成立时间早于预热期，未见成立前补价。代码只读基金层面行情及行动，不查询今日指数成分来重建历史股票池。没有同期记录能说明这组基金如何入选，也没有逐期纳入、退出和清盘处理。`data_cache/yahoo_7197dd5609a15aa0.csv:1–5`，`config.yaml:4–16`，`strategy.py:97–109,304–306,329–335`，`README.md:45`。[iShares 基金成立日期](https://www.ishares.com/us/products/etf-investments)

## 成交数量检查

**通过。** `simulate` 只把成交日 `opening`、旧持仓、当时现金、目标权重与费率传给 `fill_at_open`。先用开盘价计算旧仓市值，再按含费用和滑点的自融资预算求目标金额及剩余现金，最后用目标金额除以同一开盘价得到新持仓份额。成交额也以开盘价计算。成交日分配在开盘成交后入账，成交日收盘只参与盘后净值计算，次日及更晚价格未进入此次定量。`strategy.py:218–241,254–267`。

## 参数敏感性

- 主要设定为源窗口 756 个交易日、目标窗口 252 个交易日、月度调仓、滞后 1 个交易日、基础迁移强度 0.20、费用和滑点各 5 bps，另有固定行业配对、Ledoit–Wolf 协方差与有效强度折减。纯多头全投资约束允许单只 ETF 权重达到 100%，短目标窗的均值误差可使解集中。`config.yaml:4–10,18–28`，`strategy.py:113–115,134–175,178–215`。
- 官方日志计 5 组规格，含基准参数、三个 IS 替代强度及一组 IS 成本压力。IS 中，强度 0、0.10、0.20、0.30 的 CAGR 与普通夏普在所测点依次上升，两项在 0.30 时均最高。主规格仍为 0.20。费用与滑点同时翻倍后，主规格 IS CAGR 从 8.78% 降到 8.14%，夏普从 0.645 降到 0.604。默认规格 IS CAGR 略高于等权，夏普略低；费用压力下 IS CAGR 也低于日志中的原费率等权。该压力结果只对主规格加费，无法判断双方同时加费时的相对表现。`codex_rerun_logs/rerun_20261128_041324.log:3–12`，`strategy.py:339–347,361–364`。
- 随着所测迁移强度上升，IS 年化换手从 6.65 倍降到 5.61 倍。主规格 IS 年化换手约 5.91 倍，高于等权的 0.36 倍，费用假设对相对收益有实质影响。窗口、滞后、调仓频率、行业池和相邻强度的交互均缺乏压力结果，OOS 稳健性证据有限。判断只依据代码与官方日志，本会话未另做探测或据 OOS 选参。`config.yaml:4–28`，`strategy.py:339–364`，`codex_rerun_logs/rerun_20261128_041324.log:3–16`。

## 建议

- 保留主规格及复跑日志。后续研究应记录回测起点可执行的 ETF 纳入标准及历史候选、清盘处置，并核对除息数据的首次可得时间，将应收分配与派息日可用现金分开。
- 预先固定对照和费用口径，报告同一条件下的无迁移与等权结果。窗口、迟一档成交和行业集中度的敏感性可先在 IS 评估，再将锁定的规格用于新的留出期。
