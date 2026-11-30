# REVIEW（Codex 自审）— 739_optimal_portfolio_under_ratio_type_perio

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写策略副本。
- 审查时间：2026-11-27 19:34:35 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的官方运行日志，本会话未再次运行策略。执行命令为 `cd /workspace/codex_runs/quant_burn/review_runs/739_optimal_portfolio_under_ratio_type_perio_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。按编排器记录，开始于 2026-11-27 19:31:11 CET（Europe/Oslo），耗时 1 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/739_optimal_portfolio_under_ratio_type_perio_self/codex_rerun_logs/rerun_20261127_193122.log`。实算 SHA-256 为 `a52f3167f971e5e44e5cf165ebaffd4f7cfb9eb5e4ab854dc3436fc1c3682f16`，与 `backtest_results.md:8` 一致。该文档的命令与日志字段指向归档目录，审查副本内的官方日志与指定日志哈希相同（`backtest_results.md:5–8`）。

## 数字核对

`backtest_results.md:15–31` 的日志区块与指定日志逐字节一致，涵盖全部稳健性结果、分样本结果、基准和 `RESULTS_JSON`。逐项解析确认四组摘要与末行 JSON 一致。全样本 315 笔模拟 ETF 成交包含样本内 168 笔和样本外 147 笔，与 `backtest_results.md:9` 一致。成交笔数按超过容差的各 ETF 买卖计数，成交会更新份额和现金（`strategy.py:235–243`、`strategy.py:266–272`、`strategy.py:292–293`）。

```text
PARAM_COMBOS_TRIED: 7
IS_PREFIX_CHECK: matched the run on truncated raw quotes
IS: {"cagr": 0.11720567017498817, "ann_vol": 0.09559115506504476, "sharpe": 1.2075121711112897, "sharpe_excess": 1.1438334792075582, "max_drawdown": -0.13694862411751618, "total_return": 1.1704506195353073, "turnover": 0.3394266331525081, "n_trades": 168}
OOS: {"cagr": 0.14190899837001414, "ann_vol": 0.15265106997923697, "sharpe": 0.945928208586848, "sharpe_excess": 0.7747040745396188, "max_drawdown": -0.2195307268845238, "total_return": 1.212453674123044, "turnover": 0.6596531518945266, "n_trades": 147}
FULL: {"cagr": 0.1285308003558303, "ann_vol": 0.12516221502549305, "sharpe": 1.028961529486584, "sharpe_excess": 0.9065047597075261, "max_drawdown": -0.21953072688452258, "total_return": 3.802021447693578, "turnover": 0.4871029604500505, "n_trades": 315}
BENCHMARK: {"name": "Monthly equal-risky-ETF weights and fixed BIL allocation", "cagr": 0.06173839246027235, "ann_vol": 0.06180263168475707, "sharpe": 1.0003548843763246, "sharpe_excess": 0.7527782342063071, "max_drawdown": -0.16592104547419906, "total_return": 1.1757466207944574, "turnover": 0.34289718702452865, "n_trades": 780}
```

## 主要问题

1. **中｜固定 ETF 池存在幸存者偏差和回顾性选样。** 配置固定指定了全期仍有行情的基金，缺少按当时信息可复现的入池依据及停牌、退市和清算处理。缺少历史时程序报错。因此结果只支持对这组 ETF 的历史评价。README 已披露这一限制。（`config.yaml:2–4`、`strategy.py:117–127`、`strategy.py:297–311`、`README.md:29`）
2. **中｜官方结果未显示因子带来的样本内收益增量。** 移除状态条件和期末状态偏好后，样本内收益、风险、换手及成交计数仍与默认结果一致到浮点误差量级。现有的等权基准对照同时改变了资产配置方式，且只报告全样本，无法单独识别因子贡献。（`codex_rerun_logs/rerun_20261127_193122.log:4–9`、`strategy.py:169–181`、`strategy.py:337–348`）
3. **中｜除息日立即再投资提前使用了分配款。** 当日开盘按分配额增加原有份额，之后以这些份额计算开盘预算。实际派息日与再投资成本未建模，开盘同步成交也依赖流动性假设。README 已披露这些假设。（`strategy.py:216–243`、`strategy.py:256–268`、`README.md:30–31`、`README.md:44`）
4. **低｜全池同时缺少一个交易日时，日历校验无法识别。** 外连接可识别个别标的缺行，但调仓日取行情索引中每月的首条记录。若供应商同时漏掉月初首个市场交易日，模拟会把下一条记录当作月初开盘。本次缓存各观测日七个标的的字段均完整。代码未对照独立交易所日历。（`strategy.py:114–127`、`strategy.py:246–251`）

