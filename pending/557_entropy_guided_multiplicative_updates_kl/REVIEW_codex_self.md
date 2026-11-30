# REVIEW（Codex 自审）— 557_entropy_guided_multiplicative_updates_kl

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写此策略副本。
- 审查时间：2026-11-27 10:19:00 CET（Europe/Oslo）
- 结论：FAIL
- 复跑：复用编排器在字节副本上的已回测记录。本会话未再次运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/557_entropy_guided_multiplicative_updates_kl_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-27 10:15:50 CET（Europe/Oslo），退出码 0，耗时 1 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/557_entropy_guided_multiplicative_updates_kl_self/codex_rerun_logs/rerun_20261127_101555.log`，实算 SHA-256 为 `070e235eae8ffb63d7eeef3a03035a2932139c4e50248297672559401ef3bade`，与给定值一致。`backtest_results.md:5–8` 的命令和日志路径指向原目录，数值及日志正文与指定复跑一致。

## 数字核对

`backtest_results.md:15–32` 的整个日志块与指定复跑日志逐字节一致，副本中的 `logs/run_20261127_101550.log` 也相同。报告第 9 行的全样本成交计数与 `RESULTS_JSON` 一致。策略和 SPY 的三段指标逐项与 JSON 一致，五项样本内检查和参数组数也一致。策略确实模拟了调仓，样本内 660 笔、样本外 792 笔，合计 1452 笔。代码按发生非微小净头寸变化的资产计数（`strategy.py:23`、`strategy.py:224–229`、`strategy.py:249–250`）。以下为日志原文。

```text
Execution at close after 1 session(s) | cost 3 bps plus slippage 5 bps per side | excess Sharpe reference BIL
OFFICIAL 557_entropy_guided_multiplicative_updates_kl | 2015-01-02 to 2025-12-31 | IS cutoff 2019-12-31 | lookback_sessions=252, tilt_fraction=0.4
  IS strategy | {"cagr": 0.10124552255595276, "ann_vol": 0.13119018253388623, "sharpe": 0.8009649299273169, "sharpe_excess": 0.7336063067248887, "max_drawdown": -0.2084087067073639, "total_return": 0.6184092963466312, "turnover": 2.9328159684792228, "n_trades": 660}
  IS SPY buy and hold | {"cagr": 0.11573860369176892, "ann_vol": 0.13422261403455202, "sharpe": 0.8833290951149998, "sharpe_excess": 0.8175431456383346, "max_drawdown": -0.19348934220420755, "total_return": 0.7275666760471697, "turnover": 0.9992006394884093, "n_trades": 1}
  OOS strategy | {"cagr": 0.11791988768941253, "ann_vol": 0.20969018869894285, "sharpe": 0.6369925115564978, "sharpe_excess": 0.5121176472723846, "max_drawdown": -0.3706208390273411, "total_return": 0.9484787337794403, "turnover": 3.059095694762441, "n_trades": 792}
  OOS SPY buy and hold | {"cagr": 0.15034299904604786, "ann_vol": 0.20744344538604956, "sharpe": 0.7793242237354663, "sharpe_excess": 0.6530928329365586, "max_drawdown": -0.3371727532114974, "total_return": 1.312057383966588, "turnover": 0.0, "n_trades": 0}
  FULL strategy | {"cagr": 0.11030517300873877, "ann_vol": 0.1782971676506446, "sharpe": 0.676469089428272, "sharpe_excess": 0.5738572241579801, "max_drawdown": -0.3706208390273409, "total_return": 2.1534360964823525, "turnover": 5.991911663241664, "n_trades": 1452}
  FULL SPY buy and hold | {"cagr": 0.1344735336902041, "ann_vol": 0.17789324477584348, "sharpe": 0.79858070860083, "sharpe_excess": 0.6957546758367708, "max_drawdown": -0.3371727532114972, "total_return": 2.994233289649487, "turnover": 0.9992006394884093, "n_trades": 1}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **高**　成交数量依赖成交日收盘价。回测先用当日收盘到收盘收益重估组合，再反解当日收盘的调仓量与费用，使成交后的权重恰好等于目标。信号滞后一日仍无法在成交前确定数量。这一项直接触发 FAIL（`strategy.py:207–229`、`strategy.py:311–312`、`README.md:20–22`）。
