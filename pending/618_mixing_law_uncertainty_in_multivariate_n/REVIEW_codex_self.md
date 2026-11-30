# REVIEW（Codex 自审）— 618_mixing_law_uncertainty_in_multivariate_n

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-27 18:36:01 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器提供的官方复跑。所报命令为 `cd /workspace/codex_runs/quant_burn/review_runs/618_mixing_law_uncertainty_in_multivariate_n_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-27 18:31:34 CET 开始，退出码 0，耗时 57 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/618_mixing_law_uncertainty_in_multivariate_n_self/codex_rerun_logs/rerun_20261127_183245.log`，实算 SHA-256 为 `21dfbe18bdbaabc2d553b373dd3296d5b589c65a16da337212846b2446ed3f64`，与 `backtest_results.md:8` 相同，记载指标一致。本会话未另行运行策略。

## 数字核对

`backtest_results.md:15–34` 的日志块与给定日志逐字节相同。分别解析策略和 SPY 的 IS、OOS、全样本六行指标，所有字段均与日志第 20 行的 `RESULTS_JSON` 对应字段一致。`backtest_results.md:9` 的全样本 302 笔由 IS 196 笔和 OOS 106 笔构成。日志还单列 225 笔行业 ETF 成交。代码按 ETF 的实际模拟名义金额变动计数，并要求官方样本至少有一笔行业 ETF 成交（`strategy.py:290–317`、`strategy.py:426–433`）。

```text
EXECUTION: close signal, open fill +1 session(s); 5 bps cost + 5 bps slippage per side; excess Sharpe versus BIL
ROBUSTNESS (IS only; fixed official parameters)
  lookback=210 | {"cagr": 0.0167081884828848, "ann_vol": 0.004575741705370002, "sharpe": 3.623706549965085, "sharpe_excess": 0.07871965432123774, "max_drawdown": -0.004112916893829532, "total_return": 0.06838595882970955, "turnover": 0.4017290153114258, "n_trades": 209}
  lookback=294 | {"cagr": 0.01662380894167237, "ann_vol": 0.004671945121890126, "sharpe": 3.5314173712410053, "sharpe_excess": 0.05543202227987295, "max_drawdown": -0.005360431368458984, "total_return": 0.06803203278095071, "turnover": 0.38206628697066797, "n_trades": 195}
  cost=10 bps, slippage=10 bps | {"cagr": 0.016691738896827957, "ann_vol": 0.004609107744560204, "sharpe": 3.5939968390336743, "sharpe_excess": 0.07370914791613807, "max_drawdown": -0.0040305893616499056, "total_return": 0.0683169549114544, "turnover": 0.39937813277893836, "n_trades": 196}
OFFICIAL 已回测 | 2020-01-02 to 2026-06-01 | OOS from 2024-01-01
MODEL_DIAGNOSTICS: 78 signals; retained laws min/median/max 1/3/3; EM iteration limits 1/234; sector ETF fills 225
  IS strategy | {"cagr": 0.01709788173781357, "ann_vol": 0.004521900221542239, "sharpe": 3.7515515966929427, "sharpe_excess": 0.18192452451450886, "max_drawdown": -0.003969773348048045, "total_return": 0.07002164959246726, "turnover": 0.39965592632264324, "n_trades": 196}
  IS SPY buy and hold | {"cagr": 0.11474024885318101, "ann_vol": 0.22241766205934582, "sharpe": 0.60021880822055, "sharpe_excess": 0.5269264534891196, "max_drawdown": -0.3368918857462414, "total_return": 0.5428380248112388, "turnover": 0.2502467711215224, "n_trades": 1}
  OOS strategy | {"cagr": 0.04561917184249187, "ann_vol": 0.0022412508897015535, "sharpe": 19.906595252016803, "sharpe_excess": 1.2080927588624615, "max_drawdown": -0.00010875503598595238, "total_return": 0.1130428036770672, "turnover": 0.06390030808528463, "n_trades": 106}
  OOS SPY buy and hold | {"cagr": 0.2159763809244768, "ann_vol": 0.15019769030073898, "sharpe": 1.3769675344203174, "sharpe_excess": 1.0822892889202012, "max_drawdown": -0.17809124317159408, "total_return": 0.599144597586609, "turnover": 0.0, "n_trades": 0}
  FULL strategy | {"cagr": 0.027716475410941355, "ann_vol": 0.0039192254890752665, "sharpe": 6.978033127210677, "sharpe_excess": 0.20722155765939987, "max_drawdown": -0.003969773348048045, "total_return": 0.19097989685755934, "turnover": 0.27356520687285935, "n_trades": 302}
  FULL SPY buy and hold | {"cagr": 0.15173080487062474, "ann_vol": 0.19836422446812296, "sharpe": 0.8118064950646343, "sharpe_excess": 0.6768444948460793, "max_drawdown": -0.3368918857462414, "total_return": 1.467221092328081, "turnover": 0.15626831269289354, "n_trades": 1}
LOOK_AHEAD_CHECK: month-end information stops at signal close; fill shares use later open; no external releases; split-restated prices and ex-date accruals to prior positions; robustness ends in IS and the official OOS rolls forward with fixed settings
PARAM_COMBOS_TRIED: 4
```