## 数据与滞后

- 数据路径只有本地缓存与 `yfinance` 的 Yahoo Finance 免费公开日线，读取开盘、收盘、股息和资本利得分配。缓存首尾日期与配置一致，缓存时间戳与官方日志一致。QQQ、VEA、TLT、GLD 和 BIL 参与模拟成交，SPY、IEF 只用于因子。代码未发现 CRSP、WRDS、PERMNO、付费数据接口、加密货币取数、券商接口或真实下单路径。（`config.yaml:2–10`、`strategy.py:37–40`、`strategy.py:86–127`、`strategy.py:297–313`）[yfinance 文档](https://ranaroussi.github.io/yfinance/index.html)
- 费用每边 2 bp、滑点每边 3 bp，合计按买卖绝对金额各扣 5 bp。滑点作为线性现金成本计入，组合用卖出所得支付买入及摩擦，基准沿用同一成交路径。盘后收盘估值包含当日成交成本。该模型允许分数份额，未按开盘流动性估计冲击。（`config.yaml:23–26`、`strategy.py:70–72`、`strategy.py:216–243`、`strategy.py:266–271`、`strategy.py:337–339`、`README.md:31–32`、`README.md:44`）
- 样本内为 2013-01-02 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31，连续持仓。稳健性只用截断后的样本内行情，代码对比了截断结果与全样本的样本内日序列。样本外继续按届时可见的历史滚动计算，始终使用配置的默认参数。样本外起点早于论文公开，属于回顾式时序检验。日志显示本次运行的隔离方式，无法证明策略设计及资产选择在样本外开始前已完成。（`config.yaml:6–10`、`strategy.py:315–339`、`README.md:29`、`README.md:39–40`）[arXiv 版本记录](https://arxiv.org/abs/2411.13579)
- 论文修订版第 7 节的 γ=1 特例允许对外生状态下的单期目标求解。第 8 节是连续时间模型的数值示例。实现保留幂效用、期末状态权重和风险上限，用 ETF 的滚动开盘收益情景与月初配置替代扩散和期内调整。效用中的常数平移与情景概率归一化均不改变每次优化的最优解。无因子试验用等权历史情景，同时移除状态条件和期末偏好，与 README 对该试验的说明一致。论文的无因子数值对照固定扩散系数，实现采用自己的经验对照。（`strategy.py:161–213`、`README.md:7–15`、`README.md:40`）[论文修订版第 7–8 节](https://arxiv.org/html/2411.13579v2)

## 第二遍：滞后与幸存者偏差

- **执行时序和标签。** 从月初成交入口重新追踪，成交日 `d` 只读取 `d-1` 收盘及以前形成的目标权重，按 `d` 开盘价成交。用于信号的历史标签最晚在信号日开盘结束，历史入场、退出状态均取各自前一交易日收盘。滚动状态只用相应日期及以前的数据。成交日收盘在成交完成后才进入估值，未发现同收盘成交或未来标签泄漏。（`config.yaml:24`、`strategy.py:142–153`、`strategy.py:161–181`、`strategy.py:256–271`）
- **报价及可用时间。** 缺失报价走报错路径，成交和信号路径无前向或反向填充。策略用开盘、收盘及除息日分配，未引用有额外披露滞后的宏观或财报字段。分配从除息日开盘向后累计，以开盘可知的分配额为假设。拆股重述在价格和每份分配同比缩放时会在收益率与金额中抵消。缓存属于事后供应商快照，缺少逐日发布和更正记录，无法单凭该快照重建历史可用版本。（`strategy.py:93–127`、`strategy.py:142–157`、`strategy.py:257–258`、`README.md:30`、`README.md:37–38`）
- **资产资格。** 七个 ETF 均在预热起点之前发行，缓存所含观测日覆盖预热起点至样本结束，未发现使用发行前价格或样本期内将退市基金替换成存续代码。程序直接读取 ETF 历史行情，未使用事后指数成分名单。名单当时可以指定，但无历史记录证明当时已选定，也无逐期资格规则或退市清算逻辑。按全期有完整行情筛选基金的做法无法实时复现。（`config.yaml:2–10`、`strategy.py:114–127`、`strategy.py:297–311`、`README.md:29`）[QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)、[VEA](https://investor.vanguard.com/tools-calculators/etf-fund-comparison-tool?Ticker=vea%2Cvgk)、[TLT 与 IEF](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf)、[GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)

## 成交数量检查

**PASS。** `simulate()` 将成交日开盘价、原有份额（按当日除息分配调整）、现金及滞后权重传入 `execute_at_open()`。函数用开盘价计算旧仓市值和组合预算，以开盘金额求扣费后可投资比例，再以目标金额减旧仓开盘市值得到成交额，最终用目标金额除以同一开盘价求新份额。剩余现金也在这一步确定。改变同日收盘价或更晚的价格不会改变当次份额、成交额或剩余现金。成交日收盘单独用于随后估值。（`strategy.py:216–243`、`strategy.py:253–271`）

## 参数敏感性

- 主参数为效用 α、固定 γ、风险权重上限、因子开关、状态窗口、情景期限、历史回看窗口、核带宽和核混合比例。默认 α 为 0.50，γ 为 1，风险权重上限 60%，状态窗口、情景期限和回看窗口分别为 63、21、1008 个交易日，核带宽 0.80，核权重 0.75。执行假设包括月初调仓、滞后一个交易日和每边费用及滑点。（`config.yaml:12–26`、`strategy.py:59–68`、`strategy.py:246–268`）
- 官方日志记录 7 组样本内设置。α 为 0.40 或 0.60、核带宽为 0.60 或 1.00，以及移除因子的试验，各组均为 168 笔，收益、Sharpe、回撤和换手与默认组仅有浮点误差量级的差异。费用及滑点同时翻倍时，样本内 CAGR 从 `0.11720567017498817` 降至 `0.11701609056598739`，Sharpe 从 `1.2075121711112897` 降至 `1.2057610883279006`。这表明所测范围内汇总表现对这些设定变化反应很小，且样本内未见因子增量。（`config.yaml:28–34`、`codex_rerun_logs/rerun_20261127_193122.log:3–11`）
- 优化仅约束风险权重总和，容许风险配置集中于单只 ETF。参数变化几乎无影响与解落在约束边界相符，日志无逐期权重，无法确认每月配置或归因。风险上限、资产池、窗口长度、核混合比例及调仓时点缺少对照。滚动收益情景相互重叠，因子关系和主导资产变化仍可能明显改变结果。依据官方日志和代码作出上述判断，本会话未增加探针、调参或样本外比较。（`strategy.py:161–213`、`strategy.py:315–336`、`README.md:44`）

## 建议

1. 保留固定资产池、回顾式样本外及除息再投资假设的披露。若研究范围扩展到资产池筛选，预先规定基于当时信息的纳入标准、最低历史长度及退市清算规则，并用交易所日历校验调仓日。
2. 若继续研究因子贡献，先在样本内记录逐月权重、风险上限命中情况及单资产贡献。使用相同资产池、时序和成本，对比无因子与简单固定权重配置，再预先固定样本外评估方案。
3. 为成交路径保留可复查的开盘预算与份额记录，并加入对成交日收盘价的扰动检查，覆盖同日除息和有摩擦的卖出再买入场景。
