# REVIEW（Codex 自审）— 969_fdr_controlled_portfolio_optimization_fo

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开。
- 审查时间：2026-11-28 16:17:35 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器在字节副本中的官方运行，命令为 `cd /workspace/codex_runs/quant_burn/review_runs/969_fdr_controlled_portfolio_optimization_fo_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 15:20:26 CET，退出码 0，耗时 4 秒。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/969_fdr_controlled_portfolio_optimization_fo_self/codex_rerun_logs/rerun_20261128_153743.log`。实算 SHA-256 为 `8d8b5bc463f400b69a33034c672d52b1bb2e4513fc7f481b751097bbe54675bb`，与 `backtest_results.md:8` 一致。本会话复用日志，未启动策略或敏感性探测。

## 数字核对

`backtest_results.md:14` 内的日志块与复跑日志全文逐字节一致，审查副本中的作者运行日志也与之逐字节一致。已核对各期指标与日志末尾的 `RESULTS_JSON`，全样本交易笔数与 `backtest_results.md:9` 一致，样本内 185 笔与样本外 299 笔合计 484 笔。计数来自扣除摩擦并受现金约束后的非零模拟买卖名义额，每个标的每笔买入或卖出各计一笔（`strategy.py:286`、`strategy.py:296`、`strategy.py:340`、`strategy.py:434`）。`backtest_results.md:5` 与 `backtest_results.md:7` 记录的是作者运行的目录与日志位置，编排器复跑使用审查副本路径。

```text
DATA_FETCHED_AT: 2026-11-28T14:10:43+00:00
PRICE_ADJUSTMENT: Yahoo Adj Close total-return signals and BIL; split-adjusted Open/Close for fills and marks with distributions credited at ex-date close
ROBUSTNESS (IS ONLY)
default: {"cagr": 0.14215244437822117, "ann_vol": 0.17456543388358756, "sharpe": 0.8489627151970948, "sharpe_excess": 0.8478789000770911, "max_drawdown": -0.19936657423073934, "total_return": 1.8929069234993694, "turnover": 6.646483867075486, "n_trades": 185}
target_fdr=0.25: {"cagr": 0.14205080180011276, "ann_vol": 0.1761555853415231, "sharpe": 0.8423705405898171, "sharpe_excess": 0.8413234575789821, "max_drawdown": -0.21192760459716264, "total_return": 1.8908500391650591, "turnover": 6.648525605117857, "n_trades": 170}
target_fdr=0.35: {"cagr": 0.1471685952943571, "ann_vol": 0.17287835546958263, "sharpe": 0.8809265333729853, "sharpe_excess": 0.879770699557298, "max_drawdown": -0.19797319184575646, "total_return": 1.996020373622435, "turnover": 6.5133163272476615, "n_trades": 195}
friction_multiplier=2.0: {"cagr": 0.138364213886917, "ann_vol": 0.174600100066941, "sharpe": 0.8297923057768005, "sharpe_excess": 0.8287407090898926, "max_drawdown": -0.20008078847269162, "total_return": 1.8171060771271046, "turnover": 6.643171848310002, "n_trades": 185}
LOOKAHEAD_CHECK: signal window ends at close t, fill at open t+1; market bars only, distributions applied after fills; adjacent price ratios for splits; IS targets and daily results match their full-run prefix.
IS: {"cagr": 0.14215244437822117, "ann_vol": 0.17456543388358756, "sharpe": 0.8489627151970948, "sharpe_excess": 0.8478789000770911, "max_drawdown": -0.19936657423073934, "total_return": 1.8929069234993694, "turnover": 6.646483867075486, "n_trades": 185}
BENCHMARK_SPY_IS: {"cagr": 0.13536259480474455, "ann_vol": 0.16513577230311083, "sharpe": 0.8515769818263937, "sharpe_excess": 0.850540652849649, "max_drawdown": -0.2713170030935491, "total_return": 1.7582846352347015, "turnover": 0.12506160028228192, "n_trades": 1}
TRACKING_ERROR_IS: 0.05808556
OOS: {"cagr": 0.1346706753814435, "ann_vol": 0.19840616244903558, "sharpe": 0.7364204770203553, "sharpe_excess": 0.623552116140785, "max_drawdown": -0.390666020749317, "total_return": 2.1082937467317318, "turnover": 6.114591811684501, "n_trades": 299}
BENCHMARK_SPY_OOS: {"cagr": 0.13244075587593773, "ann_vol": 0.16208933629091626, "sharpe": 0.8487518065416535, "sharpe_excess": 0.7106649515328283, "max_drawdown": -0.3000242171647677, "total_return": 2.0538896188780154, "turnover": 0.0, "n_trades": 0}
TRACKING_ERROR_OOS: 0.05493465
FULL: {"cagr": 0.13818847024689096, "ann_vol": 0.18753346806136403, "sharpe": 0.784363292071285, "sharpe_excess": 0.7208085084005703, "max_drawdown": -0.3906660207493169, "total_return": 7.99200450018999, "turnover": 6.3651134673340435, "n_trades": 484}
BENCHMARK_SPY_FULL: {"cagr": 0.1338160068086922, "ann_vol": 0.16351214005945533, "sharpe": 0.8501583345850231, "sharpe_excess": 0.7772832920105943, "max_drawdown": -0.30002421716476746, "total_return": 7.423496813453946, "turnover": 0.05890413072229087, "n_trades": 1}
TRACKING_ERROR_FULL: 0.05643401
BACKTEST_STATUS: 已回测
PARAM_COMBOS_TRIED: 4
```

