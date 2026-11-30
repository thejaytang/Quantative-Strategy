# REVIEW（Codex 自审）— 740_the_sherman_morrison_markowitz_portfolio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，本会话未编写或修改策略。
- 审查时间：2026-11-27 19:35:05 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式复跑，本会话未另行运行。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/740_the_sherman_morrison_markowitz_portfolio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 19:31:15 CET（Europe/Oslo），退出码 0，耗时 0 秒（编排器记录）。日志位于 `/workspace/codex_runs/quant_burn/review_runs/740_the_sherman_morrison_markowitz_portfolio_self/codex_rerun_logs/rerun_20261127_193126.log`。重算 SHA-256 为 `e88fbb5e0b3c87ba5ed12e28fb08619510fd45515de833dd1a54732684adaa53`，哈希及指标均与 `backtest_results.md` 一致。

## 数字核对

`backtest_results.md:15–31` 的日志正文与复跑日志逐字节一致。策略及 SPY 在样本内、样本外和全样本的六组指标与末行 `RESULTS_JSON` 对应字段逐项一致，样本内默认行也与正式样本内行一致。按非零标的成交额计数，策略样本内 699 笔、样本外 639 笔，合计 1338 笔，与 `backtest_results.md:9` 一致。SPY 仅首日建仓，样本外零笔成交与持有路径相符（`strategy.py:180–184`、`strategy.py:270–286`）。

结果文件登记的是原目录的归档命令和路径（`backtest_results.md:5–7`）。副本内两份 `logs/` 日志的 SHA-256 均与正式复跑日志及 `backtest_results.md:8` 一致。

```text
PARAM_COMBOS_TRIED: 5
STRATEGY IS: {"cagr": 0.12586919901790927, "ann_vol": 0.12616035288256858, "sharpe": 1.003133169721792, "sharpe_excess": 0.9990104102436067, "max_drawdown": -0.16109194845928698, "total_return": 1.9912643343225698, "turnover": 7.015222185340659, "n_trades": 699}
BENCHMARK SPY IS: {"cagr": 0.11812884701187731, "ann_vol": 0.19933301786672325, "sharpe": 0.6597006590186227, "sharpe_excess": 0.6555850343665559, "max_drawdown": -0.4084127047614994, "total_return": 1.8064982536574266, "turnover": 0.1081468711758333, "n_trades": 1}
STRATEGY OOS: {"cagr": 0.08989825022743281, "ann_vol": 0.17627176059868513, "sharpe": 0.5769596552830958, "sharpe_excess": 0.4390092847806605, "max_drawdown": -0.3221812135266744, "total_return": 0.98767720846014, "turnover": 8.640569863561696, "n_trades": 639}
BENCHMARK SPY OOS: {"cagr": 0.14249796920326396, "ann_vol": 0.19456235969308922, "sharpe": 0.7824068872843446, "sharpe_excess": 0.6574714726221601, "max_drawdown": -0.33722737548690984, "total_return": 1.8953133239048023, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL: {"cagr": 0.10905628209984619, "ann_vol": 0.1514395010912395, "sharpe": 0.759638081310839, "sharpe_excess": 0.6833994558969566, "max_drawdown": -0.32218121352667484, "total_return": 4.945667941812639, "turnover": 7.76834987679285, "n_trades": 1338}
BENCHMARK SPY FULL: {"cagr": 0.12935531656680288, "ann_vol": 0.19711525832726137, "sharpe": 0.715846057700553, "sharpe_excess": 0.6564628800554595, "max_drawdown": -0.4084127047614994, "total_return": 7.125691787329888, "turnover": 0.05803549837984234, "n_trades": 1}
```

## 主要问题

