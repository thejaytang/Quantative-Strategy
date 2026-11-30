# REVIEW（Codex 自审）— 929_ledoit_wolf_linear_shrinkage_with_unknow

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 08:09:31 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/929_ledoit_wolf_linear_shrinkage_with_unknow_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-28 06:26:57 CET（Europe/Oslo），耗时 15 秒，退出码 0。官方日志 `/workspace/codex_runs/quant_burn/review_runs/929_ledoit_wolf_linear_shrinkage_with_unknow_self/codex_rerun_logs/rerun_20261128_062756.log` 的 SHA-256 重算为 `edb8831450c2591eba1929d8caf48b275e11681ee72045e999c935f7db82ec19`，与 `backtest_results.md:8` 及任务记录一致。本会话复用官方日志，未重新运行策略。

## 数字核对

`backtest_results.md:15–29` 的日志块与官方日志逐字节一致。样本内、样本外、全样本、等权基准以及样本内稳健性结果均吻合。`RESULTS_JSON` 中的分段指标及全样本基准与单独输出行一致。主策略样本内 806 笔、样本外 466 笔，合计 1272 笔，与 `backtest_results.md:9` 一致。代码按实际非零买卖变动更新持仓和现金并计数，确有模拟成交（`strategy.py:183–200, 230–245, 263–264`）。

```
DATA_FETCHED_AT: 2026-11-28T05:15:55.022571+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted Open/Close with ex-date cash distributions (yfinance auto_adjust=False)
ROBUSTNESS (IS only):
  LW_u lookback=53 slippage_bps=5.0: {"cagr": 0.07689909489407287, "ann_vol": 0.16375231651014838, "sharpe": 0.5348115003939746, "sharpe_excess": 0.4302918301402996, "max_drawdown": -0.3017027347597603, "total_return": 0.4475037666318802, "turnover": 8.952235352284683, "n_trades": 870}
  LW_u lookback=73 slippage_bps=5.0: {"cagr": 0.07861168578055189, "ann_vol": 0.16382810982769846, "sharpe": 0.5443277149175331, "sharpe_excess": 0.4398182428806826, "max_drawdown": -0.2992412751089063, "total_return": 0.45903184691688215, "turnover": 7.240855538376834, "n_trades": 748}
  LW_u lookback=63 slippage_bps=15.0: {"cagr": 0.06904627374288386, "ann_vol": 0.16337169866490428, "sharpe": 0.4908564960664211, "sharpe_excess": 0.3860841981812069, "max_drawdown": -0.29949888226471644, "total_return": 0.3955724563523977, "turnover": 7.9938013859374, "n_trades": 806}
  LW_s lookback=63 slippage_bps=5.0: {"cagr": 0.0774389680440648, "ann_vol": 0.16336626210990138, "sharpe": 0.5387456647893627, "sharpe_excess": 0.43395277027774515, "max_drawdown": -0.29869188255250545, "total_return": 0.4511299611606394, "turnover": 8.050369265814535, "n_trades": 797}
IS: {"cagr": 0.0776156007710549, "ann_vol": 0.16338799517117314, "sharpe": 0.539699892852262, "sharpe_excess": 0.43492045469232754, "max_drawdown": -0.29883014251308326, "total_return": 0.45231793538100207, "turnover": 8.001844791203423, "n_trades": 806}
BENCHMARK equal_weight IS: {"cagr": 0.13297209689131817, "ann_vol": 0.20451528423056023, "sharpe": 0.7135401537134508, "sharpe_excess": 0.6298749870672431, "max_drawdown": -0.36621262815577804, "total_return": 0.864943844283367, "turnover": 0.5166834427278377, "n_trades": 3300}
OOS: {"cagr": 0.08943901685854838, "ann_vol": 0.10672389958728905, "sharpe": 0.8561381090062741, "sharpe_excess": 0.4271534916832424, "max_drawdown": -0.10990181390390763, "total_return": 0.1860707301486748, "turnover": 7.160009871195258, "n_trades": 466}
BENCHMARK equal_weight OOS: {"cagr": 0.1519914211830189, "ann_vol": 0.13194338061566835, "sharpe": 1.138414369765496, "sharpe_excess": 0.7908298236570104, "max_drawdown": -0.1529910691223766, "total_return": 0.3255948172929448, "turnover": 0.29251816072991504, "n_trades": 1320}
FULL: {"cagr": 0.0809748201715661, "ann_vol": 0.14940247772694887, "sharpe": 0.5963109537347921, "sharpe_excess": 0.42697368485928877, "max_drawdown": -0.29883014251308326, "total_return": 0.7225517940253672, "turnover": 7.761730512882912, "n_trades": 1272}
BENCHMARK equal_weight FULL: {"cagr": 0.13836468948929315, "ann_vol": 0.18667656071261943, "sharpe": 0.7882596777724185, "sharpe_excess": 0.6526913506074825, "max_drawdown": -0.36621262815577804, "total_return": 1.4721598945244052, "turnover": 0.45274539070343023, "n_trades": 4620}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "929_ledoit_wolf_linear_shrinkage_with_unknow", "data_range": {"start": "2019-01-02", "end": "2025-12-31", "is_end": "2023-12-29", "oos_start": "2024-01-02"}, "is": {"cagr": 0.0776156007710549, "ann_vol": 0.16338799517117314, "sharpe": 0.539699892852262, "sharpe_excess": 0.43492045469232754, "max_drawdown": -0.29883014251308326, "total_return": 0.45231793538100207, "turnover": 8.001844791203423, "n_trades": 806}, "oos": {"cagr": 0.08943901685854838, "ann_vol": 0.10672389958728905, "sharpe": 0.8561381090062741, "sharpe_excess": 0.4271534916832424, "max_drawdown": -0.10990181390390763, "total_return": 0.1860707301486748, "turnover": 7.160009871195258, "n_trades": 466}, "full": {"cagr": 0.0809748201715661, "ann_vol": 0.14940247772694887, "sharpe": 0.5963109537347921, "sharpe_excess": 0.42697368485928877, "max_drawdown": -0.29883014251308326, "total_return": 0.7225517940253672, "turnover": 7.761730512882912, "n_trades": 1272}, "benchmark": {"cagr": 0.13836468948929315, "ann_vol": 0.18667656071261943, "sharpe": 0.7882596777724185, "sharpe_excess": 0.6526913506074825, "max_drawdown": -0.36621262815577804, "total_return": 1.4721598945244052, "turnover": 0.45274539070343023, "n_trades": 4620}}
```

