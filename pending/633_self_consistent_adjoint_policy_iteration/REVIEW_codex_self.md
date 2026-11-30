# REVIEW（Codex 自审）— 633_self_consistent_adjoint_policy_iteration

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:01:22 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在字节副本中执行 `cd /workspace/codex_runs/quant_burn/review_runs/633_self_consistent_adjoint_policy_iteration_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始时间为 2026-11-27 18:57:15 CET（Europe/Oslo），退出码 0，耗时 24 秒。沿用官方复跑日志 `/workspace/codex_runs/quant_burn/review_runs/633_self_consistent_adjoint_policy_iteration_self/codex_rerun_logs/rerun_20261127_185756.log`，实算 SHA-256 为 `9193120a498baa325b58a244f6599467215932f6fbd7941ea682bbcfcaa98252`。哈希及结果均与 `backtest_results.md` 一致。本会话未另行复跑。

## 数字核对

`backtest_results.md:15–30` 与复跑日志逐字节相同，副本中的 `logs/run_20261127_185715.log` 也逐字节相同。`backtest_results.md:5–8` 登记原目录命令及原日志路径，开始时间、耗时、退出码及哈希与编排器记录一致。四条指标行与 `RESULTS_JSON` 对应字段完全相同。样本内 504 笔、样本外 469 笔，合计 973 笔，与 `backtest_results.md:9` 一致。代码按发生实质名义金额变动的 ETF 逐笔计数，两段都必须有模拟成交（`strategy.py:289–294`、`strategy.py:428–437`）。

```text
IS: {"cagr": 0.07099742830532851, "ann_vol": 0.1167149025500628, "sharpe": 0.6461415490723036, "sharpe_excess": 0.6392795868175432, "max_drawdown": -0.14735070208316814, "total_return": 0.8524275350110189, "turnover": 14.556922659381817, "n_trades": 504}
OOS: {"cagr": 0.06951978003342463, "ann_vol": 0.13294360687436896, "sharpe": 0.5722661151824548, "sharpe_excess": 0.3896114875134466, "max_drawdown": -0.21720551398465582, "total_return": 0.7097453230373287, "turnover": 15.782455352080735, "n_trades": 469}
FULL: {"cagr": 0.07030223717330886, "ann_vol": 0.12459599211093839, "sharpe": 0.6077803081573179, "sharpe_excess": 0.5127819262691061, "max_drawdown": -0.2172055139846576, "total_return": 2.1671793142506335, "turnover": 15.133289882257758, "n_trades": 973}
SPY: {"cagr": 0.1471278500270421, "ann_vol": 0.17899077628001087, "sharpe": 0.8567407155162248, "sharpe_excess": 0.790209592648777, "max_drawdown": -0.33722737548691006, "total_return": 9.268536810213714, "turnover": 0.05887470807957245, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **严重度 中｜固定池存在幸存者和选择偏差。** 风险 ETF、BIL 及因子腿由事后确定的固定名单提供，数据校验要求同一批标的在整个面板具备报价。README 已披露事后选择存续 ETF。研究结论限于该池，缺少纳入退市基金及当时选池流程的证据（`config.yaml:2–8`、`strategy.py:66–73`、`strategy.py:369–374`、`README.md:31`）。

2. **严重度 中｜除息日资金可用性和开盘成交经过简化。** 程序把除息日分配计入前收盘持仓，并在该日开盘按原资产立即再投资，直接影响开盘估值和再平衡名义金额。即使金额开盘前已公开，实际付款仍可晚于除息日。缓存仅保留日级事件日期和整体抓取时间，无法逐笔追溯分配公告时刻及后续修订。模型允许分数份额并按开盘价计量成交，使用固定滑点，未建模开盘深度或冲击（`strategy.py:76–98`、`strategy.py:103–109`、`strategy.py:280–307`、`README.md:26–31`）。[State Street 分配日程](https://www.ssga.com/library-content/products/fund-data/etfs/us/distribution/SPDR_Dividend_Distribution_Schedule.pdf)、[iShares 分配时点说明](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)

3. **严重度 中｜样本外是回溯式滚动评估。** 样本内截至 2017-12-31，样本外自 2018-01-01 起按实际交易日计，跨边界连续持仓。代码没有用样本外指标选择默认参数，备选规格的绩效只在样本内计算。论文首次公开晚于回测终点，日志与代码只能支持程序内的样本隔离，无法据此确认研究设计时未参考过样本外历史（`config.yaml:9–13`、`strategy.py:264–276`、`strategy.py:393–431`、`README.md:29`）。[论文公开版本记录](https://arxiv.org/abs/2608.17808)

4. **严重度 低｜缺少独立交易日历校验。** 校验检查面板的首末日期、日期顺序及现有价格行的完整性。若数据源把所有标的的同一开市日整行漏掉，程序会把相邻数据行当作相邻交易日，月初漏行还会推迟该月的模拟成交（`strategy.py:66–73`、`strategy.py:264–276`）。

5. **严重度 低｜论文的最终策略构造与此处实现不同。** 代码与 README 说明一致，先解约束优化，模拟中核加权插值可行权重，第一次候选用于半步更新，实际输出为第二次候选的当前状态约束解。论文第 2.4 节的最终输出先对投影前控制场求平均和插值，再投影。README 已说明 ETF 实现省略多项论文步骤和理论检验，可补充这项具体区别。其「开源同类实现」标题下的作者公开复现包也明确未授予开源许可（`strategy.py:211–218`、`strategy.py:233–261`、`README.md:13–21`）。[论文 v3 第 2.4 节](https://arxiv.org/html/2608.17808v3#S2.SS4)、[作者许可声明](https://raw.githubusercontent.com/huhjeonggyu/self-consistent-adjoint-policy-iteration/main/LICENSE_NOTICE.md)

## 数据与滞后

- 数据仅来自 yfinance 访问的免费公开 Yahoo Finance ETF 日线及公司行动，官方日志所载抓取时间与审查副本缓存一致。所读路径中未见 CRSP、WRDS、PERMNO、付费数据接口、加密资产数据抓取、券商接口或下单代码（`strategy.py:26–30`、`strategy.py:38–58`、`strategy.py:76–100`、`strategy.py:369–379`、`config.yaml:2–8`）。[yfinance 数据源说明](https://ranaroussi.github.io/yfinance/)
- 因子由 SPY、IEF 相对 SHY、HYG 相对 IEI 的历史总回报构造，BIL 用于计算超额收益。价格和因子按各自交易日处理，无宏观数据或基本面发布日历输入；公司行动的可得时点受上述缓存限制（`strategy.py:103–119`、`strategy.py:369–387`）。
- 配置对每笔买卖各计 5 bps 成本加 5 bps 滑点，合计 10 bps，按每笔名义金额扣减并纳入自融资方程。SPY 基准在首个样本日开盘买入，沿用相同费率。日志中的 SPY 数字与全样本策略处在同一比较区间（`config.yaml:14–17`、`strategy.py:280–294`、`strategy.py:382–385`、`strategy.py:420–431`、`README.md:28`）。

## 第二遍：滞后与幸存者偏差

- 从下载、因子、拟合、信号到成交重新追踪。价格字段不前填或后填，现有行的缺失价格会报错；填零只用于资本利得分配字段。滚动因子仅向后取窗，拟合以先一日状态配下一日已实现标签，最后标签停在信号日。次月首个数据交易日开盘成交，目标回推一交易日，成交日收盘仅进入成交后的计价及以后可用的信号。未发现同收盘信号与成交、未来标签或遗漏宏观发布滞后；除息分配以当日已知为建模前提，供应商快照无法逐笔核对历史公布时间（`strategy.py:42–73`、`strategy.py:103–119`、`strategy.py:135–153`、`strategy.py:264–276`、`strategy.py:297–310`、`config.yaml:15`）。
- 缓存首个热身日已覆盖全部标的且开收盘价均为正，未发现成立前报价或上市前回填。BIL、HYG、IEI 的发行人资料也把成立时间列在热身前。程序直接使用基金行情，未查询事后指数成分。所有标的从起点起均有报价，不代表名单当时会按相同规则选出。固定名单和面板完整性要求仍排除了退市基金及中途上市标的，代码未实现按时点的纳入、退出或清算处理（`config.yaml:2–13`、`strategy.py:66–73`、`strategy.py:76–100`、`strategy.py:369–374`、`README.md:31`）。[BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[HYG 发行人资料](https://www.ishares.com/us/products/239565/ishares-iboxx-high-yield-corporate-bond-etf-hyg)、[IEI 发行人资料](https://www.ishares.com/us/products/239455/IEI)

## 成交数量检查

**判定 PASS。** 开盘前的旧持仓金额先按「成交日开盘价加当日分配，除以前收盘价」变化为模型中的开盘金额。自融资方程用开盘组合价值、旧持仓金额、滞后目标及费率求得扣费后资产与现金余量。新旧金额差即成交名义金额，隐含份额按成交日开盘价折算。成交日收盘价只在再平衡返回后通过日内比率应用。保持此前数据、当日开盘价和当日分配不变时，只改单日收盘价不会改变当日成交金额、份额或现金余量（`strategy.py:103–109`、`strategy.py:271–276`、`strategy.py:280–307`）。

## 参数敏感性

- 主参数包括 120 日拟合窗口、21 日因子窗口、岭惩罚 0.05、协方差收缩 0.20、状态转移谱半径上限 0.995、风险厌恶 3.0、单只风险 ETF 目标上限 35%。模拟用两个候选更新、阻尼 0.5、三个 21 日区间、每锚点 64 条路径、每组 12 个锚点、宽锚尺度 1.8、核带宽 0.55，固定种子 260802，月初开盘成交并滞后一交易日（`config.yaml:14–38`、`strategy.py:151–173`、`strategy.py:211–258`、`strategy.py:264–276`）。
- 官方日志中 7 组含默认规格和 6 组样本内对照。默认样本内年化收益约 7.10%，夏普约 0.646。窗口从 120 日改到 100 日和 140 日，年化收益约为 7.20% 和 7.73%，140 日的最大回撤约 19.01%，深于默认的约 14.74%。风险厌恶改至 2.5 或 3.5 后，年化收益约为 7.12% 或 7.00%，在已测邻域变化较小（`rerun_20261127_185756.log:4–7`、`rerun_20261127_185756.log:10`）。
- 去除对冲项后，样本内年化收益约 6.90%，夏普约 0.633，对冲项在这段历史的增益较小。成本和滑点加倍后，年化收益降至约 5.55%，夏普约 0.521。样本内年化双边换手约 14.56 倍，固定成本假设对结果有明显影响（`rerun_20261127_185756.log:8–10`、`strategy.py:329`、`strategy.py:413–418`）。
- 单项对照支持的判断限于已测范围。短窗拟合、有限蒙特卡洛路径及核插值可能改变接近约束边界的权重，日志没有提供种子、路径数、带宽、上限或多参数联动的对照。本次只采用官方日志和代码作判断，未增跑探针或选择替代值（`strategy.py:135–173`、`strategy.py:177–196`、`strategy.py:211–258`、`strategy.py:393–418`）。

## 建议

1. 保留当前已回测结果及默认参数。入库说明继续标明事后固定标的池、回溯式样本外区间、除息日立即再投资和固定开盘滑点假设，并明确论文最终策略的构造差异。
2. 后续若扩展研究，按历史时点记录 ETF 纳入与清算，以交易所日历核对价格行，并区分除息日已知应收与实际到账现金。新增成本和模型对照可继续限定在样本内。
