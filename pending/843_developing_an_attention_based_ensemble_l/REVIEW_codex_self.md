# REVIEW（Codex 自审）— 843_developing_an_attention_based_ensemble_l

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 04:18:17 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式复跑。本会话未启动回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/843_developing_an_attention_based_ensemble_l_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，于 2026-11-28 04:14:35 CET（Europe/Oslo）开始，耗时 10 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/843_developing_an_attention_based_ensemble_l_self/codex_rerun_logs/rerun_20261128_041454.log`，实算 SHA-256 为 `77ef4c2fc749f27f94f4f5f7d6e32bb3c2a833c24691dd8c397e1caedf636ead`，与 `backtest_results.md:8` 一致。结果文件中的日志区块逐字节一致，路径记载差异见下文。

## 数字核对

`backtest_results.md:15–29` 与正式日志全文逐字节相同，包含策略与 SPY 分期指标、三组样本内对照及 `RESULTS_JSON`。样本内 378 笔、样本外 201 笔、全样本 579 笔，合计与 `backtest_results.md:9` 一致。成交计数来自每次调仓内非零的买卖额，两段均有模拟成交（`strategy.py:241–260`、`strategy.py:394–400`）。样本外 CAGR 高于 SPY，全样本 CAGR 低于 SPY。

```text
DATA_FETCHED_AT: 2026-11-28T03:12:27+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC plus ex-date opening reinvestment of cash distributions
ROBUSTNESS (IS only)
DC thresholds x0.8: {"cagr": 0.09809253105424065, "ann_vol": 0.17308528666702955, "sharpe": 0.6275203131548668, "sharpe_excess": 0.5978225449377107, "max_drawdown": -0.35496335090589426, "total_return": 1.318817885287435, "turnover": 16.959114255574814, "n_trades": 367}
DC thresholds x1.2: {"cagr": 0.06745813207878615, "ann_vol": 0.1669325395053392, "sharpe": 0.4749805267182069, "sharpe_excess": 0.44422300311860347, "max_drawdown": -0.314736348481507, "total_return": 0.7981260829252839, "turnover": 16.847609244520545, "n_trades": 366}
Costs and slippage x2: {"cagr": 0.10263420880064067, "ann_vol": 0.1764229657508405, "sharpe": 0.642162155602547, "sharpe_excess": 0.6130670801740168, "max_drawdown": -0.3450752354098443, "total_return": 1.406456541377644, "turnover": 18.161153371297264, "n_trades": 378}
IS: {"cagr": 0.11879330327276483, "ann_vol": 0.17637967789215211, "sharpe": 0.7247863959359596, "sharpe_excess": 0.6956712498309653, "max_drawdown": -0.3429761162290317, "total_return": 1.7426372361025444, "turnover": 18.175667660556105, "n_trades": 378}
BENCHMARK SPY IS: {"cagr": 0.1493391650433793, "ann_vol": 0.16417033169784656, "sharpe": 0.9305459907028196, "sharpe_excess": 0.8990592677507387, "max_drawdown": -0.3372273754869106, "total_return": 2.4939302659617204, "turnover": 0.11116934267155812, "n_trades": 1}
OOS: {"cagr": 0.1710255826031124, "ann_vol": 0.17150461784253765, "sharpe": 1.0064562167719726, "sharpe_excess": 0.8276776521743469, "max_drawdown": -0.19324980440785122, "total_return": 1.1951867388799013, "turnover": 16.291995770449912, "n_trades": 201}
BENCHMARK SPY OOS: {"cagr": 0.1440071482391183, "ann_vol": 0.17115851724596545, "sharpe": 0.871582701066636, "sharpe_excess": 0.6925012240201242, "max_drawdown": -0.2449234010504281, "total_return": 0.9542692126189212, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.1371431113264503, "ann_vol": 0.17463796707883852, "sharpe": 0.8234243504728255, "sharpe_excess": 0.7419307659924974, "max_drawdown": -0.3429761162290317, "total_return": 5.020600890250557, "turnover": 17.50407441564608, "n_trades": 579}
BENCHMARK SPY FULL: {"cagr": 0.14743527457492545, "ann_vol": 0.16667124154761792, "sharpe": 0.908905193873118, "sharpe_excess": 0.8233717545802309, "max_drawdown": -0.3372273754869106, "total_return": 5.828080349806405, "turnover": 0.07153368214519293, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
已回测
```

## 主要问题

1. **中｜固定选池的代表性与存续假设。** `config.yaml:2` 固定原始九只行业 ETF。全区间缺值就报错，缺少停牌、退市或清算后处理，也无后来发行基金的纳入规则（`strategy.py:35–41`、`strategy.py:63–68`、`strategy.py:89–104`）。原始九只在样本前已公开可识别，固定名单本身可在当时设定。回溯采用该系列仍有选池偏差，结果限于这一篮子（`README.md:39`）。[样本前的基金招募说明书](https://www.sec.gov/Archives/edgar/data/1064641/000095012310005691/b78817a1e485bpos.htm)
2. **中｜公司行动和开盘执行采用简化口径。** `strategy.py:93–106` 将现金分配视为在除息日开盘已到账并再投入，仅保存整份快照的抓取时间。缓存 `data_cache/yahoo_daily_78e2bb030650a175.csv:2199` 将 2016-09-19 的 XLF 事件记入 `Stock Splits`，该日分配列为零。发行人披露的是 XLRE 份额实物分配。策略沿用供应商复权报价，缺少应收份额、交付和变现的单独账务。该事件发生在两次月初调仓之间，问题涉及期间估值和训练标签。开盘定量并按同一开盘价模拟成交、分数份额、固定滑点和立即结算也属于已披露的假设（`strategy.py:241–271`、`README.md:23–24`、`README.md:41–42`）。[基金招募说明书补充文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R3.htm) · [发行人的公司行动税务说明](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
3. **中｜样本外隔离成立于拟合路径。** 样本内按各次信号时点滚动拟合，样本外使用样本内截止日冻结的标准化器和回归器，并承接持仓（`strategy.py:196–211`、`strategy.py:216–230`、`strategy.py:363–394`）。切点和研究配置基于历史设计，日志与代码只能说明对照组未用样本外结果选参，无法证明研究设计阶段未观察该时段（`README.md:40`）。收益解读应按回溯样本外检验处理。
4. **低｜运行记录和审查文件名有出入。** `backtest_results.md:4–7` 指向另一审查文件名，命令及日志也使用原策略目录。编排器给出的正式复跑命令与日志位于副本，副本内留存的 `logs/run_20261128_041435.log` 与正式复跑日志也逐字节一致。差异仅在记录的路径和文件名。
5. **低｜月初日历依赖行情日期。** `strategy.py:91–100` 检查现有日期的顺序、唯一性及价格缺值，`strategy.py:338–357` 从行情日期确定每月首日和交易日滞后。如果供应商漏掉所有标的同一天的整行，当前校验可能放行并错认月初或错算滞后。

`README.md:7–17` 披露了实现与论文的差异。原论文用多市场个股、可训练的注意力与策略梯度，本实现用固定行业 ETF 池、固定余弦权重、岭回归与 SVR、月初等权配置（`strategy.py:142–186`、`strategy.py:196–238`）。MASA 与 ZigZag 是参考，实际执行未调用两者，也未采用 ZigZag 的回标极值做法。实测指标应归于这套改编规则。[MASAAT 论文](https://arxiv.org/html/2404.08935v1) · [MASA 入口](https://raw.githubusercontent.com/SteamerLee/MASA/main/entrance.py) · [ZigZag 源码](https://raw.githubusercontent.com/jbn/ZigZag/main/zigzag/core.pyx)

## 数据与滞后

- 唯一数据入口为免费的 Yahoo Finance 公开日线与公司行动接口，经 `yfinance` 获取或从同一来源的本地快照读取（`strategy.py:34–83`）。快照表头与 `config.yaml:2–4` 的九只行业 ETF、SPY 和 BIL 一致。代码未使用 CRSP、WRDS、PERMNO、加密货币行情或付费接口。模拟成交只更新内存中的数量、现金和统计值，无经纪商接口或订单发送（`strategy.py:241–274`）。[yfinance 官方文档](https://ranaroussi.github.io/yfinance/)
- 样本内为 2012-01-03 至 2020-12-31，样本外为 2021-01-04 至 2025-12-31（`config.yaml:5–11`、`README.md:22`、`strategy.py:296–300`、`strategy.py:338–357`）。信号用前一交易日收盘及更早数据，月初开盘执行。策略每侧费用 3 基点、滑点 5 基点，按买卖额分别扣减。SPY 首次买入用同费率，BIL 仅参与超额夏普计算（`config.yaml:10–14`、`strategy.py:247–253`、`strategy.py:277–291`、`strategy.py:328`、`strategy.py:350–353`、`strategy.py:394–398`）。
- 信号不读取财报、宏观数据或成分公告。日线收盘信号留到下一交易日开盘。公司行动按除息日生效，快照缺逐事件公告时间、修订版本和实际支付时间，因此无法从这份快照还原当时的数据可得性（`strategy.py:63–83`、`strategy.py:93–106`、`strategy.py:216–230`）。

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 从月初排程回查，`fill_day - lag` 定位信号，默认 `lag=1` 且最小为 1。方向变化在越阈值当天确认，窗口以信号日收盘结束，时间与同行注意力只在该窗口内计算。虽然样本外特征一次生成，取用的是滞后行。成交价来自下一交易日开盘，成交日收盘只进入成交后的估值（`config.yaml:11`、`strategy.py:109–129`、`strategy.py:132–186`、`strategy.py:216–237`、`strategy.py:263–273`、`strategy.py:310–311`、`strategy.py:391–394`）。
- **缺值、标签和发布时间。** 开收盘价未前填或后填，唯一补零是资本利得分配项。总回报因子逐日向前累计，后续日的开收盘与分配额不会进入此前的计算。训练标签从 `signal_day + lag` 的开盘算到再过一个预测期的开盘。拟合最晚取 `cutoff - lag - horizon` 的信号标签，且标签数组止于样本内。未发现未到期标签混入或收盘信号同日成交。公司行动仍缺逐事件发布时间与历史版本，故上述结论适用于所存快照的运算路径（`strategy.py:63–83`、`strategy.py:89–106`、`strategy.py:190–211`、`strategy.py:363–376`）。
- **标的资格。** 九只基金均早于预热期上市，缓存从预热首日至样本末日的各标的开收盘字段齐全。代码没有先读当前指数成分再回溯，也不按全区间收益筛选。原始九只的规则能在样本开始前写出，代码依赖这九只全程有报价，未模拟退市或替换。后来成立的 XLRE 和 XLC 一直在池外，结果仅覆盖原始九只基金（`config.yaml:2–9`、`strategy.py:35–68`、`strategy.py:93–104`、`strategy.py:216–235`、`README.md:39`）。[原始九只基金的 SEC 文件](https://www.sec.gov/files/divisions/investment/noaction/1999/selectsectorspdr050699.pdf) · [XLRE 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [XLC 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** `strategy.py:269–270` 将成交日 `opened[day]` 传给 `trade_at_open`。函数用该开盘价对旧份额估值，加入原有现金求成交前组合价值，按滞后信号权重计算目标金额及买卖差额。卖出净额先计入现金，若含摩擦的买入额超过可用现金，就按比例缩减买入。现金扣减后，以同一开盘价将剩余持仓金额换算成份额（`strategy.py:241–260`）。总回报开盘价只依赖当日及更早的开盘价和分配额（`strategy.py:93–106`）。只读检查了正式快照，九只策略 ETF 的月初预定成交日无非零分配或拆分记录。成交日收盘只在份额更新之后用于记账，`previous_value` 只用于计算收益，二者均未参与当日成交金额或剩余份额求解（`strategy.py:263–274`）。

## 参数敏感性

- 主参数包括方向变化阈值 100／200／400 基点、观察窗口 60 个交易日、片段 5 日、注意力温度 2.0、训练窗口 252 日且每 5 日抽样、预测期限 21 日、岭回归 `alpha=3.0`、SVR `C=0.05` 与 `epsilon=0.01`，以及月初调仓、1 日滞后、前 20% 向上取整等权持有和每侧 3＋5 基点摩擦（`config.yaml:10–28`、`strategy.py:216–237`、`strategy.py:354–357`）。
- 仅依据正式日志的四组配置。默认样本内 CAGR 为 **11.88%**，夏普 **0.725**。阈值整体乘 0.8 后分别为 **9.81%** 和 **0.628**，乘 1.2 后为 **6.75%** 和 **0.475**。费用及滑点加倍后为 **10.26%** 和 **0.642**。三组扰动的样本内收益和夏普均走弱，阈值上调在已测扰动中降幅最大（`codex_rerun_logs/rerun_20261128_041454.log:3–7`、`codex_rerun_logs/rerun_20261128_041454.log:13`）。
- 九只基金中每次只选两只，名次小变动即可替换一半目标持仓。阈值偏大还会使方向状态持续更久。其余主参数无对照，且 21 日标签相对 5 日抽样步长发生重叠。现有证据表明方案对阈值和成本敏感，无法推断其他参数或样本外稳健性（`strategy.py:109–129`、`strategy.py:190–211`、`strategy.py:216–238`、`strategy.py:373–394`）。本会话沿用正式日志，未做额外探测或选参。

## 建议

1. 统一结果文件的复跑命令、日志位置和审查文件名，保留正式日志 SHA-256。
2. 下一轮研究用交易所日历核对整日缺失，记录基金上市、停牌、清算与公司行动的可得时间和处理规则。对 XLF 这类实物分配单独核对持仓与应收，用全区间快照复用当前结果时继续披露其限制。
3. 如需扩充稳健性检验，先固定候选配置和评价指标，在样本内按时间顺序检验窗口、持有数量、预测期限和更保守的开盘执行假设。保留正式配置及其样本外结果。