1. **严重度 中**。历史快照将除息日分派计入开盘持仓价值，隐含即时再投资，现金到账等待和分派修订均未建模（`strategy.py:38–42`、`strategy.py:84–96`、`strategy.py:175–186`、`README.md:28`）。快照中 2016-09-19 的 XLF 事件归入 `Stock Splits`。发行方披露的是 XLRE 份额实物分派，代码沿用供应商调整后的 XLF 价格比例，没有跟踪应收及收到的 XLRE 份额。该日并非策略换月成交日，差异属于收益和持仓建模，影响幅度没有重算。[发行方提交的招募说明书补充文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R3.htm)
2. **严重度 中**。论文式 (1) 的缩放因子实现相符。论文第 2.3 节离散解还使用跨状态的共同波动标定。本实现取无约束方向后截断、归一化并配置 BIL，且用日度标签估计后按月持有。截断会改变风险结构，因子仍取自截断前的方向。README 将这套规则披露为近似，结果应归于该规则。README 对 PyPortfolioOpt 和 LEAN 作为研究参考的描述与其优化源码相符，策略运行路径使用 NumPy 直接求解（`strategy.py:111–129`、`strategy.py:132–149`、`README.md:9–20`）。[论文式 (1) 和第 2.3 节](https://arxiv.org/html/2601.18124v1) · [PyPortfolioOpt 源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html) · [LEAN 优化器源码](https://raw.githubusercontent.com/QuantConnect/Lean/master/Algorithm.Framework/Portfolio/MaximumSharpeRatioPortfolioOptimizer.cs)
3. **严重度 低**。数据校验检查日期排序、两端覆盖和已有行的有限值。全市场整日漏档可通过这些检查，并使程序从下一条记录推定月末和执行滞后。该缺口处理风险由代码可见，未据此判定正式快照发生漏档（`strategy.py:60–69`、`strategy.py:132–139`）。
4. **严重度 低**。配置里的策略标识在 `740_` 后多一个空格，末行 JSON 原样传出，与目录名和结果文档标题不同。按标识精确关联的下游可能受影响（`config.yaml:1`、`strategy.py:296–303`、`backtest_results.md:1`、`backtest_results.md:31`）。
5. **严重度 低**。README 提到修改成交日收盘的检查。随附代码和正式日志展示的是样本内前缀断言及时间顺序提示，未附该扰动检查的记录。本次成交数量结论来自对输入依赖和调用顺序的静态核对（`README.md:33`、`strategy.py:270–289`、`codex_rerun_logs/rerun_20261127_193126.log:9`）。

## 数据与滞后

- 正式配置只请求九只行业 ETF、SPY 与 BIL。唯一行情接口是 yfinance 的 Yahoo Finance 免费公开日线与公司行动，已有快照时直接读取。缓存获取时间与日志一致。代码与配置无 CRSP、WRDS、PERMNO、付费数据、加密资产抓取、券商接口或实盘下单路径。论文和开源链接仅用于说明（`config.yaml:2–4`、`strategy.py:1–9`、`strategy.py:23`、`strategy.py:31–58`、`strategy.py:216–243`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance#readme)
- 行情用于月末收盘状态和滞后一日的开盘成交，BIL 超额收益与行业标签同步结束。输入没有财报、宏观数据或指数成分公告，因而没有相应的低频发布滞后。公司行动只记录除息日及事后整理的数值，没有逐事件公告时间或付款日期。拆分调整在价格和每份分派共同同比例缩放时会在收益比例中抵消。供应商事后修订及特殊行动的调整口径仍影响逐时点可用性（`strategy.py:27`、`strategy.py:84–108`、`README.md:28`、`README.md:34–35`）。
- 佣金 2 bps、滑点 3 bps 分列披露，执行按买卖各自名义金额合计扣 5 bps，现金不足时缩减买入。SPY 初次建仓也用同一摩擦。固定摩擦没有随流动性或交易规模变化，开盘按小数份额成交和零息余额是披露过的假设（`config.yaml:19–22`、`strategy.py:153–167`、`strategy.py:229–232`、`strategy.py:270–274`、`README.md:27`、`README.md:43`）。
- 数据从 2007-06-01 预热。正式评估始于 2008-10-01，样本内末日为 2017-12-29，样本外从 2018-01-02 到 2025-12-31，沿用既有仓位。样本内对照只取切分日前数据。全路径的样本内前缀有逐日完全相等断言，样本外按相同参数滚动更新。两段都是历史回放，留出段在论文发表前就结束了。代码可证明运行时没有从这些变体按样本外表现挑参数，参数在研究过程中何时冻结仍缺少记录（`config.yaml:6–16`、`strategy.py:141–149`、`strategy.py:256–281`、`README.md:26`、`README.md:36–37`）。[论文初版时间](https://arxiv.org/abs/2601.18124)

## 第二遍：滞后与幸存者偏差

- **信号和标签。** 月末交易日 `t` 的 SPY 状态只用截至当日收盘的数据，`fill_row = signal_row + lag` 在正式设置下将成交安排到下一交易日开盘。训练收益在第 `d` 行止于 `d` 日开盘，与 `d−1` 日开盘起算，历史状态取 `d−lag−1` 日收盘。切片截在信号行，最后一个训练标签至多用到信号日开盘。同一收盘产生信号并成交、或借用尚未结束的标签，两种情形在正式路径均未发现（`config.yaml:20`、`strategy.py:100–108`、`strategy.py:132–149`、`strategy.py:238`）。
- **日期和发布时点。** 没有前向或后向填充报价，现有日期的缺失字段会触发校验，资本利得整列缺失是显式填零的例外。日期跨月用于安排调仓，不读取下一行价格决定信号。开盘估值中的分派取自同日除息记录，历史快照不能复原每项分派的公布时刻，现金到账时间也没有模拟。第二遍未发现延迟发布的低频字段进入信号（`strategy.py:46–69`、`strategy.py:84–108`、`strategy.py:132–139`、`strategy.py:175–186`）。
- **固定基金池。** 九只首发行行业基金在预热前已存在，2006 年的交易所文件已列出这些代码。SPY 于 1993 年成立，BIL 于 2007-05-25 成立，均早于缓存首日。固定选择首批产品在当时可定义，无需依据未来成分名单或基金存续筛选。代码固定排除之后成立的 XLRE、XLC。基金成分变动由历史 ETF 行情体现，执行路径没有下载或回填今日指数成分。配置中的基金在样本期间继续存续，代码没有处理退市清算或替换，完整行情要求也限制了对退市基金的适用性。结论限于这组固定早期产品（`config.yaml:2–10`、`strategy.py:53–69`、`strategy.py:216–242`、`README.md:25`、`README.md:29`）。[2006 年交易所文件](https://www.sec.gov/files/rules/sro/phlx/2006/34-54874.pdf) · [发行方行业基金成立日期](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf) · [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 在成交日 `d`，旧仓只按 `(Open[d] + Distribution[d]) / Close[d−1]` 推至开盘估值。买卖名义金额以「目标权重 × 开盘组合净值 − 该标的开盘持仓价值」为起点，再按卖出净额、买入费用及可用现金缩减买入。模拟以名义金额记仓，隐含份额由成交金额除以该日开盘价得到，BIL 目标余量也用同一开盘净值。成交、现金及成交额确定后，代码才用 `Close[d] / Open[d]` 盯市。成交日收盘或之后的价格没有进入成交名义金额、隐含份额或剩余配置的计算（`strategy.py:84–97`、`strategy.py:147–149`、`strategy.py:153–167`、`strategy.py:175–189`）。

## 参数敏感性

- 默认使用 189 日回看、63 日 SPY 趋势窗口、63 个合并窗口等效先验观测和 10% 协方差对角收缩。其余关键设定包括按月调仓、延迟 1 日、二阶矩缩放及每边 2 bps 佣金与 3 bps 滑点（`config.yaml:12–26`、`strategy.py:111–129`、`strategy.py:132–149`）。正式日志包含默认与四个仅用样本内数据的对照。本会话未做额外探针或重选参数。
- **回看窗口较敏感。** 样本内默认 189 日的 CAGR 为 12.59%、`sharpe` 为 1.003。缩到 168 日时为 9.48% 和 0.721，延到 210 日时为 11.69% 和 0.929。三点内向两侧变动均降低该口径夏普，缩短一侧降幅尤为明显。不能据此推断窗口范围之外的表现（`codex_rerun_logs/rerun_20261127_193126.log:4–6`）。
- **缩放和费用。** 取消二阶矩缩放后，样本内 CAGR 为 12.97%、`sharpe` 为 0.994。缩放带来的样本内夏普增益很小，CAGR 较低。摩擦翻倍后，样本内 CAGR 为 12.19%、`sharpe` 为 0.976，降幅小于缩短回看窗口的降幅。趋势窗口、先验强度、对角收缩和执行滞后未逐个扰动。状态样本少时估计更受合并窗口影响，截断也可能集中行业暴露。五组对照不足以确定这些参数的稳定区间（`codex_rerun_logs/rerun_20261127_193126.log:4–8`、`strategy.py:111–129`、`strategy.py:256–268`）。
- **留出段表现。** 样本外策略 CAGR 为 8.99%，SPY 为 14.25%。`sharpe` 分别为 0.577 和 0.782，`sharpe_excess` 分别为 0.439 和 0.657。策略的年化波动和最大回撤幅度低于 SPY，收益与两种夏普均落后。留出段只用于评价默认配置（`codex_rerun_logs/rerun_20261127_193126.log:13–14`）。

## 建议

1. 保留基金池的历史定义和覆盖范围，将正式策略标识与目录名统一，并记录研究阶段冻结参数的时间。
2. 留存成交日收盘扰动的最小回归检查，覆盖买卖名义金额、BIL 余量与现金余额。用交易所日历校验整日漏档及月末边界。
3. 补充 XLF 实物分派等特殊公司行动的估值口径。后续若评估执行误差，核对公告、除息及付款时间，并明确现金或实物何时进入持仓。