## 主要问题

1. **中｜OOS 是回溯切分。** IS 和 OOS 按日期切分，三个替代设定的目标与绩效计算止于 IS。正式 OOS 承接仓位，按固定配置用已发生的数据滚动重估。论文于 2026-07-21 提交，晚于回测终点 2026-06-01。代码可证明本次执行的时间切分，所给材料无法证明研究设计及默认参数在历史 OOS 开始前已经确定。`config.yaml:6–10`、`strategy.py:348–353`、`strategy.py:403–423`、`README.md:36–41`。[arXiv 提交记录](https://arxiv.org/abs/2607.18813)
2. **中｜除息日提前释放现金。** 旧仓在除息日收盘确认分派并直接增加现金。若实际付款更晚，下一次换仓可能提前动用尚未到账的金额。除息日当天的开盘成交不会使用该笔现金。README 已披露结算简化，官方日志未量化其影响。`strategy.py:308–319`、`README.md:32`。
3. **低｜缓存命中跳过完整性校验。** 本次只读检查确认缓存有全部标的的开盘、收盘与分派字段，日期有序且唯一，字段数值有限，价格为正，缓存获取时间与日志一致。读取缓存时直接返回，下载分支才检查覆盖范围与行情值，且未逐日核对交易所日历。若缓存缺少全体标的的同一交易日，月末信号和顺延成交可能随面板错位。`strategy.py:34–68`、`strategy.py:258–273`、`strategy.py:388–391`。
4. **低｜运行路径记载有差异。** `backtest_results.md:5–7` 记载的是原目录命令及日志位置，给定日志第 1 行的 Pandas 弃用警告也显示原目录下的脚本路径。报告顶部的副本命令来自编排器说明。日志一致性由字节比对及 SHA-256 确认，路径差异本身不构成结果不符。警告对应缓存读取的 `float_precision` 参数（`strategy.py:43`）。

论文与 README 的核心方法描述相符。实现保留共同风险方向、按留出密度筛选混合律、在 CPT 下包络上选择敞口。README 已说明滚动行业 ETF、三个混合律、有限积分网格及省略论文的行列式约束、非参数估计和区间最优性证书。论文使用固定无风险利率与训练均值、协方差构造方向。本策略改用近 63 日 BIL 收益和收缩后的协方差求多头方向。README 所述「较新的 30% 只用于」密度比较适用于行业收益，其中同时段的 BIL 收益进入 BIL 均值。`README.md:13–19`、`strategy.py:92–168`、`strategy.py:180–189`、`strategy.py:225–255`。[论文第 3–5 节](https://arxiv.org/html/2607.18813)

## 数据与滞后

- 唯一行情来源是免费公开的 Yahoo Finance 日线及公司行动，经 `yfinance.download` 获取或读取该下载快照。请求限于九只行业 ETF、BIL、SPY 的行情与分派字段。执行路径中无 CRSP、WRDS、PERMNO、加密货币取数、付费接口、经纪商接口或真实下单逻辑。`config.yaml:2–4`、`strategy.py:34–80`、`strategy.py:299–325`、`strategy.py:356–390`。[yfinance 官方文档](https://ranaroussi.github.io/yfinance/index.html)
- 月末收盘形成目标权重，滞后一交易日开盘撮合。单边成本 5 bp、滑点 5 bp 均按买卖成交额收取，通过扣减现金入账。分数份额、开盘成交价和固定比例费用见 README。SPY 基准首日开盘买入，使用同一收费函数，分派进入现金。`config.yaml:12–15`、`strategy.py:258–296`、`strategy.py:299–319`、`strategy.py:419–421`、`README.md:30–32`。

## 第二遍：滞后与幸存者偏差

- **信号和标签。** 从收益构造重新追到成交日期。每个收益使用当日收盘、当日分派和前一日收盘，训练与滚动留出窗口均止于信号日。留出的行业收益只用于当时模型比较，成交日及以后的收益只进入后续评估或更晚的信号。月份切换通过相邻日期确定，只读取下一行日期，未读取该行行情。按配置在下一交易日开盘成交，代码拒绝零滞后。`strategy.py:238–255`、`strategy.py:258–273`、`strategy.py:363–369`、`strategy.py:388–390`、`config.yaml:13`。
- **行情、分派与发布时点。** 行情无前向填充或向后填充，唯一的零填充用于缺失的资本利得分派字段。拆股重述在价格、每份分派与份额使用同一口径时属于单位转换。信号没有宏观、财报或指数成分等带发布滞后的输入，使用截至信号日收盘的行情与除息信息。历史快照未保留逐笔公布与供应商修订时间。除息日分派在开盘成交之后入账，实际付款日的现金滞后没有建模。`strategy.py:40–68`、`strategy.py:308–319`、`strategy.py:388–390`、`README.md:32`。
- **基金池及成分。** 固定名单与 2013 年 SEC 文件列出的九只 Select Sector SPDR 完全吻合。BIL 和 SPY 在预热前已经成立。本次缓存从预热起点至回测终点均包含这批标的，未见成立前回填或样本内退市标的被跳过。模拟使用当时 ETF 的市场行情，没有用现今指数成分重建历史权重。固定池规则在样本开始时可执行。结论只覆盖这一预先可识别的产品组。代码对下载面板中缺失标的报错，未实现退市清算或替换。`config.yaml:2–10`、`strategy.py:53–68`、`strategy.py:360–362`、`strategy.py:388–390`、`README.md:29`。[SEC 2013 年基金文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312513026152/d459553d485bpos.htm) · [BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [SPY 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)

## 成交数量检查

**PASS。** 模拟先以成交日开盘价乘旧份额得到开盘持仓市值，加上当时账面现金。二分求解扣除成本和滑点后的目标名义金额，买卖金额为目标名义金额减原开盘市值，目标份额为目标名义金额除以同一开盘价。BIL 剩余目标权重在信号日定好，其金额和份额也用同一开盘求解。成交日收盘价只在成交后用于估值，成交日分派也在成交后才加入现金。没有成交日收盘价或更晚行情进入数量计算的路径。撮合假定可按组成资产各自的开盘价完成整篮子换仓。`strategy.py:251–255`、`strategy.py:279–296`、`strategy.py:299–323`。

## 参数敏感性

- **主要参数。** 基准为 252 日窗口、70% 训练份额、63 日 BIL 均值、10% 协方差收缩。混合模型由 Gamma、逆 Gamma、对数正态组成，受节点数、尺度截断、方差边界与 EM 停止条件约束。模型筛选用 5 日循环块、4,000 次配对抽样与 95% 区间。CPT 使用 5% 年化参考收益、两侧曲率 0.88、损失厌恶 2.25、概率加权指数 0.61 和 0.69，并由固定 Sobol 情景和有限敞口网格求解。执行参数包括信号滞后及单边费用和滑点。`config.yaml:12–46`、`strategy.py:198–255`。
- **官方 IS 证据。** 210 日、294 日和单边成本与滑点各 10 bp 的三项替代设定，CAGR 均略低于默认配置，且相对 BIL 的超额夏普从默认的 `0.18192452451450886` 降至 `0.07871965432123774`、`0.05543202227987295`、`0.07370914791613807`。绝对收益的变化较小，相对 BIL 的优势对窗口和费用更敏感。官方 OOS 的普通夏普使用组合原始日收益，相对 BIL 的超额夏普衡量的是另一口径。极低的组合波动会推高普通夏普，日志未报告风险敞口路径。`codex_rerun_logs/rerun_20261127_183245.log:6–16`、`strategy.py:328–344`、`strategy.py:403–423`。
- **尚未覆盖的敏感性。** 模型保留数的最小值、中位数、最大值为 `1/3/3`，触及 EM 迭代上限为 `1/234`。较短的留出期、模型筛选阈值、混合尺度尾部近似、CPT 参考收益和损失厌恶，都可能改变下包络或使最优敞口切换。日志没有提供这些参数的对照，无法判定敞口或超额收益对它们是否稳定。本审查仅用既有日志与代码判断，未做额外探测或选参。`codex_rerun_logs/rerun_20261127_183245.log:11`、`strategy.py:120–177`、`strategy.py:198–255`。

## 建议

1. 将 OOS 标为回溯样本外切分，保留给定官方日志的哈希，后续同时记录实际运行目录和行情缓存摘要。
2. 后续研究优先加入 BIL 持有对照和月度行业风险敞口。用样本内预先约定的少量检查评估 CPT 参考收益、损失厌恶及分派到账假设，保留本次官方参数与结果。
