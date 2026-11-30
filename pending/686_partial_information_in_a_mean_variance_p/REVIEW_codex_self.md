# REVIEW（Codex 自审）— 686_partial_information_in_a_mean_variance_p

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次为单独审查会话，策略副本由此前会话编写。
- 审查时间：2026-11-27 19:14:21 CET（Europe/Oslo）
- 结论：PASS
- 复跑：按编排器记录执行 `cd /workspace/codex_runs/quant_burn/review_runs/686_partial_information_in_a_mean_variance_p_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-27 19:10:47 CET（Europe/Oslo）开始，耗时 6 秒，退出码 0，已回测。本会话复用官方日志 `/workspace/codex_runs/quant_burn/review_runs/686_partial_information_in_a_mean_variance_p_self/codex_rerun_logs/rerun_20261127_191104.log`。实测 SHA-256 为 `5cf1f7d56fc7ae137a38482c9c510734d77006556bec7e13cc2d56302551cb38`，与给定值和 `backtest_results.md:8` 一致。本会话未另跑策略。`backtest_results.md:5–7` 记载原目录的命令和日志路径，路径与编排器提供的副本运行记录不同，开始时间、耗时、退出码、日志内容和数字一致。

## 数字核对

`backtest_results.md:15–33` 的整段日志与复跑日志逐字一致。单列的 IS、OOS、FULL 和 BENCHMARK 指标与 `RESULTS_JSON` 对应字段一致。`backtest_results.md:9` 的全期成交 820 笔等于样本内 485 笔加样本外 335 笔。代码按各 ETF 的有效买卖金额计笔数，并更新份额、现金与净值，主程序要求 IS 和 OOS 均有成交（`strategy.py:229–245, 267–281, 299–300, 349–350`）。以下为日志原行。

```text
DATA_FETCHED_AT: 2026-11-27T18:08:35.759568+00:00
PARAM_COMBOS_TRIED: 8
IS: {"cagr": 0.09701992492700184, "ann_vol": 0.07760666931060033, "sharpe": 1.2322118082281195, "sharpe_excess": 1.1783649380792673, "max_drawdown": -0.09331865469813572, "total_return": 1.5206168245641587, "turnover": 3.9404613163943507, "n_trades": 485}
OOS: {"cagr": 0.0845857596303552, "ann_vol": 0.08653438459921217, "sharpe": 0.9818041682797666, "sharpe_excess": 0.6801790924450072, "max_drawdown": -0.16140680887753112, "total_return": 0.6256372540757549, "turnover": 3.425077361787092, "n_trades": 335}
FULL: {"cagr": 0.09234358935975084, "ann_vol": 0.08105762569328255, "sharpe": 1.1304302535589033, "sharpe_excess": 0.9775792158662485, "max_drawdown": -0.16140680887753456, "total_return": 3.0976086132615785, "turnover": 3.747320410940139, "n_trades": 820}
BENCHMARK: {"cagr": 0.11545924177257749, "ann_vol": 0.1027706203464027, "sharpe": 1.1148213116411883, "sharpe_excess": 0.9936387289037996, "max_drawdown": -0.25565312013122554, "total_return": 4.724701281453141, "turnover": 0.3869698533653117, "n_trades": 768}
RESULTS_JSON: {"strategy": "686_ partial_information_in_a_mean_variance_p", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.09701992492700184, "ann_vol": 0.07760666931060033, "sharpe": 1.2322118082281195, "sharpe_excess": 1.1783649380792673, "max_drawdown": -0.09331865469813572, "total_return": 1.5206168245641587, "turnover": 3.9404613163943507, "n_trades": 485}, "oos": {"cagr": 0.0845857596303552, "ann_vol": 0.08653438459921217, "sharpe": 0.9818041682797666, "sharpe_excess": 0.6801790924450072, "max_drawdown": -0.16140680887753112, "total_return": 0.6256372540757549, "turnover": 3.425077361787092, "n_trades": 335}, "full": {"cagr": 0.09234358935975084, "ann_vol": 0.08105762569328255, "sharpe": 1.1304302535589033, "sharpe_excess": 0.9775792158662485, "max_drawdown": -0.16140680887753456, "total_return": 3.0976086132615785, "turnover": 3.747320410940139, "n_trades": 820}, "benchmark": {"cagr": 0.11545924177257749, "ann_vol": 0.1027706203464027, "sharpe": 1.1148213116411883, "sharpe_excess": 0.9936387289037996, "max_drawdown": -0.25565312013122554, "total_return": 4.724701281453141, "turnover": 0.3869698533653117, "n_trades": 768}}
```

## 主要问题

1. **严重度 中。固定名单有品种选择和幸存者偏差。** 四只风险 ETF 与 BIL 由研究者事后指定，数据校验要求固定名单覆盖整个配置区间。README 已披露选择了仍存续的 ETF，代码和文档未提供可按历史时点重建的选池规则。结论限于该篮子，等权基准也共享选品偏差（`config.yaml:2–7`、`strategy.py:104–129, 258`、`README.md:46`）。
2. **严重度 中。开盘成交与现金可用性是简化假设。** README 披露单边手续费 2 bps、滑点 3 bps。策略与基准均在买卖两侧按成交金额扣除合计 5 bps，滑点体现在现金摩擦。模拟以同一开盘参考价定量和成交，允许碎股和当场动用卖出款，未单独模拟成交容量或随市况变化的摩擦。分配于除权日收盘计入现金，若下次调仓早于实际派付日，会提前获得可支用现金（`config.yaml:9–10`、`strategy.py:229–245, 248–250, 263–275, 339–342`、`README.md:33–34, 46`）。
3. **严重度 中。OOS 是历史留出。** 默认参数贯穿全期，IS 截至 2019-12-31，OOS 接续原组合及滚动窗口。变体只读取截断到 IS 末的数据，默认 IS 逐日结果与全期对应前缀精确比较。实现中未见按 OOS 结果挑选参数的分支。README 所述「事前指定」缺少可证明在查看 OOS 前冻结参数和名单的记录，且 OOS 部分早于论文首发（`config.yaml:4–8`、`strategy.py:45–47, 328–348`、`README.md:25, 32, 40`）。[论文版本记录](https://arxiv.org/abs/2312.04045)
4. **严重度 低。论文改编边界已披露，图 4 表述有误。** 代码实现单投资者的多 ETF 长仓配置，用联合卡尔曼滤波和有限期梯度修正近视需求，符合 README 对方法改编的描述。论文以连续时间、双状态后验和相对考核的纳什均衡为主。README 所称图 4 的「预警阈值分布」实际是给定阈值下触发预警的基金数量分布。该处文字错误未进入回测计算（`README.md:11–13, 25–27`、`strategy.py:144–214`）。[论文第 3–5 节及图 4](https://arxiv.org/pdf/2312.04045)

## 数据与滞后

- 数据仅为免费公开的 Yahoo Finance 日线及分配，经 `yfinance` 获取 SPY、QQQ、TLT、GLD 和 BIL，并可从本地快照读取。快照抓取时间与复跑日志一致，五只基金的开盘价、收盘价和分配字段在缓存所列日期均有有限值。代码无 CRSP、WRDS、PERMNO、付费或加密货币数据接口，也无券商接口或下单逻辑（`config.yaml:2–3`、`strategy.py:27–35, 85–127, 229–245`、`README.md:31`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- ETF 与 BIL 的日收益在信号日收盘后进入信号。分配按除权日归属，开盘成交完成后才入当日现金。BIL 替代 FRED DTB3，代码没有宏观、财报或指数成分发布时间输入。Yahoo 快照未提供历史首次可见时间和修订版本，分配金额在对应除权日收盘可得是本回测假设（`strategy.py:90–101, 256–275`、`README.md:31, 34, 38, 46`）。

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 重新沿排程、收益切片、滤波到成交调用追踪。`first` 为新月第一个观测交易日，`signal = first - 1`，`fill = first + lag - 1`，且 `lag >= 1`。每行收益的结束日为该行索引加一，切片右端排除 `signal_day` 行，因此最后纳入的是信号日收盘收益。协方差和递推只使用该窗口，向成交日推进靠模型转移，没有未来收益标签或成交日前的中间收盘价输入。默认在信号后首个交易日开盘成交（`strategy.py:66–70, 144–172, 217–225, 256–272`、`config.yaml:8`）。
- **报价与发布。** 下载对齐时保留缺失值，面板中任一品种报价缺失即拒绝，代码无向前或向后填充报价。排程使用面板日期，程序未对照独立交易日历检查是否整日缺行。使用同一拆分尺度的开盘、收盘和分配，未来拆分对更早历史的统一倍数在收益与成交金额中抵消。信号日收盘值与当日分配的可得性受上述 Yahoo 历史快照限制，未见额外使用未来发布的输入（`strategy.py:85–101, 119–129, 217–225, 229–242, 256–275`）。
- **基金成立、退市与成员资格。** 五只基金均在 2008-11-01 预热起点之前成立，最晚成立的是 BIL。缓存无成立前补价，执行直接持有 ETF，不使用今日指数成员回填历史。固定名单本身可以在当时持有，但从今天仍存续的品种挑选且要求完整覆盖全期的口径无法在当时重建。程序遇缺价会报错，未处理退市清算或替换（`config.yaml:2–7`、`strategy.py:104–129, 248–272`、`README.md:46`）。[SPY](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy)、[QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)、[TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf-iShares)、[GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 调用只将隔夜份额、此前可用现金、`market.opens[day]`、既定目标和摩擦传入 `trade_at_open`。函数以开盘价对旧份额定值，开盘净值乘目标权重后减去旧持仓市值，得到买卖金额。分配至 BIL 的目标余量也按开盘价定量。可用现金加扣费后的卖出款决定买入缩减比例，成交后的份额以净持仓金额除以开盘价。旧份额的当日分配在函数返回后才加到现金，成交日收盘价也在返回后才用于估值。份额、买卖金额和现金余量均不依赖成交日收盘价或更晚价格（`strategy.py:212–214, 229–245, 263–279`）。

## 参数敏感性

- 主参数为 252 日回看、63 日漂移半衰期、6% 年化超额漂移先验、9 个百分点稳态漂移标准差、20% 协方差对角收缩、风险厌恶 8、63 日对冲期限、单只风险 ETF 权重上限 60%、月末信号后一交易日开盘成交，以及 2 bps 手续费和 3 bps 滑点（`config.yaml:8–27`、`strategy.py:144–214, 217–245`）。
- 仅使用官方日志的 8 个 IS 组合，含默认。按日志换算并四舍五入，默认 IS CAGR 为 9.70%。半衰期取 42 或 84 日时为 9.65% 和 9.81%，对冲期取 42 或 84 日时均为 9.69%，关闭对冲为 9.57%。延至第二个交易日开盘为 9.60%，该变体也延长模型预测步数。两项摩擦同时翻倍为 9.49%，是该组最低值（`codex_rerun_logs/rerun_20261127_191104.log:3–12`、`strategy.py:169–172, 195–197, 304–337`）。
- 所测 IS 扰动对 CAGR 影响有限，仍缺少对先验、稳态漂移波动、收缩、窗口、风险厌恶、单品种上限和标的选择的敏感性证据。默认 OOS 的 CAGR 与 BIL 超额夏普均低于 IS。全期策略的波动和最大回撤小于等权基准，CAGR 和 BIL 超额夏普也低于基准。对冲项和样本内局部稳健性不足以支持更广泛的业绩结论（`codex_rerun_logs/rerun_20261127_191104.log:4–11, 15–18`）。

## 建议

- 保留默认配置和官方结果，将结论用于这组固定 ETF 的历史研究。后续若要检验跨标的稳健性，先记录按当时可知信息选池的规则、退市处理和留出边界，再运行新样本。
- 后续执行研究可用实付日释放分配现金，并对比前收盘锁定数量或开盘后成交的结果，检验开盘价与现金可用性假设。将 README 的图 4 表述改为「触发预警的基金数量分布」，并对齐结果文件和编排器的路径说明。