2. **中**　固定 ETF 池有留存和事后选池风险，且与候选条目的资产池有实质差异。`README.md:13–16` 已披露以 ETF 代替历史标普 500 市值前 50 只股票。代码直接采用配置中的固定名单，要求整个区间有完整报价，缺价即报错，无退市清算处理。对 C174 的比较以 README 所述口径为限（`config.yaml:2–7`、`strategy.py:51–63`、`strategy.py:263–272`、`backtest_results.md:4`）。
3. **中**　样本外属于历史留出。代码按 2019-12-31 切分连续净值，样本内为 2015-01-02 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31，跨界沿用原持仓。正式参数直接来自配置，稳健性分支只读样本内切片，未见程序按样本外结果选参。论文于 2025-10-28 首次提交，且现有材料无法证明参数与资产池在查看样本外数据前已锁定（`config.yaml:9–17`、`strategy.py:254–259`、`strategy.py:321–339`、`README.md:15`）。[arXiv 提交记录](https://arxiv.org/abs/2510.24607)
4. **低**　交易日校验只检查日期覆盖、重复、较长日期间隔及单元格有效性。若某个交易日的整行缺失且未触发间隔阈值，代码仍可能通过校验，并改变月末识别或滞后对应的实际交易日。此处是校验缺口，无证据表明指定回测因这一缺口受影响（`strategy.py:51–63`、`strategy.py:182–190`）。
5. **低**　求解器只在每轮更新前检查收敛，若最后一次允许的牛顿更新刚好达到容差，仍会抛出超出迭代上限异常。指定日志无此报错（`strategy.py:149–178`）。

论文 v2 的等式约束、指数倾斜、对偶梯度、加权协方差与 Armijo 回溯均可在代码中对应。论文算法 1 建议按需加对角正则并用 Cholesky，代码每轮都加正则并使用通用线性求解。滚动 OLS、等权先验和目标倾斜幅度是 README 已披露的本地实证设计（`README.md:5–9`、`strategy.py:112–178`）。[论文 v2 第 3.1、4.1 节](https://arxiv.org/html/2510.24607v2)

## 数据与滞后

- 行情来源仅为 Yahoo Finance 经 `yfinance` 免费公开取得的 ETF 日线，以及同源本地缓存。缓存表头与配置一致，抓取时戳与日志一致。代码未使用 CRSP、WRDS、PERMNO、付费行情接口、加密货币数据、券商接口或真实订单代码（`config.yaml:2–7`、`strategy.py:66–109`、`strategy.py:263–272`、`strategy.py:311–319`）。[yfinance 官方文档](https://ranaroussi.github.io/yfinance/index.html)
- 收益采用拆分和分配调整后的收盘序列。信号使用 SPY、IWM 和 MTUM 的已收盘报价，BIL 的同日回报只用于事后计算超额夏普（`strategy.py:86–92`、`strategy.py:112–118`、`strategy.py:233–246`、`strategy.py:311–314`）。代码没有财报、宏观数据或成分公告等另需发布日期对齐的输入。缓存记录整批下载时间，无法重建逐日行情发布时刻或历史修订版本（`strategy.py:74–79`、`README.md:14,20,30`）。
- 单边费用 3 bps 加滑点 5 bps，通过自融资方程按买卖模拟金额扣除，含首次建仓。SPY 同日建仓并按同一费率计费。滑点体现为固定金额费率，未按价差、流动性或订单规模变化（`config.yaml:25–28`、`strategy.py:46–48`、`strategy.py:207–229`、`strategy.py:330–335`、`README.md:21–22,30`）。

## 第二遍：滞后与幸存者偏差

- **信号、标签和估值**　重新沿报价到成交路径检查。`pct_change(fill_method=None)` 与缺价拒绝逻辑均无前填、后填或插值（`strategy.py:51–63`、`strategy.py:311–314`）。月末信号窗口止于当日，OLS 和横截面标准化仅使用该窗内当期或历史收益，无未来收益标签。目标放在下一交易日执行，成交日原持仓先计收盘收益，下一段收益才使用新权重。因此没有信号日同收盘成交，也没有发现单独的发布滞后遗漏。仍须区分历史复权修订风险，以及明确进入成交数量计算的成交日收盘信息（`strategy.py:112–125`、`strategy.py:181–199`、`strategy.py:211–229`、`strategy.py:286–287`、`config.yaml:26`）。
- **名单、成立与退市**　复核发行人资料，九只行业 ETF、MDY、IJR、SPY、IWM、MTUM 和 BIL 均早于预热起点 2013-05-01 成立，最晚成立的 MTUM 也已于 2013-04-16 成立，未见成立前回填。历史指数成分由 ETF 当时的实际报价间接体现，代码未读取今天的指数成员或用事后市值排名筛选。固定名单在当时可以手工指定，但无带日期的纳入规则或事前锁定记录。对全期完整报价的要求也没有覆盖会退市或清算的替代基金，因此留存与事后选池风险仍在（`config.yaml:2–13`、`strategy.py:51–63`、`strategy.py:263–268`、`README.md:13–16`）。[State Street 原九只行业 ETF 资料](https://www.ssga.com/library-content/pdfs/etf/us/target-a-lower-cost-of-ownership-with-sector-etfs.pdf)、[MDY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-midcap-400-etf-trust-mdy)、[SPY](https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-sp-500-etf-trust-spy)、[BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[iShares 基金清单（IJR、IWM）](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf)、[MTUM](https://www.ishares.com/us/products/251614/ishares-msci-usa-momentum-factor-etf)

## 成交数量检查

**FAIL。** 在成交日 D，`returns` 已含 D 日收盘价（`strategy.py:311–312`）。`gross_growth` 和漂移后的 `weights` 因此取决于 D 日收盘（`strategy.py:211–213`）。`brentq` 再用这些权重解出扣费后余额比例 `remaining`，净成交金额等于成交前组合价值乘以 `remaining × target − weights`，最后强制令 `weights = target`（`strategy.py:217–229`）。即使不显式保存股数，保持信号、前收和当日开盘不变，只改变 D 日收盘价，通常也会改变再平衡的净成交金额和隐含股数。该路径未用前收或当日开盘预先锁定数量。

## 参数敏感性

- 主要参数为月末再平衡、252 个交易日回看、40% 倾斜、1 个交易日信号滞后、单边费用 3 bps 与滑点 5 bps。等权先验、固定 ETF 池与因子代理也会影响结果。求解器容差、回溯和迭代上限属于数值控制项（`config.yaml:2–7,15–33`、`strategy.py:142–178,181–199`）。
- 复用日志含 1 组正式设定和 5 组单因素样本内检查。回看期改为 210 或 294 日，倾斜改为 30% 或 50%，以及费用与滑点同时翻倍。五个变体的样本内 CAGR 约为 10.02%–10.17%，超额夏普约为 0.727–0.734，默认约为 10.12% 和 0.734。倾斜从 30% 改到 50% 时，累计换手约从 2.680 升到 3.196。费用和滑点翻倍时，CAGR 约从 10.12% 降到 10.07%（`codex_rerun_logs/rerun_20261127_101555.log:4–11,17`、`strategy.py:289–309,321–328`）。
- 已测范围内样本内收益对单因素变化较小，换手对倾斜更敏感。现有检查未覆盖滞后、因子代理、资产池、参数交互或无倾斜的同池基线，且沿用有问题的成交数量模型。风格暴露接近共线时，目标方向及权重对估计误差更敏感，秩不足时会中止（`strategy.py:118–139,158–178,196–201`）。正式策略样本外 CAGR 约 11.79%、超额夏普约 0.512，低于同期 SPY 的 15.03% 和 0.653（`codex_rerun_logs/rerun_20261127_101555.log:13–14`）。本会话未新增试跑、参数网格或选参。

## 建议

1. 用前收或成交日开盘锁定股数和现金预算。收盘执行时用固定股数与实际成交价计算名义额及费用，记录剩余现金与成交后实际权重。用仅改变成交日收盘价的用例检查指令数量确实固定。
2. 修复数量逻辑后，保持原参数重跑相同的样本切分，更新报告及日志。以同池等权作为对照来判断倾斜效果。若要恢复 C174 所述股票策略，须先取得逐时点成分和市值资料并处理退市收益。保留 ETF 代理时，应记录资产池锁定日期及后续停牌、退市或清算的处理规则。
