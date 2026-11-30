# REVIEW（Codex 自审）— 612_bayesian_confidence_recalibration_and_re

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话仅审查编排器提供的副本。
- 审查时间：2026-11-27 18:38:43 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/612_bayesian_confidence_recalibration_and_re_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录为 2026-11-27 18:28:44 CET（Europe/Oslo）开始，退出码 0，耗时 23 秒。本会话复用该次官方复跑。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/612_bayesian_confidence_recalibration_and_re_self/codex_rerun_logs/rerun_20261127_182913.log`。实算 SHA-256 为 `d59ac98f0d1430de7cda90ab2ce42fb2cae574e412b8e39cdc9c20e73625e6bd`，与给定值和 `backtest_results.md:8` 一致，报告内的日志块亦逐字节相同。报告所列工作目录和日志路径指向原目录（`backtest_results.md:5`、`backtest_results.md:7`），上述复跑路径采用编排器记录的副本位置。

## 数字核对

样本内 326 笔、样本外 203 笔，全期合计 529 笔，与报告摘要一致。`n_trades` 统计金额变化超过容差的单标的模拟成交，程序要求两段均有成交（`strategy.py:179–186`、`strategy.py:269–270`、`strategy.py:341–342`）。四组主指标与 `RESULTS_JSON` 对应字段完全一致。以下为复跑日志原文（`codex_rerun_logs/rerun_20261127_182913.log:1–13`、`backtest_results.md:15–27`）。

```text
DATA_FETCHED_AT: 2026-11-27T17:20:35+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, split/dividend-adjusted total-return open and close
ROBUSTNESS (IS only; default parameters fixed before performance runs)
  confidence_z=0.5 {"cagr": 0.060639344860357935, "ann_vol": 0.08621568077717023, "sharpe": 0.7261213136361498, "sharpe_excess": 0.6726512370977005, "max_drawdown": -0.1326834157982697, "total_return": 0.6970856597302943, "turnover": 3.2845376621251603, "n_trades": 403}
  confidence_z=0.85 {"cagr": 0.030878794389045394, "ann_vol": 0.057360976057370186, "sharpe": 0.5589889336426996, "sharpe_excess": 0.47901046152885357, "max_drawdown": -0.09867288464398383, "total_return": 0.3141919733095515, "turnover": 2.5943589601015766, "n_trades": 219}
  protocol=inherited {"cagr": 0.044559283030822794, "ann_vol": 0.07570549359963293, "sharpe": 0.6138424831379434, "sharpe_excess": 0.553108733555858, "max_drawdown": -0.10496968727699496, "total_return": 0.4794398472679944, "turnover": 3.4081706898078394, "n_trades": 355}
  frictions=2x {"cagr": 0.03774511869068342, "ann_vol": 0.07132717470069866, "sharpe": 0.5552349998577469, "sharpe_excess": 0.49080664175807825, "max_drawdown": -0.09890776423525582, "total_return": 0.394957207663877, "turnover": 3.1443082440769987, "n_trades": 326}
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.03937864242786615, "ann_vol": 0.07132541123708812, "sharpe": 0.5773019691189246, "sharpe_excess": 0.5128996035643786, "max_drawdown": -0.09890328240576396, "total_return": 0.4148091050551279, "turnover": 3.1447504659990733, "n_trades": 326}
OOS: {"cagr": 0.0641956646533195, "ann_vol": 0.08150004766212539, "sharpe": 0.804319591884193, "sharpe_excess": 0.4689967104873281, "max_drawdown": -0.13061718270706657, "total_return": 0.527955394146054, "turnover": 2.9276582738891808, "n_trades": 203}
FULL: {"cagr": 0.05001041423786545, "ann_vol": 0.07587514359647751, "sharpe": 0.6812447581967368, "sharpe_excess": 0.49146779951328856, "max_drawdown": -0.13061718270706657, "total_return": 1.161765203755936, "turnover": 3.0511188925620765, "n_trades": 529}
BENCHMARK: {"cagr": 0.1393506633744086, "ann_vol": 0.1696881950433651, "sharpe": 0.8540673259086992, "sharpe_excess": 0.7687401781477957, "max_drawdown": -0.3371725882604554, "total_return": 6.853299710115732, "turnover": 0.06326904369970252, "n_trades": 1}
RESULTS_JSON: {"strategy": "612_bayesian_confidence_recalibration_and_re", "data_range": ["2011-01-03", "2026-10-30"], "is": {"cagr": 0.03937864242786615, "ann_vol": 0.07132541123708812, "sharpe": 0.5773019691189246, "sharpe_excess": 0.5128996035643786, "max_drawdown": -0.09890328240576396, "total_return": 0.4148091050551279, "turnover": 3.1447504659990733, "n_trades": 326}, "oos": {"cagr": 0.0641956646533195, "ann_vol": 0.08150004766212539, "sharpe": 0.804319591884193, "sharpe_excess": 0.4689967104873281, "max_drawdown": -0.13061718270706657, "total_return": 0.527955394146054, "turnover": 2.9276582738891808, "n_trades": 203}, "full": {"cagr": 0.05001041423786545, "ann_vol": 0.07587514359647751, "sharpe": 0.6812447581967368, "sharpe_excess": 0.49146779951328856, "max_drawdown": -0.13061718270706657, "total_return": 1.161765203755936, "turnover": 3.0511188925620765, "n_trades": 529}, "benchmark": {"cagr": 0.1393506633744086, "ann_vol": 0.1696881950433651, "sharpe": 0.8540673259086992, "sharpe_excess": 0.7687401781477957, "max_drawdown": -0.3371725882604554, "total_return": 6.853299710115732, "turnover": 0.06326904369970252, "n_trades": 1}}
```

## 主要问题

1. **中｜基金存续与行业覆盖偏差**。研究池固定为九只全期存续的早期 SPDR 行业 ETF，缺少历史基金纳入、退市和替换规则。结果适用于该固定组合，外推至全行业或历史上所有候选基金时证据不足。README 已披露该限制（`config.yaml:2–4`、`strategy.py:41–50`、`strategy.py:274–280`、`README.md:47`）。
2. **中｜OOS 属于历史切分**。IS 为 2011-01-03 至 2019-12-31，OOS 为 2020-01-02 至 2026-10-30，后段承接前段仓位和模型状态。代码把变体试验截在 IS，按固定配置跑完整路径后切分指标，未见 OOS 表现反馈进选参。论文发表于 2026 年，OOS 多数日期早于论文发布。日志中的参数预先固定声明为脚本打印文字，单凭本次材料无法追溯研究设计和默认值的定稿时点（`config.yaml:5–9`、`strategy.py:313–338`、`README.md:31`、`README.md:38–43`）。[论文发布日期](https://arxiv.org/abs/2609.03741)
3. **中｜开盘成交与现金流假设**。每笔买卖按金额计 2 个基点成本、3 个基点滑点，适用于 BIL 和 SPY。策略以开盘估值并预扣费用，SPY 在首日开盘买入后持有至末日收盘。固定摩擦未模拟盘口深度、规模冲击、最低费用和税收，分数份额及复权总回报也省略了实际分红到账时点。这些假设与 README 一致（`config.yaml:10–13`、`strategy.py:167–186`、`strategy.py:206–208`、`strategy.py:243–249`、`README.md:32–34`、`README.md:47`）。
4. **低｜整日缺行可能绕过数据校验**。校验覆盖日期首尾、唯一性、顺序和各单元格，但未按交易所日历校验日期集合。如果供应商省略了所有标的的同一交易日，月初成交日或信号间隔可能偏移。本次缓存日期与按 NYSE 节假日及临时休市重建的交易日历一致（`strategy.py:41–50`、`strategy.py:189–200`）。[NYSE 交易日历](https://www.nyse.com/trade/hours-calendars)、[NYSE Juneteenth 规则](https://www.nyse.com/publicdocs/nyse/markets/nyse/rule-filings/sec-approvals/2021/%28SR-NYSE-2021-56%29%2034-93183.pdf)、[Cboe 特殊休市日期](https://datashop.cboe.com/faqs)

源码与 README 对开盘成交、费用、模型和样本切分的描述一致。论文的高斯自然坐标不变性用于构造两种置信集，代码将其应用于离散多资产均值方差目标，使用分期固定的协方差和经验先验。README 已说明对连续时间对冲、动态福利和内生研究机制的省略。复跑日志未包含 README 所述的收盘价扰动、复权缩放和 IS 前缀测试，本会话对此采取静态代码审查（`strategy.py:92–164`、`README.md:9–15`、`README.md:40–43`）。[论文第 2–5 节及电子附录](https://arxiv.org/pdf/2609.03741)

## 数据与滞后

行情路径为本地日线缓存及其缺失时的公开 Yahoo Finance 日线接口。代码未接入付费接口、CRSP、WRDS、PERMNO、加密资产数据或券商与真实下单接口。副本缓存的抓取时间与日志一致，配置内基金的开盘、收盘报价均为有限正值（`strategy.py:28–32`、`strategy.py:41–74`、`strategy.py:274–288`、`strategy.py:305–312`、`config.yaml:2–4`、`README.md:30`）。[yfinance 公开接口说明](https://github.com/ranaroussi/yfinance)

模型输入仅含成交日前已收盘的行业 ETF 和 BIL 日收益，没有财报、宏观数据、第三方研究信号或其他需要额外发布日期映射的输入。代码假设上一收盘行情在次日开盘前已发布。本次缓存为事后快照，无法还原逐日报价的发布时间或修订轨迹。yfinance 用同日复权收盘与原始收盘之比缩放开盘价，该比例反映拆分与分红因子。后续事件对两端造成的共同缩放在相邻报价比值中抵消，跨除权日的调整仍进入总回报。实际分红到账时点未建模（`strategy.py:68–71`、`strategy.py:197–207`、`strategy.py:215–238`、`README.md:33`、`README.md:41–42`、`README.md:47`）。[Yahoo Finance 复权规则](https://help.yahoo.com/kb/SLN28256.html)、[yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py)

## 第二遍：滞后与幸存者偏差

- **滞后**。单独沿载入、调仓日映射、信号生成和成交顺序复读。默认 `fill - 1` 的收盘生成目标，开盘成交先于该日收盘记账。先验窗口在估计窗口之前，协方差与后验切片止于信号行，没有未来收益标签。有效面板不含缺值，未发现报价向前填补、向后回填或导致泄露的负位移。决策无额外发布滞后的输入（`config.yaml:11`、`strategy.py:41–50`、`strategy.py:92–125`、`strategy.py:189–238`、`strategy.py:289–292`）。
- **幸存者偏差**。九只标的是预热期前已公开上市的原始 Select Sector SPDR 系列，BIL 与 SPY 亦在预热前上市。把当时可知的原始系列固定下来是可实行的。代码直接使用基金历史价格，未用当前指数成分重建历史，也未见上市前拼接。固定池由全期存续的基金构成，代码没有退市处理，后上市的 XLRE 和 XLC 从未纳入。需要保留基金存续、行业覆盖和分类变化的限制（`config.yaml:2–9`、`strategy.py:41–50`、`strategy.py:274–280`、`README.md:47`）。[原始系列 SEC 年报](https://www.sec.gov/Archives/edgar/data/1064641/000095012312013525/b30061a1nvcsr.htm)、[BIL 上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[SPY 上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[XLRE 上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre)、[XLC 上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**通过（PASS）**。成交日先把旧头寸的前收盘市值乘以「成交日开盘价 ÷ 前收盘价」，再把开盘头寸、现金、已排队的目标权重和费率传给调仓函数。函数按开盘组合总值求解扣费后可分配金额，并乘以目标权重得到各标的目标头寸，包括 BIL 剩余配置。目标头寸减去原开盘头寸得到买卖金额，按开盘价折算即可得到等价份额。成交日收盘价只在调仓完成后用于估值和可能的下一笔信号。SPY 初始买入金额也由起始资金和费用确定，首日收盘价用于计算买入后的收益（`strategy.py:167–186`、`strategy.py:204–208`、`strategy.py:215–238`、`strategy.py:243–249`）。

## 参数敏感性

主要参数为 252 日估计窗、63 日先验、6 个月协方差更新周期、20% 对角收缩、10% 协方差上浮、默认 `fresh` 和 `confidence_z=0.67448975`、风险厌恶 4、平滑惩罚 0.025、行业权重上限 25%，以及月初调仓、信号滞后 1 日与单边合计 5 个基点摩擦（`config.yaml:10–28`、`strategy.py:92–164`、`strategy.py:189–208`）。

官方日志共五组规格，四个变体均仅在 IS 运行。表内百分比由日志指标四舍五入（`codex_rerun_logs/rerun_20261127_182913.log:3–9`、`strategy.py:313–327`）。

| IS 规格 | CAGR | 最大回撤 | 超额夏普 | 成交数 |
| --- | ---: | ---: | ---: | ---: |
| 默认 | 3.94% | −9.89% | 0.513 | 326 |
| `confidence_z=0.50` | 6.06% | −13.27% | 0.673 | 403 |
| `confidence_z=0.85` | 3.09% | −9.87% | 0.479 | 219 |
| `inherited` | 4.46% | −10.50% | 0.553 | 355 |
| 成本及滑点翻倍 | 3.77% | −9.89% | 0.491 | 326 |

置信半宽改变最坏均值惩罚，继承规则也会改变同一期内惩罚随样本数下降的速度。日志显示两者均影响成交频次及风险收益，尤其是置信半宽。摩擦翻倍对该 IS 结果的影响较小。协方差、窗口、风险厌恶、平滑和权重上限缺少单独或交互扰动证据。敏感性判断仅使用官方日志和静态代码。本会话未添加探测、重跑或进行选参（`strategy.py:117–157`、`strategy.py:313–327`）。

## 建议

- 入库时保留固定基金池、历史 OOS 和开盘成本假设的限定，将研究范围明确为原始九只行业 ETF 的历史模拟（`README.md:28–47`）。
- 后续若需扩大研究范围，先定义可在当时执行的纳入、退市及缺价处理规则，并用交易所日历约束调仓日期。若需补充参数证据，在 IS 预先指定有限的扰动，每一组均记录成交、风险和收益（`strategy.py:41–50`、`strategy.py:189–200`、`strategy.py:313–327`）。