## 主要问题

1. **中｜固定资产池存在选择与幸存者偏差风险。** 五组 ETF 名单为事后研究设定，程序要求每只基金具备贯穿全段的行情，缺少退市、清盘和停牌时的处置规则。当前缓存覆盖全部指定标的，仍缺少能说明当时如何确定产品线和处理退出的事前记录。README 已披露该局限（`config.yaml:6–17`，`strategy.py:101–115, 276–283`，`README.md:24, 47–49`）。
2. **中｜开盘成交与现金结算较理想化。** 组合按各标的开盘价同时估值并按固定滑点模拟，允许碎股、卖出款即时资助买入、除息日收盘即把分配计作可用现金。实际支付日和开盘流动性会影响后续可用现金及成交成本。佣金、滑点和这些简化均有披露（`config.yaml:21–22`，`strategy.py:183–200, 224–241`，`README.md:26–28, 51`）。
3. **中｜样本外结果不足以归因于未知均值校正。** 样本外为回溯切分，沿用样本内末尾持仓和现金。主策略三个统计区间的波动率和最大回撤幅度均低于等权，但 CAGR、普通夏普和 BIL 超额夏普也低于等权。`LW_s` 仅在样本内比较，等权对照同时改变权重求解规则，无法隔离校正的贡献（`strategy.py:268–273, 315–329`，`README.md:43, 48–50`，`codex_rerun_logs/rerun_20261128_062756.log:7–13`）。
4. **低｜缓存日期边界检查不完整。** 读取缓存后只检查首尾数据是否覆盖请求区间附近，未剔除 `end_exclusive` 当日或之后的行。若同一缓存面板含有一致的额外日期，会被纳入绩效统计。本次缓存的最后日期为 2025-12-31，与日志一致（`config.yaml:14–17`，`strategy.py:65–85, 224, 300–309`，`codex_rerun_logs/rerun_20261128_062756.log:15`）。
5. **低｜文档中的路径与本次复跑记录不同。** `backtest_results.md:5–7` 记载原目录命令与 `logs/run_20261128_062657.log`，本审查使用编排器指定的审查副本命令与 `codex_rerun_logs/rerun_20261128_062756.log`。审查副本内两份日志内容相同，开始时间、耗时、退出码及指标记录对得上。`backtest_results.md:4` 预写的审查文件名与本次交付的 `REVIEW_OUT.md` 不同。

## 数据与滞后

