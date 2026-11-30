# REVIEW（Codex 自审）— 974_portfolio_optimization_with_relative_tai

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次会话未编写这份策略。
- 审查时间：2026-11-28 16:47:08 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式复跑日志。本会话未另行运行策略。命令 `cd /workspace/codex_runs/quant_burn/review_runs/974_portfolio_optimization_with_relative_tai_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 16:24:15 CET（Europe/Oslo），退出码 0，耗时 6 秒。日志 `/workspace/codex_runs/quant_burn/review_runs/974_portfolio_optimization_with_relative_tai_self/codex_rerun_logs/rerun_20261128_162429.log`。实算 SHA-256 为 `62bcad5982c822f65068d9970120408bf6cd9ad83436e0292e0fde8f6b58429f`，与 `backtest_results.md:8` 一致，日志正文和数值均一致。

## 数字核对

`backtest_results.md:15–35` 的日志代码块与指定日志逐字节相同。策略和 DIA 的样本内、样本外、全期六组指标均与末行 `RESULTS_JSON` 对应字段一致。策略样本内 660 笔、样本外 300 笔，全期 960 笔，与 `backtest_results.md:9` 相符。`strategy.py:226–234` 仅将超过金额容差的单只证券买卖计为成交，`strategy.py:336–337` 要求两个样本期各有模拟成交。`backtest_results.md:5–7` 记录原目录命令及日志路径，本报告按编排器提供的副本路径列出复跑信息。

```
PARAM_COMBOS_TRIED: 8
MONTHLY_REBALANCES: 32
MAX_RISK_BUDGET_RESIDUAL: 2.91e-07
IS {"cagr": 0.09312942250281808, "ann_vol": 0.12996552587497287, "sharpe": 0.7499759371554788, "sharpe_excess": 0.4023324241774028, "max_drawdown": -0.13090613152435449, "total_return": 0.17691323049976893, "turnover": 0.9058456034981591, "n_trades": 660}
DIA IS {"cagr": 0.1368720232119407, "ann_vol": 0.14416859449914599, "sharpe": 0.9616833387294818, "sharpe_excess": 0.647713393351119, "max_drawdown": -0.15714587824494475, "total_return": 0.264494129952751, "turnover": 0.27304582619116236, "n_trades": 1}
OOS {"cagr": 0.2698122052289582, "ann_vol": 0.10640754858923147, "sharpe": 2.2987732029973063, "sharpe_excess": 1.9607428605002073, "max_drawdown": -0.06619468613002688, "total_return": 0.21909602798500405, "turnover": 0.3972546492638985, "n_trades": 300}
DIA OOS {"cagr": 0.10381511989841186, "ann_vol": 0.1247309273497693, "sharpe": 0.8540270662190812, "sharpe_excess": 0.566032466595001, "max_drawdown": -0.09496369622723766, "total_return": 0.08536728083830059, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.14543088249222924, "ann_vol": 0.12309732973004518, "sharpe": 1.1646767973950516, "sharpe_excess": 0.8207217920675275, "max_drawdown": -0.13090613152435449, "total_return": 0.43477024458526814, "turnover": 0.7471955894161287, "n_trades": 960}
DIA FULL {"cagr": 0.12645536886939235, "ann_vol": 0.13830881441893425, "sharpe": 0.9299820689999095, "sharpe_excess": 0.6237872764490812, "max_drawdown": -0.15714587824494475, "total_return": 0.3724405554628121, "turnover": 0.1878718296628744, "n_trades": 1}
```

## 主要问题

1. **严重度：中｜股息提前进入可用资金。** `strategy.py:252–261` 按除息日前持仓计算应收分配，并于除息日收盘把它计入可用现金。随后调仓以该现金定量（`strategy.py:211–221`）。例如 DOW 的 2024-11-29 除息记录进入 2024-12-02 开盘资金基数，实际派付日为 2024-12-13（`data_cache/yahoo_6f98abb859b7fec4.csv:800–801`）。`README.md:23,47` 已披露这项假设，实际派付前的可用资金仍会被高估。 [Dow 派息公告](https://corporate.dow.com/en-us/news/press-releases/dow-declares-quarterly-dividend-of-70-cents-per-share2.html)
2. **严重度：中｜非现金分拆少了证券入账。** 样本内的 3M／Solventum 分拆及样本外的 Honeywell／Honeywell Aerospace 分拆均已发生。缓存对应日期的母公司记录含 `Stock Splits`（`data_cache/yahoo_6f98abb859b7fec4.csv:631,1193`）。信号和模拟依赖供应商处理后的母公司价格，代码无分拆所得股份或相应结算的账目（`strategy.py:103–119,243–261`）。因此无法由此现金与持仓账本重建这些事件的实际组合损益。`README.md:48` 已披露这项局限。 [3M 分拆公告](https://investors.3m.com/news-events/press-releases/detail/1835/3m-completes-spin-off-of-solventum) · [Honeywell 分拆公告](https://investor.honeywell.com/news-releases/news-release-details/honeywell-technologies-launches-independent-pure-play-automation)
3. **严重度：中｜历史股票池与样本外切分均为回顾性设计。** `config.yaml:2–39` 的股票池和切分点在本次计算中固定，稳健性分支只接收样本内行（`strategy.py:290–309,327–335`）。现有材料只能说明这一运行路径，无法追溯该配置在样本外开始前是否已经锁定。历史覆盖要求也使结果只适用于这组完整历史（`strategy.py:69–73,103–117`；`README.md:38,45–48`）。
4. **严重度：低｜开盘执行与对照口径有限。** 手续费和滑点各按单边成交额 5 个基点扣除，初次建仓也计费。模型按日线开盘价同时估值和定量，允许分数份额，未建模流动性及冲击（`config.yaml:44–45`；`strategy.py:211–240`；`README.md:23–25,47`）。DIA 只在首日买入一次，之后分配留在现金中，比较对象是这一现金分配口径下的 DIA 组合（`strategy.py:252–261,331–335`）。
5. **严重度：低｜首次下载存在依赖兼容风险。** 无行情快照时，`strategy.py:39–66` 的白名单会拦截当前环境中 `yfinance` 请求 cookie 或同意页时使用的 Yahoo 子域。该依赖有直接尝试行情接口的路径，冷启动仍取决于接口当时是否接受这类请求（共享虚拟环境 `yfinance/data.py:226–254,292–311,440–454`）。本次采用已有快照，首次下载未实测。
6. **严重度：低｜审查文件索引与本次交付文件名不同。** `backtest_results.md:4` 指向 `REVIEW_codex_self.md`，本次指定文件为 `REVIEW_OUT.md`。

## 数据与滞后

- 唯一市场数据源是 Yahoo Finance 的免费公开日行情和分配事件，经 `yfinance` 抓取或从同源 CSV 快照读入。输入限于固定道指成分及 DIA、BIL。此路径没有 CRSP、WRDS、PERMNO、加密资产取数、付费 API、经纪商 API 或订单提交代码（`config.yaml:2–35`；`strategy.py:39–87,314–337`）。 [Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/SLN2311.html)
- 股票和 DIA 用含分配的收盘至收盘简单收益，开盘成交使用 `Open`。BIL 当日收益仅用于事后计算超额夏普（`strategy.py:103–119,269–282,327–335`）。没有需要另做发布日期滞后的宏观、基本面或财报输入。历史快照保存的是抓取时看到的版本，不能排除供应商事后回填或修订（`strategy.py:74–87`；`README.md:48`）。
- 论文与实现的差异已在 `README.md:7–11,49` 披露。实现沿用市场压力条件下的组合尾部风险，以 DIA 经验场景和等额风险预算替代论文的 NTS 拟合、蒙特卡洛估计及带预期收益约束的局部调权（`strategy.py:122–178,199–204`）。官方日志末行确认暖机起于 2021-10-01，评估为 2024-03-01 至 2026-10-30，样本内截至 2025-12-31。样本外承接此前持仓与现金（`strategy.py:243–266,290–295,327–335`）。 [Kim 原论文，第 2、5 节](https://arxiv.org/pdf/2303.12209)

## 第二遍：滞后与幸存者偏差

- 沿行情准备、目标生成和模拟逐段复读。首笔使用 2024-02-29 收盘及更早数据，2024-03-01 开盘成交。后续月度窗口均以成交日前一交易日收盘为末端，DIA 压力日及股票收益来自同一历史窗口，无未来收益标签、跨样本拟合统计量或同收盘成交（`config.yaml:37,43`；`strategy.py:118,181–204,249–264,327–335`）。开收盘报价缺失会报错，无前向或后向填充。资本利得分配字段缺项补零只涉及事件金额（`strategy.py:69–73,103–118`）。数据准备也未与交易所日历逐日对照，整日缺行可绕过逐值检查。
- 固定名单以 2024-02-26 为锚点。AMZN 替换 WBA 已提前公告并在首条信号前生效，之后只用名单内各股票的历史报价暖机。后续指数变动不会回写名单，例如 INTC 和 DOW 被道指移除后仍保留在策略股票池。这一冻结规则在首次决策时可执行。锚点为事后设定，且有全期数据完整性要求，仍有选择及幸存者偏差。退市或停牌导致缺价时没有退出或结算规则（`config.yaml:2–36`；`strategy.py:69–73,103–117,181–204`；`README.md:45,48`）。 [道指 2024 年 2 月公告](https://press.spglobal.com/2024-02-20-Amazon-com-Set-to-Join-Dow-Jones-Industrial-Average-Uber-to-Join-Dow-Jones-Transportation-Average) · [道指 2024 年 11 月公告](https://press.spglobal.com/2024-11-01-NVIDIA-and-Sherwin-Williams-Set-to-Join-Dow-Jones-Industrial-Average-Vistra-to-Join-Dow-Jones-Utility-Average)
- DIA 和 BIL 均早于暖机期成立，官方快照覆盖到回测末日，未见成立前填价或区间内退市后续价。公司行动在日线中按除息日归属，成交日分配在开盘调仓之后才计入现金。快照修订风险与实际派付时点的差异仍然存在（`config.yaml:34–39`；`strategy.py:103–119,243–261`）。 [DIA 基金资料](https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-dow-jones-industrial-average-etf-trust-dia) · [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:243–259` 将成交日开盘价、原有份额、开盘现金和滞后目标权重传给 `rebalance_at_open`。`strategy.py:211–234` 以开盘价计算原仓市值，用费用与成交额约束求扣费后的目标金额，再用同一开盘价换算目标份额。买卖金额取目标金额与原仓开盘市值之差，剩余现金也在这一步确定。成交日收盘价在成交后才用于组合估值，成交日分配也在成交后才入账（`strategy.py:252–265`）。因此在其他输入固定时，修改成交日收盘价或更晚价格不会改变该次的股数、买卖额或剩余现金。

