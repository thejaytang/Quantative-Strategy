# REVIEW（Codex 自审）— 453_relief_gated_relative_rotation_for_qqq_d

- 审查人：Codex（codex exec, model_reasoning_effort=high, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 08:05:06 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/453_relief_gated_relative_rotation_for_qqq_d_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 08:03:14 CET（Europe/Oslo）启动，退出码 0，耗时 1 秒。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/453_relief_gated_relative_rotation_for_qqq_d_self/codex_rerun_logs/rerun_20261127_080314.log`，SHA-256 为 `c1594b6b4bf6fe4ce0005c3c1c3565a9d89a7ece9f52355212033c92987bff8d`。与 `backtest_results.md` 一致。

## 数字核对

重算的 SHA-256 与记录一致。`backtest_results.md:15–26` 中的 12 行日志与复跑日志逐字节一致，包括 `RESULTS_JSON`。全样本 `n_trades` 与正文一致。用现有缓存按复跑选出的参数在内存中重算，三个策略区间的指标均与日志一致。全样本 3,497 个会话均有超过计数阈值的模拟建仓或调仓，合计 6,994 个资产成交腿，其中样本外 196 个。成交腿按资产计数（`strategy.py:174–188`）。

```text
DATA_FETCHED_AT: 2026-11-27T06:52:00.726802+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True, ETF split- and distribution-adjusted closes
PARAM_COMBOS_TRIED: 64
IS_LAMBDAS: (0.25, 0.25, 1.0) (fit through 2026-07-08)
Date Range: 2013-01-02 to 2026-11-25
IS: {"cagr": 0.16679956590062806, "ann_vol": 0.17232810867392595, "sharpe": 0.9818564453423485, "sharpe_excess": 0.8881626089075463, "max_drawdown": -0.2924379933209589, "total_return": 7.0103578933456525, "turnover": 4.496105953908541, "n_trades": 6798}
OOS: {"cagr": -0.17564448945276323, "ann_vol": 0.20151270946854336, "sharpe": -0.8573656856772425, "sharpe_excess": -1.0394875710104845, "max_drawdown": -0.1262414743678334, "total_return": -0.07236339289085314, "turnover": 2.9719349842586738, "n_trades": 196}
FULL: {"cagr": 0.15549467026024777, "ann_vol": 0.17324944648429552, "sharpe": 0.9213192295449398, "sharpe_excess": 0.8248149155529859, "max_drawdown": -0.2924379933209589, "total_return": 6.430701217913139, "turnover": 4.453392555273799, "n_trades": 6994}
BENCHMARK (QQQ buy and hold, IS): {"cagr": 0.20244884441831035, "ann_vol": 0.2084973090565298, "sharpe": 0.9890089151030351, "sharpe_excess": 0.9115843998803282, "max_drawdown": -0.351187237854629, "total_return": 11.02115098523444, "turnover": 0.07413945278022947, "n_trades": 1}
BENCHMARK (QQQ buy and hold, OOS): {"cagr": -0.28565214799016503, "ann_vol": 0.2725603126642845, "sharpe": -1.0967797361949296, "sharpe_excess": -1.2312482465979282, "max_drawdown": -0.19904953042554363, "total_return": -0.12262122836976419, "turnover": 0.0, "n_trades": 0}
BENCHMARK (QQQ buy and hold, FULL): {"cagr": 0.1850284709945187, "ann_vol": 0.21062372479854466, "sharpe": 0.9118133422255453, "sharpe_excess": 0.8324409274023239, "max_drawdown": -0.351187237854629, "total_return": 9.547102685006596, "turnover": 0.07206176722905348, "n_trades": 1}
```

## 主要问题

1. **中｜选参后回算样本内**（`strategy.py:211–226`、`strategy.py:255–275`、`README.md:18`）。择优考察 64 组参数在末 756 个训练收益会话的表现，评分窗口为 2023-07-03 至 2026-07-08，候选组合在评分前已用更早历史递推持仓。最终参数随后用于回算 2013 年以来的路径，样本内及全样本指标含事后选参。样本外收益未参与选参，首日承接 2026-07-09 收盘仓位。该仓位沿用了回算路径的平滑状态，独立起仓时首笔成本和初始持仓会不同。
2. **中｜样本外证据有限**（`config.yaml:14–15`、`README.md:18`、`README.md:32`）。论文 ETF 样本截至 2026-07-02，arXiv v1 提交于 2026-07-07。本地样本外覆盖 2026-07-10 至 2026-11-25，共 98 个会话，累计收益约 −7.24%，同期 QQQ 约 −12.26%。现有资料可确认代码按日期隔离了选参收益，无法确认实现细节是在查看这段行情前冻结的。固定选用长期存续的 ETF 仍有幸存者和标的选择偏差，论文的全局筛选也影响本地样本内结果。[论文表 2](https://arxiv.org/html/2607.06117#S3.T2) · [arXiv 版本记录](https://arxiv.org/abs/2607.06117)
3. **低｜部分论文差异可进一步列明**（`strategy.py:22–36`、`strategy.py:149–162`、`strategy.py:175–187`、`README.md:14–28`）。核对论文表 10、12、22 的因子与方向，以及式（7）的映射系数，均与代码一致。README 已披露数据源、窗口和一次性选参等差异。按论文式（19）至（20）的日标记，滞后权重直接乘当日收益。本实现在执行日收盘更新持仓，以旧权重结算当日资产收益，使用漂移后权重计换手，并额外计 2 bps 滑点。比较论文结果时还应注意当前报告只提供 QQQ 基准。[论文正文](https://arxiv.org/html/2607.06117)
4. **低｜成本已披露，金额为模型估计**（`config.yaml:20–21`、`strategy.py:175–187`、`strategy.py:243–246`、`README.md:27–28`）。以买卖两腿的名义换手乘以 10 bps 手续费与 2 bps 滑点之和，首日全额建仓计费。调仓名义金额按扣费前净值估算，成交价假定为收盘参考价，滑点固定。全样本双边年化换手约 445.34%，假设的滑点会影响结果。
5. **低｜缓存完整性检查有缺口**（`strategy.py:58–86`、`strategy.py:88–114`、`strategy.py:128–131`、`README.md:24`）。行情检查覆盖首末日期、重复日期和无效值，缺少中间交易日的日历检查。FRED 前向填充无最长陈旧期限，可能掩盖内部断档。日志的 `DATA_FETCHED_AT` 来自两份缓存中较新的文件修改时间，无法据此确定数据版本或每条记录的发布时间。

## 数据与滞后

- 数据入口仅为 Yahoo Finance 公开历史行情（经 `yfinance` 获取 QQQ、DIA、SPY、HYG、SHY、BIL、`^VIX`）与 FRED 公开 CSV（`DGS10`），均可免费访问。ETF 收益使用复权收盘价，BIL 用作超额夏普的现金代理。复跑复用了随副本提供的两份缓存。代码及配置未发现 CRSP、WRDS、PERMNO、付费数据接口、加密货币数据获取、券商接口或订单代码（`config.yaml:2–10`、`strategy.py:54–114`、`strategy.py:248–267`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/) · [FRED DGS10](https://fred.stlouisfed.org/series/DGS10)
- ETF 信号在第 `t` 日收盘计算，扩展均值及标准差只用截至上一会话的值。目标权重经 `shift(1)` 后在 `t+1` 收盘用于调仓，当日计调仓成本，首段资产收益记入 `t+2`。截去样本外行情后，截至 2026-07-09 的目标序列相同。另用简化收益序列检查，修改某日调仓目标只从下一会话起改变资产收益暴露。未发现同日收盘信号按同日收盘价成交（`strategy.py:117–121`、`strategy.py:159–188`、`config.yaml:17`）。
- `^VIX` 在进入信号前额外滞后 1 个股票交易日。Cboe 的常规时段公布时间可至美东 16:15。`DGS10` 按观测日期前向对齐后再滞后 3 个股票交易日。FRED 页面显示 2026-11-24 的观测于 2026-11-25 美东 16:16 更新，符合采用保守滞后的理由。固定滞后只能缓冲常规发布延迟。缓存缺少历史首次发布时刻和当时版本，仍有例外延迟及事后修订风险（`strategy.py:88–114`、`strategy.py:128–131`、`config.yaml:18–19`）。[Cboe VIX 方法](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf) · [美联储 H.15](https://www.federalreserve.gov/releases/h15/) · [FRED DGS10](https://fred.stlouisfed.org/series/DGS10)

## 建议

- 在结果表明确标注样本内及全样本含事后选参。补报从选参后独立起仓并计首笔成本的样本外结果，记录规则冻结时间并延长样本外跟踪。
- 用 ALFRED 当时可得的版本和发布时间检查利率输入，补查缺失交易日、前向填充长度及缓存校验和。[ALFRED DGS10](https://alfred.stlouisfed.org/series?seid=DGS10)
- 补列同区间、同成本口径的 DIA 和固定 50/50 基准，报告不同滑点假设下的结果，并在 README 说明与论文式（20）的收益归属差异。