- 回测只使用 Yahoo Finance 免费公开行情，经 yfinance 的图表解析器读取。缓存未命中时，请求限于 Yahoo Finance 公开图表端点，代码无需账号、付费接口或密钥。配置范围为 55 只美国上市 ETF 和 BIL。未见 CRSP、WRDS、PERMNO、加密资产抓取路径、券商接口或真实订单代码（`config.yaml:6–12`，`strategy.py:35–86, 183–200, 276–309`）。本地缓存的标的、共同日期和最新抓取时间与配置及日志一致。
- 行情输入为拆股调整口径的 `Open`、`Close` 与除息日现金分配。策略用 `Close` 加当日分配计算已结束交易日的收益，不使用 `Adj Close`。BIL 的同期总收益仅用于事后超额夏普。主规格用上一交易日收盘完成信号，并按月首交易日开盘成交（`config.yaml:20`，`strategy.py:101–116, 203–241, 248–264, 286–287, 303–309`，`README.md:23, 26–27`）。[Yahoo Finance 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- 主规格单边佣金 2 bps，开盘基准上买入加 5 bps、卖出减 5 bps，佣金按滑点后的金额计提。等权基准走同一成交与成本路径（`config.yaml:19–22`，`strategy.py:183–198, 209–212, 230–239, 323–329`，`README.md:26, 28`）。
- 论文方法与研究设定对照。`LW_u` 的去均值、`n−1` 分母、平均方差目标、噪声校正和截断与初版定义 3 及引理 4、7、9、10 一致，`LW_s` 对照的缩放与定义 6 一致。论文第 4 节比较的是模拟数据的协方差估计误差。此处的纯多头 ETF 最小方差组合为研究应用，README 明示以 ETF 产品线替代候选建议的标普 500 市值前 100 名个股（`strategy.py:119–180`，`README.md:7–9, 24, 50`）。[Oriol 与 Miot，2023 初版](https://arxiv.org/pdf/2304.07045v1)

## 第二遍：滞后与幸存者偏差

- **执行时间与数据可用性。** 从读入到成交另行重读。对成交日 `d`，收益用 `shift(1)` 取前收盘，信号窗口止于 `d−lag`，且入口强制 `lag≥1`。组合开盘换仓，日终才用当日收盘计价。行情缺失或错位会报错，未见向前填充、倒填或未来收益标签。输入没有宏观或财报发布时点。前日收盘和相应除息数据假定在次日开盘前可得，代码保存抓取时点，未保存逐条公告或修订时点。拆股调整若在价格与分配中采用一致尺度，后续拆股对历史数据的共同缩放在收益比例及名义金额中相消（`strategy.py:67–86, 90–116, 183–200, 203–245, 286–287, 308`，`README.md:40–42, 52`）。
- **历史名单。** 缓存中全部指定 ETF 从 2018-07-02 起即有同日有效报价，早于首笔模拟成交。XLC 的发行人资料记载其于 2018 年 6 月上市。程序交易基金份额，不重建或筛选指数成分股，未见使用事后指数名单或给基金回填上市前价格。五组固定基金在起点已有报价，可在当时列出，但缺少当时选择这五组的记录与退市处置，完整历史要求仍有幸存者偏差风险（`config.yaml:6–17`，`strategy.py:90–115, 276–283, 300–309`，`README.md:24, 48`）。[State Street 的 XLC 上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** `strategy.py:230–239` 把 `open_prices[day]` 传入成交函数。`strategy.py:183–189` 用开盘价计算旧仓市值和成交前净值，再以目标权重求买卖差额。`strategy.py:190–197` 按卖出净款、既有现金、佣金和滑点决定买入缩放，最后用开盘价把剩余及新增名义金额换算为份额。`strategy.py:224–241` 在成交后才入账当日分配，并用当日收盘估值。固定先前状态及当日开盘价，改变当日收盘价或更晚价格不会改变当次买卖名义金额、份额或换手。

## 参数敏感性

- 主规格为 `LW_u`、63 个交易日回看、1 个交易日滞后、月首开盘、纯多头满权重目标、固定 55 只 ETF、单边 2 bps 佣金及 5 bps 滑点。代码先固定主规格，切出分界日前的数据供 4 个变体使用，共记录 5 个参数组合。样本外只回放主规格和等权基准（`config.yaml:6–27`，`strategy.py:156–179, 230–239, 289–298, 310–330`）。
- 官方日志的样本内结果显示，53、63、73 日回看的 CAGR 分别约为 7.69%、7.76%、7.86%，年化双边换手约为 8.95、8.00、7.24 倍。近邻窗口的收益相近，换手对窗口更敏感。同为 63 日和 5 bps 的 `LW_s` 样本内 CAGR 约为 7.74%，接近主规格的 7.76%，这次对照未显示明显的经济差异（`codex_rerun_logs/rerun_20261128_062756.log:4–8`）。
- 滑点从单边 5 bps 加到 15 bps 时，样本内 CAGR 约从 7.76% 降至 6.90%，BIL 超额夏普约从 0.435 降至 0.386。成本是比近邻窗口更突出的敏感项。日志没有覆盖交易频率、额外滞后、资产池替换或联合冲击，无法据此判断这些条件下的表现。本会话未新增探针，也未根据样本外表现选择参数（`codex_rerun_logs/rerun_20261128_062756.log:4–8, 14`，`strategy.py:289–298, 315–329`）。

## 建议

1. 以已回测状态保留本次记录。统一标注文档中的原运行路径、审查副本与复跑日志路径，并将审查文件名更新为 `REVIEW_OUT.md`。
2. 后续研究优先存档样本起点可用的基金清单及选择依据，定义清盘、停牌及缺失报价的处理，并在读缓存后显式执行配置日期边界。
3. 后续若要评价校正本身的贡献，先固定 `LW_u` 与 `LW_s` 的比较规则及成本假设，再用新的留出期作同条件对照。成交假设优先检查开盘流动性和现金分配的支付日。