## 参数敏感性

- 默认规格是 504 个交易日窗口、DIA 最差 5% 的压力日、条件组合损失上尾 20%、每月首个交易日开盘调仓、信号滞后 1 个交易日、手续费与滑点各单边 5 个基点。冻结股票池和等额风险预算也是关键设定（`config.yaml:2–53`；`strategy.py:122–141,181–204`）。
- 正式日志共报告 8 个规格。七个变体只在样本内计算（`codex_rerun_logs/rerun_20261128_162429.log:3–14`）。默认样本内 CAGR 约 9.31%，零利率口径夏普约 0.750。窗口改至 441 或 567 个交易日时，CAGR 分别约 9.81% 和 9.90%，年化换手约 91.94% 和 79.32%，默认约 90.58%。DIA 压力比例取 4% 或 6% 时，CAGR 分别约 9.65% 和 8.35%。组合尾部概率取 15% 或 25% 时，CAGR 分别约 9.73% 和 8.25%。两项成本同时升至各单边 10 个基点时，CAGR 约 9.12%，夏普约 0.736。
- 这组样本内结果对扩大两层尾部概率的变体较敏感。压力场景按名次取整，组合上尾由少数观测提供，少量观测进入或离开场景即可改变风险分配（`strategy.py:122–150,159–178`）。日志的小预算残差只反映已求解窗口的数值约束。样本外评估期较短，日志仅提供默认规格的样本外结果，无法由此判断变体在样本外是否稳健。本会话仅复用日志和读源码，未另做探测或选参。

## 建议

- 后续若要比较历史表现，先将股息应收与可用现金分开，按实际派付日释放现金，并明确分拆证券的入账、估值和处置规则。
- 保留首条信号前的成分公告与供应商快照，补充交易日历校验及停牌、退市的处置规则。后续样本外评估应事先固定配置与起止规则，保留可追溯记录。
- 入库索引引用本次审查文件 `REVIEW_OUT.md`。
