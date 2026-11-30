# REVIEW（Codex 自审）— 877_asset_and_factor_risk_budgeting_a_balanc

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 05:16:48 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/877_asset_and_factor_risk_budgeting_a_balanc_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。由编排器于 2026-11-28 05:12:29 CET（Europe/Oslo）开始，耗时 1 秒，退出码 0，状态为已回测。本会话复用该官方复跑日志，未另跑回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/877_asset_and_factor_risk_budgeting_a_balanc_self/codex_rerun_logs/rerun_20261128_051253.log`，重新计算的 SHA-256 为 `84b11cef91a947b77e90a32cb6db1cf550ceab1159236e677d2ce4aa83bef30d`，与 `backtest_results.md:8` 一致。结果文件头记载原目录的命令和日志路径。审查副本中的 `logs/run_20261128_051229.log`、复跑日志和结果文件内嵌的完整日志逐字节一致。（`backtest_results.md:5–10,14–29`）

## 数字核对

正式策略、同池等权基准及样本内敏感性结果逐行一致，分段指标也与日志末行的 `RESULTS_JSON` 一致。三个区间的策略成交笔数分别为 IS 1344、OOS 336、全样本 1680，与结果文件汇总一致。模拟器按每只 ETF 的非零成交计数，并在任一分段无成交时退出。两段均有模拟交易。（`backtest_results.md:9,18–28`，`strategy.py:194–210,252–253,340–348`）

```text
ROBUSTNESS_IS factor_importance=0.6: {"cagr": 0.10616085649213725, "ann_vol": 0.17305189187253395, "sharpe": 0.670143942986074, "sharpe_excess": 0.5900662756203334, "max_drawdown": -0.37706003756271245, "total_return": 1.2379519641428445, "turnover": 2.181924263054929, "n_trades": 1344}
ROBUSTNESS_IS factor_importance=0.8: {"cagr": 0.10365428367596397, "ann_vol": 0.17562467820556663, "sharpe": 0.6499870985875248, "sharpe_excess": 0.571083224715865, "max_drawdown": -0.3861597699384369, "total_return": 1.19778161714183, "turnover": 3.031034545847341, "n_trades": 1344}
ROBUSTNESS_IS friction_x2.0: {"cagr": 0.10352615141359744, "ann_vol": 0.17407583545843328, "sharpe": 0.6535321519065185, "sharpe_excess": 0.573927576500855, "max_drawdown": -0.38146057200946204, "total_return": 1.1957452253136176, "turnover": 2.56130323708774, "n_trades": 1344}
PARAM_COMBOS_TRIED: 4
IS: {"cagr": 0.1049406285408192, "ann_vol": 0.17408446768825162, "sharpe": 0.6608693273678491, "sharpe_excess": 0.5812668420085207, "max_drawdown": -0.38136936117047293, "total_return": 1.2183170790051792, "turnover": 2.5616168172885714, "n_trades": 1344}
BENCHMARK_EQUAL_WEIGHT_IS: {"cagr": 0.12113074789207534, "ann_vol": 0.1775795509655434, "sharpe": 0.7332302070516258, "sharpe_excess": 0.6551965119387368, "max_drawdown": -0.3599053340662903, "total_return": 1.4915058667475285, "turnover": 0.3766550976842875, "n_trades": 1344}
OOS: {"cagr": 0.17838287986184764, "ann_vol": 0.126523886333583, "sharpe": 1.3609574497323589, "sharpe_excess": 0.9984749512448301, "max_drawdown": -0.13269590269471776, "total_return": 0.38677844656347604, "turnover": 3.799765686495634, "n_trades": 336}
BENCHMARK_EQUAL_WEIGHT_OOS: {"cagr": 0.16438705083310334, "ann_vol": 0.13699645813421055, "sharpe": 1.179498914155271, "sharpe_excess": 0.8446009143795186, "max_drawdown": -0.15655436420805835, "total_return": 0.3541605316961731, "turnover": 0.2736216944022002, "n_trades": 336}
FULL: {"cagr": 0.11923052363510167, "ann_vol": 0.16566561340172756, "sharpe": 0.76333407720941, "sharpe_excess": 0.6411517418385096, "max_drawdown": -0.38136936117047293, "total_return": 2.0763143128080173, "turnover": 2.8088525898987324, "n_trades": 1680}
BENCHMARK_EQUAL_WEIGHT_FULL: {"cagr": 0.1296378938710141, "ann_vol": 0.17022751804960753, "sharpe": 0.8017082266746186, "sharpe_excess": 0.6827720512207835, "max_drawdown": -0.3599053340662903, "total_return": 2.3738989092389757, "turnover": 0.3560812041092645, "n_trades": 1680}
```

## 主要问题

1. **中｜分派提前变成可用资金。** `strategy.py:213–226` 在除息日收盘把应收分派加进现金，下一次调仓即可使用。缓存中 SPY 于 2023-12-15 除息，发行人文件显示该笔分派在 2024-01-31 派付，晚于 2024-01-03 的首笔 OOS 调仓。正式回测因此在支付前已把该笔款项用于开盘预算。README 已披露这种偏差，日志未量化其影响。（`README.md:27,50`，`data_cache/yahoo_9ee7ebed54b8998d.csv:2511,2521–2522`）[SPY 发行人提交的招募说明书](https://www.sec.gov/Archives/edgar/data/884394/000119312524016958/d109104d497.htm)
2. **中｜XLF 实物分派藏在价格调整中。** Yahoo 缓存把 2016-09-19 事件记入 `Stock Splits`，当日 XLF 的现金分派字段为零。基金申报文件显示，实际事件是向 XLF 持有人分派 XLRE 份额。程序继承供应商对价格的调整，只对拆股字段做有效性检查，账本没有记录收到或处置 XLRE 的份额。README 对拆股与显式分派的说明漏掉了这一例外。（`strategy.py:87–108,213–226`，`README.md:27,40`，`data_cache/yahoo_9ee7ebed54b8998d.csv:687–688`）[基金申报文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) [OCC 事件通知](https://www.miaxglobal.com/sites/default/files/alert-files/XLF_Distribution_39575.pdf)
3. **中｜固定存续池与回顾性切分。** 资产和因子代理使用事后固定名单，缺少当时的选入规则、已清盘产品记录及退出处理。同池等权基准继承同一选池偏差。IS 和 OOS 的代码切分清楚，但 OOS 是回顾性留出期。正式策略在 IS 和全样本的 CAGR、Sharpe 均低于等权，OOS 则高于等权。这一阶段差异不足以说明优势能持续。（`config.yaml:3–13`，`strategy.py:87–104,305–344`，`README.md:48–49`，`backtest_results.md:22–28`）
4. **低｜开盘成交偏理想化。** 每边 2 bps 成本与 3 bps 滑点均有披露并在开盘成交名义额上扣除。模型假设各 ETF 可在记录的开盘价完成所算数量，允许碎股，省略价差变化、冲击、部分成交、税负及结算约束。日志中的双倍摩擦试验只覆盖固定费率上调。（`config.yaml:19–27`，`strategy.py:187–210,279–288,334–337`，`README.md:26,50`）
5. **低｜缺少整日行情的检查。** 程序检查日期排序、唯一性、首尾范围及已有日期的字段完整性。若数据源漏掉全体标的的同一交易日，程序仍会把下一条报价作为相邻交易日，并用它安排调仓和计算收益。代码未用交易所日历对账，本审查未发现单个 ETF 的有效字段缺值。（`strategy.py:78–117,304–310`）

论文来源核对表明，代码实现式（6）的双对数目标，使用半方差、等分预算和第 6.1 节的重要性。收益去均值的 OLS 对应 README 所述的含截距回归，因子方向由当期等权暴露决定。README 已披露与原论文 Barra 单时点示例及跨资产周频预期损失回测的差异。两份教程仅作方法参考，代码没有调用它们的模型或数据。（`strategy.py:19–30,120–169,316–320`，`README.md:7–20,53`）[论文第 5.1、6.1、6.2 节](https://arxiv.org/html/2312.11132) [Riskfolio-Lib 教程 46](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/examples/Tutorial%2046%20-%20Risk%20Parity%20with%20Risk%20Factors.ipynb) [skfolio 方差风险预算教程](https://skfolio.org/auto_examples/risk_budgeting/plot_1_risk_parity_variance.html)

## 数据与滞后

- 唯一行情和公司行动来源为 `yfinance` 访问的 Yahoo Finance 免费公开日线，所需字段由副本内 CSV 提供。下载入口没有付费接口或密钥参数。缓存下载时间与日志一致。所用数据均为美国 ETF，没有 CRSP、WRDS、PERMNO、加密资产数据抓取、券商接口或下单代码。BIL 仅在绩效阶段扣除以计算超额 Sharpe，闲置现金按零收益处理。（`config.yaml:3–7`，`strategy.py:33–74,213–240,265–271,298–320,340–348`，`data_cache/yahoo_9ee7ebed54b8998d.csv:1–3`）[yfinance 项目说明](https://github.com/ranaroussi/yfinance#readme)
- 价格预热实际从 2014-01-02 开始。IS 为 2016-01-04 至 2023-12-29，OOS 为 2024-01-02 至 2025-12-31。单次连续模拟把 IS 期末持仓和现金带入 OOS，OOS 继续按当时窗口滚动估计。替代规格按 IS 的数据和成交日截断，BIL 的绩效输入也按该段日期对齐。代码没有用 OOS 指标选择正式规格，日志无法追溯配置在研究阶段的全部选择。（`strategy.py:235–262,304–345`，`config.yaml:9–27`，`backtest_results.md:28`）
- 每月首个交易日收盘形成信号，下一交易日开盘成交。因子来自同日 ETF 收盘总回报，分派按除息日归属，输入没有宏观、财报或成分公告等需要另设发布时间的字段。Yahoo 缓存是事后取得的单一快照，缺少逐日发布和修订记录，无法复原每个信号时点所见版本。分派的支付时点另有上述现金偏差。（`strategy.py:45–48,66–74,87–117,172–181,217–226,316–320`）

## 第二遍：滞后与幸存者偏差

- **滞后。** 单独沿数据、目标和成交调用链复查。收益的 `shift(1)` 只读上一收盘，目标窗口止于信号日，代码强制信号早于成交。缺失或无效行情会中止，执行路径没有前填、后填或未来收益标签。每窗去均值、回归、协方差和因子定向均在该窗内完成。成交价取下一开盘，当日收盘在随后估值时使用。对普通拆股，若每只 ETF 的早期价格和分派按同一倍率调整，该倍率由单位收益和经济成交额抵消。发布滞后的剩余风险是事后行情修订，以及上文已定位的现金提前入账和实物分派近似。（`strategy.py:78–117,120–138,172–181,213–232,279–296,316–341`）
- **幸存者偏差。** 核对发行人所列成立日以及缓存的实际覆盖，名单内 ETF 均在 2014 年预热前成立，所用行情字段从 2014-01-02 到样本终点齐备，未发现成立前回填或样本期内退市被跨越填补。实现用 ETF 自身历史报价，没有读入当今指数成分来重建过去。固定池可在起点用当时已存在的标的实施，但没有当时的名单来源或选入标准，也不接受历史清盘退出。完整历史的要求会排斥无法覆盖全期的标的，事后选池风险仍在。（`config.yaml:3–13`，`strategy.py:78–104,265–271,299–320`，`README.md:48`，`data_cache/yahoo_9ee7ebed54b8998d.csv:2–5,3022`）[iShares 产品清单](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) [State Street 行业 ETF 资料](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf) [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:222–224` 只向成交函数传入开盘前持仓、模拟现金、成交日的 `opens[day]`、已滞后的权重和摩擦率。函数以开盘价计算持仓市值，并在同一估值口径下求解扣减摩擦后的目标总额。目标名义额与开盘持仓市值的差决定买卖额，最终以同一开盘价换成份额。成交日的分派在成交后拨入，当日收盘价也在成交后用于净值。改变成交日收盘或之后的价格不会改变当笔成交的目标剩余金额、名义额或份额。较早除息款在派付前进入模拟现金的偏差仍存在。（`strategy.py:172–181,187–210,217–230`）

