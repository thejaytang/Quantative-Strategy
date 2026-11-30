# REVIEW（Codex 自审）— 960_portfolio_optimization_under_transaction

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 16:16:22 CET (Europe/Oslo)
- 结论：PASS
- 复跑：沿用编排器提供的正式复跑日志。本审查会话未重跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/960_portfolio_optimization_under_transaction_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 15:17:56 CET（Europe/Oslo），退出码 0，耗时 1 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/960_portfolio_optimization_under_transaction_self/codex_rerun_logs/rerun_20261128_151920.log`。实算 SHA-256 为 `bf0cde5abbbb0b5952aee05251933ac769ade84a5846d8431a55d18c3684105c`，与 `backtest_results.md:8` 一致。结果文件记录原始运行目录及日志路径。本副本中归档的两份日志与结果文件所录日志正文逐字节一致。

## 数字核对

结果文件的完整日志代码块与复跑日志逐字节一致。策略和 SPY 基准各期的指标也分别与 `RESULTS_JSON` 一致。策略样本内 348 笔、样本外 354 笔，合计 702 笔，与结果文件所列全样本笔数一致。有正名义换手的模拟再平衡计为一笔，正式入口要求样本内外均至少有一笔（`strategy.py:247`、`strategy.py:291`、`strategy.py:328`）。以下逐字摘自复跑日志。

```text
SECOND_ORDER_BAND_SESSIONS: 497
IS: {"cagr": 0.05830670392037174, "ann_vol": 0.12178651948810128, "sharpe": 0.5266339943436827, "sharpe_excess": 0.5112667772169825, "max_drawdown": -0.20036131336958218, "total_return": 0.6652792827677134, "turnover": 5.033230910818112, "n_trades": 348}
BENCHMARK SPY BUY_AND_HOLD IS: {"cagr": 0.0702428067106946, "ann_vol": 0.2132004492349217, "sharpe": 0.4250197746359551, "sharpe_excess": 0.4146658931977292, "max_drawdown": -0.5244220707420835, "total_return": 0.8421317096563437, "turnover": 0.11104183262771736, "n_trades": 1}
OOS: {"cagr": 0.08645669417107849, "ann_vol": 0.12985208753987204, "sharpe": 0.7059013466620672, "sharpe_excess": 0.5337349872054568, "max_drawdown": -0.2380067957808516, "total_return": 1.1095301114781768, "turnover": 4.5927664277707425, "n_trades": 354}
BENCHMARK SPY BUY_AND_HOLD OOS: {"cagr": 0.1501730146769742, "ann_vol": 0.18481310733502943, "sharpe": 0.8520820863900198, "sharpe_excess": 0.7309996879012369, "max_drawdown": -0.3372273754869102, "total_return": 2.5236546429915085, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.07229146863260483, "ann_vol": 0.12586855045510706, "sharpe": 0.6187776679746173, "sharpe_excess": 0.5226430092427011, "max_drawdown": -0.23800679578085215, "total_return": 2.512956791019278, "turnover": 4.812965173896476, "n_trades": 702}
BENCHMARK SPY BUY_AND_HOLD FULL: {"cagr": 0.10949442553382283, "ann_vol": 0.19951702012721212, "sharpe": 0.6215422872795218, "sharpe_excess": 0.5594885948094179, "max_drawdown": -0.5244220707420835, "total_return": 5.491035951732525, "turnover": 0.05551247206803147, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
```

样本外策略的 CAGR 和两种夏普均低于 SPY 买入持有，最大回撤较浅（复跑日志第 12、13 行）。

## 主要问题

1. **中**　基金选择与样本分割均为回顾式。SPY 和 BIL 是事后选定的存续基金。代码设置固定切点，六项变体只使用样本内数据，正式配置连续模拟并按日期统计，样本外承接样本内持仓。日志和代码能确认这次运行的切片方式。说明文档中关于参数预先设定的说法，缺少能确认历史设定时间的记录。样本外指标应按历史留出样本解读（`config.yaml:2`、`config.yaml:9`、`strategy.py:295`、`strategy.py:315`、`strategy.py:326`、`README.md:35`、`README.md:47`、`README.md:48`）。
2. **中**　正式运行仅留存抓取时的历史数据版本。DTB3 固定滞后按观察日推算可用日，无法覆盖未记录的迟发或后续修订。Yahoo 行情和公司行动也采用一次抓取的历史版本，缓存中的分配记录没有公告时刻。抽查所及没有发现值被提前采用，逐日历史可用性仍未核定（`strategy.py:73`、`strategy.py:97`、`strategy.py:150`、`strategy.py:156`、`README.md:52`）。
3. **中**　开盘模拟假设可以观察开盘价后立即按该价计量成交，再按固定比例扣费。模型省略了竞价、订单深度和结算。除息分配在开盘即计入旧持仓并按开盘价再投，实际派息和再投资时点可能不同。上述假设已披露，可能影响绩效和除息日调仓金额（`strategy.py:135`、`strategy.py:211`、`strategy.py:237`、`README.md:50`）。
4. **低**　稳健性变体的 `execution` 合并允许写入 `rate_publication_lag_days`，但市场只按主配置准备一次，该变体字段会被静默忽略。现有六项变体均未设置该字段，正式结果不受此缺陷影响（`strategy.py:311`、`strategy.py:318`、`strategy.py:261`、`config.yaml:22`）。

## 数据与滞后

- 策略仅使用免费公开数据。SPY 与 BIL 来自 Yahoo Finance 的公开日线和公司行动，代码只放行两个 Yahoo chart 地址前缀的 GET 请求并禁用重定向。DTB3 来自 FRED 公开 CSV，作为计息现金的收益率代理。BIL 仅在绩效统计中充当超额收益参考。检查策略入口及数据读取路径，无 CRSP、WRDS、PERMNO、加密货币请求、付费数据 API、券商 API 或下单代码（`strategy.py:39`、`strategy.py:58`、`strategy.py:61`、`strategy.py:72`、`strategy.py:109`、`strategy.py:270`）。[Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/SLN2311.html) · [FRED DTB3](https://fred.stlouisfed.org/series/DTB3)
- 收盘区间使用截至该收盘的 SPY 总回报和已加发布缓冲的 DTB3，整体滞后一交易日供开盘使用。DTB3 以观察日加七个日历日为可用日，从已有记录中向过去匹配，现金计息再滞后一交易日。H.15 资料显示样本早期为周报加日更，后期按工作日发布。抽查 2020-08-19 的 DTB3，ALFRED 在 2020-08-25 的历史快照已与本地缓存值一致，早于代码的 2020-08-26 可用日（`config.yaml:18`、`config.yaml:19`、`strategy.py:156`、`strategy.py:161`、`strategy.py:166`、`strategy.py:184`、`strategy.py:266`、`data_cache/fred_DTB3_2006-05-01_2025-12-31.csv:3735`）。[H.15 发布说明](https://www.federalreserve.gov/releases/h15/about.htm) · [H.15 历史周报](https://www.federalreserve.gov/releases/H15/20160926/) · [ALFRED 对应历史快照](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DTB3&cosd=2020-08-18&coed=2020-08-21&vintage_date=2020-08-25)
- 单边成本 5 bps、滑点 2 bps，按开盘成交名义金额合并扣除。买入占用含费现金，卖出收到扣费净额。基准从首日开盘全仓买入并支付同样摩擦。普通夏普使用零参考收益，超额夏普使用策略与 BIL 的日回报差及其波动率（`config.yaml:20`、`config.yaml:21`、`strategy.py:218`、`strategy.py:221`、`strategy.py:257`、`strategy.py:279`、`strategy.py:284`、`strategy.py:330`、`README.md:23`、`README.md:25`）。
- 论文示例二的偏好参数与配置一致。实现保留推论 7.3 的成本三分之一次方半宽与三分之二次方平移项，省略线性及更高阶项。滚动估计、权重端点、二阶项启用条件和开盘再平衡是日频适配，README 已披露。文中的连续交易和联合消费属于原论文设定，代码以历史敞口和计息现金模拟收益（`strategy.py:184`、`strategy.py:194`、`strategy.py:237`、`README.md:9`、`README.md:49`）。[论文 v1，示例二及推论 7.3](https://arxiv.org/html/2402.08387v1#S7.Thmcorollary3)

## 第二遍：滞后与幸存者偏差

- 单独从成交函数反查输入。开盘再平衡使用已滞后的区间、当日开盘价和前收盘估值。没有信号当日收盘成交，也没有用成交日收盘价参与当日成交。价格严格检查有效性，行情与 BIL 对齐时未补值，DTB3 只在发布缓冲后沿用旧观测。漂移和方差仅由向后滚动窗口内的 SPY 已实现收益估计，无未来标签或全样本估计。BIL 仅在模拟成交完成后进入统计。剩余时点风险是抓取版本与历史可用版本之间的差异（`strategy.py:129`、`strategy.py:135`、`strategy.py:148`、`strategy.py:156`、`strategy.py:184`、`strategy.py:237`、`strategy.py:244`、`strategy.py:266`、`strategy.py:273`）。
- SPY 于 1993-01-22 成立，早于预热期。BIL 于 2007-05-25 成立，缓存从 2007-05-30 起有记录，评估从 2008-01-02 起，两只基金在评估期的行情日期集合一致。未使用成立前补价，也未将今日指数成分回填到历史，SPY 输入直接取基金当期历史行情。两只 ETF 的代码在样本起点均已可识别，固定标的规则可按当时已知的代码逐日运行。选择存续基金本身带有事后偏差，程序没有退市或替换规则，无法据此推断包含退市基金的历史基金池效果（`config.yaml:2`、`config.yaml:7`、`config.yaml:8`、`strategy.py:58`、`strategy.py:146`、`strategy.py:274`、`README.md:47`）。[发行方 SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [发行方 BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日先按“当日开盘价加当日对旧持仓的分配，再除以上一交易日收盘价”更新风险敞口，并计入隔夜现金利息。用这个开盘组合的权重与滞后区间确定目标，再根据开盘市值、现金、费率和费后目标权重求买卖名义金额及剩余头寸。模型使用连续金额，等价份额变动以带方向的成交金额除以当日开盘价。成交日收盘价仅在成交后通过日内收益重估头寸，因此改变当日有效收盘价不会改变该日的开盘成交金额或等价份额（`strategy.py:135`、`strategy.py:136`、`strategy.py:166`、`strategy.py:211`、`strategy.py:218`、`strategy.py:221`、`strategy.py:237`、`strategy.py:241`、`strategy.py:244`、`strategy.py:266`）。

## 参数敏感性

主配置为 252 个交易日的窗口、风险厌恶 2.0、跨期替代弹性 0.25、时间偏好率 0.10、启用不交易区间、信号滞后一交易日、利率缓冲七个日历日、单边成本 5 bps 和滑点 2 bps（`config.yaml:11`、`config.yaml:17`）。以下只比较正式日志的样本内结果。正式配置加六项样本内变体合计七组，本审查未另跑探针、调参或搜索样本外结果（`strategy.py:315`、`strategy.py:324`、`codex_rerun_logs/rerun_20261128_151920.log:16`）。

- **窗口是已测参数中最敏感的一项。** 基准样本内 CAGR 5.83%，最大回撤 −20.04%。210 日窗口对应 4.60% 和 −29.93%，294 日对应 6.12% 和 −19.72%。滚动均值进入目标权重的分子，权重会在端点截断，故所测窗口变化可以显著改变持仓和回撤（复跑日志第 1、2、10 行，`strategy.py:184`、`strategy.py:187`、`strategy.py:189`）。
- **局部风险厌恶和摩擦变化也有影响。** 风险厌恶改为 1.75 和 2.25 后，样本内 CAGR 分别为 6.08% 和 5.64%。成本和滑点同时加倍，CAGR 为 5.50%，与正式配置相比同时改变了费用扣除和区间。取消区间后，年化换手由 5.03 升至 6.04，成交笔数由 348 升至 411，CAGR 为 5.72%。现有对照支持区间在该样本内降低换手，收益差幅较小（复跑日志第 3 至 6 行及第 10 行，`strategy.py:191`、`strategy.py:197`、`strategy.py:257`）。
- **偏好参数与滞后长度缺少变体证据。** 跨期替代弹性和时间偏好率通过二阶平移发挥作用，触发条件及接近权重端点时的切换可造成边界跳变。正式日志记录 497 个开盘区间使用二阶项。日志未检验这些参数、信号滞后或利率滞后的敏感性，也未提供样本外变体证据（复跑日志第 9 行，`strategy.py:199`、`strategy.py:203`、`config.yaml:22`）。

## 建议

1. 用带发布日期和历史版本的公开利率档案做时点抽检，尤其覆盖节假日和补发日。若增加利率滞后变体，应按该变体重建市场输入，或显式拒绝变体覆盖该字段。
2. 后续研究预先固定基金选择规则、样本切点及参数，保留自参数冻结之日起的前瞻评估期。按样本内证据检查窗口范围、二阶项和更保守的开盘摩擦，并保持样本外留出。
