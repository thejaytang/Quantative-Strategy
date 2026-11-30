# REVIEW（Codex 自审）— 597_market_based_variance_of_market_portfoli

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话只负责审查，未编写此策略副本。
- 审查时间：2026-11-27 18:38:39 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器在审查副本中的正式复跑，本会话未再次运行。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/597_market_based_variance_of_market_portfoli_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-27 18:28:29 CET（Europe/Oslo）启动，退出码 0，耗时 3 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/597_market_based_variance_of_market_portfoli_self/codex_rerun_logs/rerun_20261127_182839.log`，重新计算的 SHA-256 为 `a772e03dce7b4c34c8e5ddb2234019b889cacae7cc7ba0010df6c950d819d4b4`，与 `backtest_results.md:8` 一致。结果正文逐字节一致，运行目录和日志路径的文字记录有差异，见主要问题。

## 数字核对

`backtest_results.md:15–33` 的整段日志摘录与复跑日志逐字节一致，包括六组样本内对照、策略与 SPY 基准的各期指标及末行 `RESULTS_JSON`。`backtest_results.md:9` 的全期成交 993 笔也一致。样本内 432 笔、样本外 561 笔，均为模拟中按标的累计的非零单侧成交（`strategy.py:232–236`、`strategy.py:271–272`、`strategy.py:326–330`）。以下为日志原文。

```text
IS: 2019-01-02 .. 2021-12-31
OOS: 2022-01-03 .. 2025-11-28
PARAM_COMBOS_TRIED: 7
STRATEGY IS {"cagr": 0.07997436051314111, "ann_vol": 0.11065069987882586, "sharpe": 0.7510272942183078, "sharpe_excess": 0.6821717913835619, "max_drawdown": -0.21686063649974407, "total_return": 0.26000691433338563, "turnover": 3.6801853132072493, "n_trades": 432}
BENCHMARK SPY IS {"cagr": 0.2657220677696439, "ann_vol": 0.21923419298190042, "sharpe": 1.1856970514780454, "sharpe_excess": 1.1508633395072045, "max_drawdown": -0.33722737548691006, "total_return": 1.0296500357579967, "turnover": 0.3327266353613154, "n_trades": 1}
STRATEGY OOS {"cagr": 0.07764301866142387, "ann_vol": 0.09750349036472583, "sharpe": 0.8157323469489222, "sharpe_excess": 0.4201543542687658, "max_drawdown": -0.10701560752382999, "total_return": 0.33788943223672585, "turnover": 2.6152782548913143, "n_trades": 561}
BENCHMARK SPY OOS {"cagr": 0.11296129089696949, "ann_vol": 0.1816240139363656, "sharpe": 0.6798796964329089, "sharpe_excess": 0.46746423413607885, "max_drawdown": -0.24492340105042953, "total_return": 0.5168416055869283, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.07865783424465533, "ann_vol": 0.10340478356379314, "sharpe": 0.7841947811595538, "sharpe_excess": 0.5415003868530271, "max_drawdown": -0.21686063649974407, "total_return": 0.6857499352318299, "turnover": 3.0791071634903724, "n_trades": 993}
BENCHMARK SPY FULL {"cagr": 0.17708978846583534, "ann_vol": 0.198867283339158, "sharpe": 0.9198093358279805, "sharpe_excess": 0.7934515900016106, "max_drawdown": -0.33722737548691006, "total_return": 2.0786576190187125, "turnover": 0.14492178536738537, "n_trades": 1}
```

## 主要问题

1. **中｜样本外仅为历史时间切分。** 六个对照在程序内仅使用样本内成交与指标，正式规格从配置读取，样本外延续样本内仓位且无重新拟合。论文于 2025-10-15 提交，样本外大部分早于论文公开。配置和日志也无法证明研究期间何时冻结参数，证据只支持历史切分及本次运行中的隔离（`config.yaml:6–18`、`strategy.py:276–286`、`strategy.py:315–338`、`README.md:25`、`README.md:31`）。[arXiv 论文记录](https://arxiv.org/abs/2510.13790)
2. **中｜基金存续与样本结束日的选择限制。** 研判以固定行业 ETF 池和全期完整行情为条件。代码遇到缺价或样本内拆股会中止，未定义退市清算或替换。结束日特意选在拆股前的月末，结果只覆盖该区间。发行人的拆股公告在区间结束前已经公开，结束日的选择不参与逐期权重或数量计算（`config.yaml:2–10`、`strategy.py:99–121`、`strategy.py:288–305`、`README.md:25–27`、`README.md:42`）。[State Street 拆股公告](https://investors.statestreet.com/investor-news-events/press-releases/news-details/2025/State-Street-Investment-Management-Announces-Share-Splits-for-Five-Select-Sector-SPDR-ETFs/default.aspx)
3. **中｜开盘成交和现金分派采用理想化假设。** 旧仓按总回报口径于除息日开盘立即再投资分派，未建模派息到账时间及税费。再平衡按同一组开盘价定量并模拟成交，允许零碎份额。固定滑点未体现开盘深度、部分成交及规模冲击。README 已披露这些假设的主要边界（`strategy.py:161–177`、`strategy.py:216–248`、`README.md:26–27`、`README.md:42`）。
4. **低｜首行开盘单位的说明缺少适用范围。** `opens.iloc[0]` 用了预热首日收盘价做基准归一化。正式入口要求暖机历史充足，且信号窗口跳过首行，策略及 SPY 基准都不会在该行成交。README 关于开盘单位的表述宜明确限定在实际模拟成交日（`strategy.py:170–177`、`strategy.py:194–200`、`strategy.py:299–305`、`strategy.py:321–328`、`README.md:35`）。
5. **低｜复跑和审查索引的文字口径不同。** 结果文档列原目录下的命令和日志，并预告 `REVIEW_codex_self.md`。本次复用编排器提供的审查副本日志，交付文件按本次要求为 `REVIEW_OUT.md`。差异不涉及日志内容、哈希、退出码或指标（`backtest_results.md:4–10`）。

## 数据与滞后

- 行情入口仅从本地缓存或通过 `yfinance` 的 Yahoo Finance 免费公开日线取得开盘、收盘、成交量及公司行动。只读检查的缓存标的与配置一致，抓取时间与日志一致，公司行动字段在所选区间没有拆股记录。无付费行情接口、CRSP、WRDS、PERMNO、加密货币数据抓取、经纪商接口或实盘下单代码（`strategy.py:24–27`、`strategy.py:124–158`、`strategy.py:288–308`、`config.yaml:2–4`、`README.md:24`）。[yfinance 项目说明](https://pypi.org/project/yfinance/)
- 费用和滑点均按买卖各自的成交金额计提，每侧费用 2 bps、滑点 3 bps。费用与滑点合并扣减现金，卖出净回款加入可用资金，资金不足时等比例缩减买入。成交合计按买卖双边金额计算换手率，SPY 的期初开盘买入采用同一摩擦参数（`config.yaml:15–17`、`strategy.py:86–88`、`strategy.py:216–236`、`strategy.py:271–272`、`strategy.py:325–328`、`README.md:26`）。
- 源论文的方差以一阶成交量权重定中心、以二阶成交量权重计偏差。代码保留该结构，但把论文从固定起点计量的成交收益、固定份额和全市场成交分别换成 ETF 日总回报、等权政策权重和 SPY 日成交。README 已说明这些替代及缺少实际日内 VWAP 与市场冲击约束。月末尾窗、取两项风险代理较大值进行缩放、行业等权和 BIL 配置均与 README 一致（`strategy.py:180–212`、`strategy.py:288–292`、`README.md:9–13`）。[Olkhov 论文第 3、5、8 节和附录 A](https://arxiv.org/pdf/2510.13790)
- 日线收盘价与成交量须在下一交易日开盘前可用。策略无宏观或基本面发布项，也未用 `Adj Close`。缓存是事后下载的单一快照，只有抓取时间，缺少逐日初发与修订时点，无法核实每个历史输入的当时版本（`strategy.py:130–148`、`strategy.py:161–177`、`strategy.py:187–205`、`README.md:33–35`）。

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 单独沿执行链复查，月末通过预先构造的交易日索引辨识，判断月份切换只读取相邻日期标签。回报和成交量窗口止于月末收盘行，目标写入后一交易日。随后开盘成交，收盘估值在成交之后。未发现同日收盘信号同日成交或未来收益标签回流。输入缺失时报错，策略没有用前值或后值填充缺失报价（`strategy.py:76–80`、`strategy.py:91–116`、`strategy.py:187–212`、`strategy.py:239–252`）。
- **发布与复权。** 实际成交行的开盘总回报单位仅依赖前序收盘累计因子、前收盘、当日开盘和当日生效的现金分派。信号假定已完成的日线在次日开盘前可得，分派假定在除息开盘时已知。未发现信号使用需另设发布日期滞后的序列。同一标的若因样本后拆股而将全部价格及分派同比换算，价格比率会抵消该比例。预热首行的归一化例外不进入成交，历史快照也无法排除供应商事后修订（`strategy.py:130–148`、`strategy.py:161–177`、`strategy.py:194–205`、`strategy.py:299–305`、`README.md:34–35`）。
- **标的与成分。** SEC 存档的 2018 年基金文件已列同系列 11 只基金，XLC 在预热前已上市，预热窗口可从当时已挂牌的基金中构造固定池。程序使用 ETF 自身的历史成交，并未以今天的 S&P 500 或行业成分重算历史。固定名单及全期完整性要求仍没有退市处理，故不能据此排除幸存者或标的选择偏差（`config.yaml:2–10`、`strategy.py:99–121`、`strategy.py:187–203`、`strategy.py:288–305`、`README.md:42`）。[SEC 基金文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312518194115/d802298d485bpos.htm)、[State Street XLC 上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** 用既有份额乘成交日开盘价估出各仓价值，再加现金得到开盘组合权益。每只 ETF 的目标金额减开盘仓值即为买卖差额，按扣除摩擦后的可用现金缩减买入，最后仍用该开盘价换算新份额（`strategy.py:216–230`）。调用仅传入开盘报价。成交日收盘价随后用于估值和计算日收益，`previous_value` 也仅用于收益计算（`strategy.py:239–252`）。正式路径的开盘报价构造不依赖该日收盘或更晚价格（`strategy.py:161–177`、`strategy.py:299–305`、`strategy.py:325–328`）。

## 参数敏感性

正式参数为 45 个交易日、12% 年化风险目标、成交量加权、月末决策、滞后一个交易日及每侧 5 bps 摩擦（`config.yaml:12–33`、`strategy.py:187–212`）。复用日志报告 7 组规格，其中 6 组是样本内单因素对照（`strategy.py:315–326`）。下列绩效数字均来自该日志，保留四位小数。

- 窗口缩至 35 日或延至 55 日，普通 Sharpe 分别为 0.8153 和 0.8075，正式规格为 0.7510。年化双边换手分别为 4.6468 和 3.0849，正式值为 3.6802。窗口选择明显影响换手及交易成本。
- 目标从 10% 调至 14% 时，年化波动从 0.0926 升至 0.1239，最大回撤从 -0.1827 加深至 -0.2337。风险目标改变权益敞口，月度调仓和两项风险代理使实际波动不必等于目标。
- 恒定成交量变体的年化波动为 0.1471、最大回撤为 -0.2792，波动和回撤幅度均比正式规格大。其 BIL 超额 Sharpe 为 0.7310，高于正式规格的 0.6822。成交量加权会显著改变风险暴露，这组对照无法支持它改善风险调整后收益。每侧摩擦提高到 15 bps 时，样本内超额 Sharpe 降至 0.6491。
- 样本外正式规格的普通 Sharpe 高于同期 SPY，扣除 BIL 后的超额 Sharpe 低于 SPY。六组对照未检验额外滞后、调仓频率或参数交互，且恒定成交量同时替换两项风险代理的权重，无法辨别哪一项起主导作用。本次未加跑探针，也未据样本外结果选参。

## 建议

- 入库研究记录注明历史样本外切分、正式日志哈希及审查文件名，并把开盘报价的无前视说明限定在模拟成交行。
- 后续研究可按当时公开的基金名单记录纳入及退出规则，并按公司行动生效时点处理拆股与清算。若要估计成交量权重的独立贡献，先在样本内设定同波动基准与分项对照，再固定后续评估规则。