## 参数敏感性

- 主参数为 252 个交易日回看、资产与因子重要性 0.30 和 0.70、每月首个交易日信号、1 个交易日的开盘成交延迟，以及单边 2 bps 成本和 3 bps 滑点。固定 ETF 池、风格相对 SPY 的代理构造与各侧等分预算也是关键规格。（`config.yaml:3–27`，`strategy.py:120–138,279–296,316–320`）
- 官方日志共记录四组规格。IS 内因子重要性从 0.60 经 0.70 到 0.80，CAGR 约为 10.62%、10.49%、10.37%，Sharpe 约为 0.670、0.661、0.650，年化双边换手约为 2.182、2.562、3.031。这个范围内收益和 Sharpe 变动较小，换手对因子重要性更敏感。双倍成本与滑点下，IS 的 CAGR 约为 10.35%，Sharpe 约为 0.654。（`codex_rerun_logs/rerun_20261128_051253.log:3–9`）
- 日志未覆盖不同回看长度、调仓频率、成交延迟或替代资产池，也未报告资产与因子风险贡献偏离。短窗协方差、重叠的 ETF 和随窗口翻转的因子方向均可能改变配置。因子回归失秩、等权暴露近零或协方差非正定时，程序会中止。OOS 只报告正式规格，无法从这份日志判断 OOS 对参数的稳定性。本审查据官方复跑日志和代码判断，未另做参数探针或重新择值。（`strategy.py:120–169,172–184,322–346`）

## 建议

- 除息时单独确认应收，实际派付后才纳入开盘可用现金。给 XLF 这类实物分派建立有依据的持仓和处置记录，并在行情校验中加入交易所日历。
- 留存样本起点可获得的 ETF 名单、筛选依据以及清盘和替换规则。保留回顾性 OOS 的标注，用前瞻留出期继续观察与同池基准的差异。
- 如需进一步研究，在 IS 内预先指定少量变动，优先检查回看长度和调仓频率，并同时记录换手、资产与因子风险贡献及求解失败情况。