## 主要问题

1. **严重度 中｜候选池是回顾性固定名单。** `config.yaml:2`、`strategy.py:97`、`strategy.py:345`、`README.md:42`。固定选择两个老基金系列并要求全段数据齐全，缺乏样本开始时锁定选池的记录。候选若后来停牌、终止上市或缺行情，程序会报错，缺少逐日资格与清盘处理。收益和跟踪误差以这组存续基金为条件，偏差方向与幅度未量化。
2. **严重度 中｜统计保证无法从论文直接移植。** `strategy.py:126`、`strategy.py:182`、`strategy.py:206`、`strategy.py:232`、`README.md:7`、`README.md:43`。本策略用有限 OMP 路径、固定虚拟变量数和有限停止次数，且过滤不稳定的 FDP 修正项。ETF 对 SPY 的回归与论文的成分股对指数回归也不同。论文定理 1 要求模拟次数趋于无穷等条件。README 已披露关键改动，配置的 0.30 仅约束实现中的估计 FDP，实际 FDR 未知。[论文第 III–IV 节](https://arxiv.org/html/2401.15139v2)
3. **严重度 中｜实物分配和现金可用日的模拟有局限。** `strategy.py:115`、`strategy.py:309`、`strategy.py:318`、`README.md:45`。例如 XLF 于 2016-09-19 除权的 XLRE 实物分配，在缓存中记在 `Stock Splits`，当天现金分配字段为零（`data_cache/yahoo_daily_c217af120f245d12.csv:2095`）。用已调整的价格比值估值会把该事件的价值隐含留在 XLF 敞口，账簿没有记录收到的 XLRE 份额。官方日志没有逐日持仓，无法量化对本次结果的影响。常规现金分配在除息日收盘即成为随后可用的现金，可能早于实际付款日。[基金招募说明书补充文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) [基金税务文件](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
4. **严重度 低｜日历取决于供应商是否返回 SPY 收盘价。** `strategy.py:99`、`strategy.py:273`。未来换用有缺口的行情快照时，一个缺失的 SPY 收盘行会被静默跳过，可改变回看窗口及调仓日期。对本次缓存逐行检查，未见缓存所列交易日的 SPY 收盘价为空。
5. **严重度 低｜零摩擦配置会被拒绝。** `strategy.py:354`、`strategy.py:360`。当成本与滑点均为零时，倍增后的摩擦仍为零，严格不等式触发异常。当前配置的成本和滑点均为正，不受影响。

## 数据与滞后

- 行情输入限于配置中 18 只美国行业 ETF、SPY 和 BIL，唯一行情获取路径是 yfinance 对 Yahoo Finance 公开日线的免费读取或读取其本地 CSV 缓存。`strategy.py:45`、`strategy.py:84`、`strategy.py:345`、`config.yaml:2`、`README.md:23`。代码未使用 CRSP、WRDS、PERMNO、加密资产行情、付费接口、券商接口或订单提交逻辑。缓存头的下载时间与复跑日志首行一致。[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 样本内为 2009-01-02 至 2016-12-30，样本外为 2017-01-03 至 2025-12-31（复跑日志第 20 行）。变体在截到样本内末日的数据上单独运行。主规格的样本外结果来自同一条连续模拟，保留仓位、现金和调仓相位，滚动窗口可跨越分界。代码有样本内前缀一致性断言，分界和研究设计的事后设定见 README。运行路径没有依据样本外指标调参（`strategy.py:375`、`strategy.py:397`、`strategy.py:420`、`README.md:24`、`README.md:44`）。
- 成本和滑点按开盘买卖名义额单边分别计 2、3 bps，卖出扣款后再按净可用现金比例缩减买入。策略和 SPY 买入持有基准使用同一费率，现金无息，基准分配留在现金中。README 披露了零碎份额及固定滑点假设，也披露忽略部分成交、市场冲击、税务和结算限制（`config.yaml:29`、`strategy.py:282`、`strategy.py:354`、`strategy.py:407`、`README.md:25`、`README.md:45`）。

## 第二遍：滞后与幸存者偏差

- **信号和标签。** 重新沿行情、窗口、拟合和成交顺序检查。ETF 输入与 SPY 拟合目标都是同一历史窗口内的相邻收盘收益，末行是信号日收盘 (t)，训练与标准化都在该窗口内。配置要求滞后一交易日，目标在 (t+1) 开盘应用。成交日收盘只在成交后估值，未发现同收盘成交或未来标签参与拟合（`config.yaml:30`、`strategy.py:169`、`strategy.py:241`、`strategy.py:273`、`strategy.py:310`、`strategy.py:317`、`strategy.py:358`、`strategy.py:397`）。
- **缺失值与发布时间。** 价格没有前填或后填，缺少 ETF 价会中止。`fillna(0.0)` 仅用于可选资本利得分配。无财报、宏观或成分公告输入。分配归属前收盘持仓，当日开盘成交后的收盘才加到现金中。未来拆股或除息的共同乘数在同侧相邻价格比值中抵消。两次前缀计算使用同一份事后 Yahoo 快照，因此前缀相等无法检验供应商修订或历史日线首次发布的时间（`strategy.py:99`、`strategy.py:108`、`strategy.py:115`、`strategy.py:311`、`strategy.py:318`、`strategy.py:376`、`strategy.py:400`）。[Yahoo 调整收盘价说明](https://help.yahoo.com/kb/SLN28256.html)
- **上市、退市及指数成员。** 缓存首个报价日 2008-06-02，全部标的已有报价，样本覆盖内未见上市前价格回填或样本中途缺行情。两个老系列在起点可以识别，但必须有后来全段完整数据是回顾性的条件。策略没有逐期纳入新发基金和处理清盘或退市的规则。SPY 与行业 ETF 只以其历史行情进入程序，未用今天的指数成分名单重建过去。固定选池的幸存者与择池偏差仍存在（`config.yaml:2`、`strategy.py:97`、`strategy.py:345`、`README.md:42`、`data_cache/yahoo_daily_c217af120f245d12.csv:5`、`data_cache/yahoo_daily_c217af120f245d12.csv:4429`）。[State Street 系列历史](https://www.ssga.com/us/en/intermediary/insights/what-is-sector-investing) [iShares 基金名录](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf)

## 成交数量检查

**结果：通过。** 设成交日为 (d)。`strategy.py:310` 以 (d-1) 的收盘持仓市值乘 (d) 的开盘价与 (d-1) 收盘价之比，得到成交前开盘市值。`strategy.py:282` 函数以开盘市值与已有现金之和乘目标权重，再减当前开盘持仓求名义交易额，先卖后按可用现金缩减买额（`strategy.py:283`、`strategy.py:285`、`strategy.py:288`、`strategy.py:291`）。程序以名义额持仓记账，隐含份额等于成交名义额除以当日开盘价。调用完成后才按 (d) 的收盘价盯市，再记入当日分配（`strategy.py:314`、`strategy.py:317`、`strategy.py:318`）。买卖名义额、隐含份额和调仓后开盘持仓均未使用成交日收盘价或之后的价格。

## 参数敏感性

- 主规格的回看与调仓周期均为 60 个交易日，估计 FDP 上限 0.30，OMP 路径 64 次，虚拟变量数为资产数的 4 倍，最多考察 5 次虚拟变量入选，相关性网格 100 等分，岭惩罚 `0.00001`，种子 969。其他关键设定包括固定 ETF 池、1 日信号滞后及单边 5 bps 总摩擦（`config.yaml:2`、`config.yaml:29`）。
- 官方日志共记录 4 个样本内情景。主规格、FDR 0.25、FDR 0.35 的年化复合收益约为 14.22%、14.21%、14.72%，分别有 185、170、195 笔成交。摩擦加倍至单边 10 bps 后，年化复合收益约为 13.84%，夏普从约 0.849 降至 0.830，仍为 185 笔。两个相邻阈值下样本内收益变化有限，成交计数随阈值变化。费用压力的证据也只覆盖样本内（复跑日志第 3 至 7 行，`strategy.py:375`、`strategy.py:386`）。
- 有限随机投票、相关性分组与硬阈值可能让入选集合在边界跳变，空集合触发转现金。官方日志未报告这些变体的跟踪误差、入选数或空仓频率。窗口长度、调仓相位、种子、岭惩罚及候选池的敏感性仍未知。样本外主规格夏普约 0.736，SPY 基准约 0.849，样本外年化跟踪误差约 5.49%。据此可评估固定规则的样本外表现，无法评估样本外参数稳健性（`strategy.py:176`、`strategy.py:182`、`strategy.py:218`、`strategy.py:232`、`strategy.py:385`，复跑日志第 12 至 14 行）。审查中未调整参数或搜索样本外结果。

## 建议

保留本次已回测记录、官方日志和对应行情快照。后续研究可用有日期的候选池纳入规则、独立交易日历、清盘和实物分配台账检验现有结果，并在样本内评估入选数、现金占比、跟踪误差及调仓相位，预先锁定规则后再评估未参与选择的区间。
