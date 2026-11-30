# REVIEW（Codex 自审）— 698_dependency_network_based_portfolio_desig

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话与策略编写会话分开。
- 审查时间：2026-11-27 19:19:19 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/698_dependency_network_based_portfolio_desig_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-27 19:16:14 CET（Europe/Oslo），退出码 0，耗时 2 秒。复用官方复跑日志，本会话未启动第二次全样本运行。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/698_dependency_network_based_portfolio_desig_self/codex_rerun_logs/rerun_20261127_191626.log`。实算 SHA-256 为 `1764f04e11caa11d9cd8a0d2fe30a47616349bff5847c3e2a4dfdf7bbc4d9ec1`，与 `backtest_results.md:8` 一致。

## 数字核对

`backtest_results.md:15–31` 的日志块与复跑日志逐字节一致，与结果页所列的全样本成交数也一致（`backtest_results.md:9`）。策略和 SPY 的样本内、样本外及全样本指标共六行，均与最后一行 `RESULTS_JSON` 对应字段一致。结果页列的是原目录命令及日志路径（`backtest_results.md:5–7`），本审查记录的是编排器提供的副本运行命令及复用日志路径。

```text
IS {"cagr": 0.15119909329247982, "ann_vol": 0.22262653896221551, "sharpe": 0.7438734241978602, "sharpe_excess": 0.6311296381342153, "max_drawdown": -0.34665799666539565, "total_return": 1.1888196621940637, "turnover": 10.404257090509548, "n_trades": 463}
BENCHMARK SPY IS {"cagr": 0.144381535411493, "ann_vol": 0.2127918215334391, "sharpe": 0.7405940997500383, "sharpe_excess": 0.6225638677210555, "max_drawdown": -0.33717263923504415, "total_return": 1.1176706318011616, "turnover": 0.17956366030545776, "n_trades": 1}
OOS {"cagr": 0.18689972016395928, "ann_vol": 0.1455944638600556, "sharpe": 1.2499097665520094, "sharpe_excess": 0.994103500250051, "max_drawdown": -0.09267308428415799, "total_return": 0.2388466030092118, "turnover": 11.731054473695131, "n_trades": 109}
BENCHMARK SPY OOS {"cagr": 0.16616839409891382, "ann_vol": 0.12490383846201197, "sharpe": 1.293387326326113, "sharpe_excess": 0.994410692339314, "max_drawdown": -0.0888497553162475, "total_return": 0.21185757974600783, "turnover": 0.0, "n_trades": 0}
FULL {"cagr": 0.15766731149403745, "ann_vol": 0.21057908731860342, "sharpe": 0.8006964504747742, "sharpe_excess": 0.6709397679265398, "max_drawdown": -0.34665799666539565, "total_return": 1.7116118031088892, "turnover": 10.647670704780637, "n_trades": 572}
BENCHMARK SPY FULL {"cagr": 0.14834782800532476, "ann_vol": 0.19955735339601705, "sharpe": 0.79334714738778, "sharpe_excess": 0.6563132139318225, "max_drawdown": -0.33717263923504415, "total_return": 1.5663152065537456, "turnover": 0.1466209969413231, "n_trades": 1}
PARAM_COMBOS_TRIED: 7
```

代码先更新现金和持仓，再按标的及成交日统计超过阈值的成交。样本内 463 笔、样本外 109 笔，共 572 笔模拟成交（`strategy.py:187–218`、`strategy.py:234–235`、`strategy.py:307–314`）。

## 主要问题

1. **中｜开盘成交与现金分配假设。** 按各标的日线开盘价同时估值、确定数量并成交，允许小数份额及开盘卖出资金立即用于买入。固定费用和滑点已披露并逐边扣除，但开盘价的同时可得性、成交容量和动态冲击未建模。除息因子以昨收减当日分配为基准，合成总回报份额近似除息再投资，和实际付款日现金流、分拆证券的处理会有差异（`README.md:25–26`、`strategy.py:96–105`、`strategy.py:187–204`、`strategy.py:273–274`）。
2. **中｜停牌、退市和交易日历覆盖。** 对已返回日期上的缺报价标的程序会中止，缺少停牌期间持仓和退市结算规则。日期校验只查顺序、唯一性和首尾覆盖，若所有标的同时整行缺失，日历缺口可被漏检，并影响月末信号或次月首个成交日。官方缓存包含配置的全部标的，未发现基于事后存续静默删股的执行路径（`strategy.py:38–51`、`strategy.py:166–183`、`strategy.py:269–278`、`README.md:38`）。
3. **中｜样本外优势口径有限。** 样本外年化收益高于 SPY，波动和最大回撤幅度也更大，普通及超额夏普均略低于 SPY。代码实现了按日期隔离的历史留出段，补充试验只在样本内。现有材料未给出样本外数据揭晓前冻结完整研究规格的记录（`README.md:24、30、34`、`strategy.py:239–244`、`strategy.py:289–312`、`codex_rerun_logs/rerun_20261127_191626.log:12–13`）。
4. **低｜扰动检查缺少留档。** README 记载了扰动成交日收盘价和扰动样本外数据两项检查，复用日志与所附脚本未收录这两项检查的运行证据。本次按代码数据流审查相关因果关系（`README.md:33–34`、`strategy.py:278–326`、`codex_rerun_logs/rerun_20261127_191626.log:1–17`）。
5. **低｜成对 VAR 的数值边界。** 拟合直接求解正规方程，奇异窗口会在残差方差检查之前抛错，近共线窗口也可能使边排序不稳定。官方默认运行正常结束（`strategy.py:108–122`）。

## 数据与滞后

- 行情和现金分配仅来自免费的 Yahoo Finance 公开历史数据，经 yfinance 获取或读取同源缓存。缓存时间戳与日志首行一致，开盘、收盘、现金分配三类字段均包含配置的 28 只股票及 SPY、BIL。股票池依据公开的 SEC 申报；代码无 CRSP、WRDS、PERMNO、付费接口或加密货币行情入口。执行函数只更新本地回测现金和持仓，无券商接口或真实订单（`config.yaml:3–12`、`strategy.py:54–93`、`strategy.py:187–218`、`strategy.py:265–287`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/index.html) · [SEC 申报索引](https://www.sec.gov/Archives/edgar/data/884394/000119312519302203/0001193125-19-302203-index.htm)
- 2019 年日线用于预热。样本内为 2020-01-02 至 2025-07-31，样本外为 2025-08-01 至 2026-10-30。主规格及 SPY 基准跨切点延续持仓，先模拟后分段统计。BIL 日收益只用于计算超额夏普。手续费和滑点各为每边 5 bps，合计每边 10 bps，按开盘成交额从现金扣减，SPY 初次买入用相同费率（`config.yaml:7–12、22–26`、`README.md:24–26`、`strategy.py:187–204、221–244、273–274、283–312`）。
- 论文对照与 README 的基础规格描述一致。实现保留成对 VAR(1)、120 日窗口、10 日分解、最小生成树度数前五与历史 VaR 倒数配权。相对论文，采用明确的广义冲击和行归一化、较小的历史固定股票池、月度开盘调仓、SPY 总回报口径及 VaR 下限。ARIMA、NNAR 和 AllAgree 属于论文的其他规格（`README.md:7–13`、`strategy.py:108–183、307–309`）。[论文第 3–5 节及表 1](https://arxiv.org/pdf/2507.20039)

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 从月初成交行向前扣减一个交易行，默认信号窗口截至上月末收盘，之后用次月首个交易日开盘成交。VAR 的响应和预测变量均取自该历史窗口，FEVD 的预测期通过估计的转移矩阵推演。样本内变体的信号及成交输入在切点截断。未发现同收盘成交、用未来实现收益作标签或全样本拟合后回填（`config.yaml:23–24`、`strategy.py:108–131、166–183、211–215、289–308`）。
- **行情与发布滞后。** 收益计算显式关闭填充，缺报价报错。`fill_value=1.0` 只初始化首日调整因子。成交日开盘调整使用此前累计因子、昨收以及当日已生效的现金分配，无当日或未来收盘价依赖。财务和宏观发布数据未进入模型。Yahoo 为事后下载快照，历史修订及复杂公司行动的当时可得版本无法从该缓存逐笔追溯（`strategy.py:38–51、68–79、96–105、278–287`、`README.md:32–38`）。[Yahoo 复权说明](https://in.help.yahoo.com/kb/adjusted-close-sln28256.html)
- **名单与 ETF。** 从 SPY 的 2019-09-30 投资明细筛选持仓市值至少 20 亿美元的股类，按发行人保留金额最高的一类，重建的 28 只股票与配置完全一致。申报于 2019-11-27 公开，早于首个信号日 2019-12-31 和首个开盘成交日 2020-01-02。申报中的 Facebook A 类股按同一股类映射为 Yahoo 的连续代码 META。名单可在首个信号前确定，无需样本末指数成分或未来行情。SPY 和 BIL 均于预热前成立，缓存中覆盖所需日期，分别用于基准和统计，全样本未见成立前补价或中途退市替换。长期缺失风险见主要问题第 2 项（`config.yaml:3–12`、`strategy.py:38–51、175–183、269–287、309`、`README.md:23–24、38`）。[SPY 投资明细](https://www.sec.gov/Archives/edgar/data/884394/000119312519302203/d818891dn30d.htm) · [SEC 申报索引](https://www.sec.gov/Archives/edgar/data/884394/000119312519302203/0001193125-19-302203-index.htm) · [Meta 股票代码变更公告](https://investor.atmeta.com/investor-news/press-release-details/2022/Meta-Platforms-Inc.-to-Change-Ticker-Symbol-to-META-on-June-9/default.aspx) · [SPY 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 旧持仓按成交日开盘价估值，加现金得到开盘组合价值。目标金额与当前金额的差决定卖额和初始买额，卖出扣费后的现金约束买额。新份额由调整后的持仓金额除以同一开盘价。开盘复权因子只依赖截至开盘已生效的分配与前收盘。调用方在调仓函数返回后才用当日收盘价估值。成交数量、买卖金额及剩余现金均无成交日收盘或更晚价格依赖（`strategy.py:96–105、187–204、211–217`）。

## 参数敏感性

主参数为固定股票池及持仓市值门槛、120 日收益窗、10 日 GFEVD、MST 度数前五、历史 VaR 左尾 5% 分位和 0.001 下限、月度调仓、1 个交易日滞后、每边 5 bps 费用加 5 bps 滑点。官方日志共 7 组，包括主规格及 6 个单项样本内变体。本审查沿用这些记录，未新增探测、调参或搜寻样本外结果（`config.yaml:3–32`、`strategy.py:289–310`）。

- **窗口较敏感。** 样本内主规格年化收益 15.12%，100 日为 17.83%，140 日为 15.85%。对应最大回撤分别为 −34.67%、−32.68%、−36.35%。窗口改变后收益和回撤的排序不同，未据此选取新参数（`codex_rerun_logs/rerun_20261127_191626.log:4–5、10`）。
- **FEVD 期数在已测范围内平稳。** 8、10、12 日的样本内全部已报指标完全一致。变体结果只支持这一窄范围的判断（`codex_rerun_logs/rerun_20261127_191626.log:6–7、10`）。
- **边定义和成本会改变结论。** 绝对相关性树的样本内年化收益为 12.83%，费用与滑点翻倍后为 13.93%，两者均低于 SPY 的 14.44%。主规格样本内年化换手约为 10.40 倍，按买卖双边合计。持仓数、VaR 分位及下限、调仓频率、执行滞后和股票池门槛均无单项试验记录（`codex_rerun_logs/rerun_20261127_191626.log:3–11`、`strategy.py:202–204、234、289–305`）。

## 建议

- 归档历史股票池的提取规则、股类映射及两项扰动检查的输入与输出，方便后续复核。
- 继续研究时预先冻结规格，按交易所日历查验行情，并对停牌、退市、分拆和开盘成交限制写明处理规则。评估结果时同时保留扣费后收益、换手、回撤和夏普，参数比较继续限定在样本内。
