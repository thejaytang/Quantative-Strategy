# REVIEW（Codex 自审）— 939_block_diagonal_idiosyncratic_covariance

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话独立于编写会话，未编写或修改策略。
- 审查时间：2026-11-28 13:35:22 CET (Europe/Oslo)
- 结论：PASS
- 复跑：编排器记录的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/939_block_diagonal_idiosyncratic_covariance_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 13:11:53 CET（Europe/Oslo），耗时 37 秒，退出码 0。复用日志为 `/workspace/codex_runs/quant_burn/review_runs/939_block_diagonal_idiosyncratic_covariance_self/codex_rerun_logs/rerun_20261128_133152.log`，实算 SHA-256 为 `356caa22b5ffbe8015d2d0f8847b0f89d7d6ae66bb4874fd7461276891548a44`。哈希、日志正文和绩效数字均与 `backtest_results.md` 一致。该文档的命令、日志路径与日志首行的警告仍指向原目录（`backtest_results.md:5`、`backtest_results.md:7`、`backtest_results.md:15`）。本会话以编排器提供的记录列示运行目录，复用指定的已回测日志，未启动新回测。

## 数字核对

`backtest_results.md:15–34` 与指定日志逐字节一致。`RESULTS_JSON` 的样本内、样本外、全样本和全样本基准值与对应明细行一致。样本内 954 笔加样本外 914 笔等于全样本 1,868 笔，与 `backtest_results.md:9` 一致。代码以有实际模拟买卖金额的标的计数，并对全样本零成交报错（`strategy.py:208–221`、`strategy.py:328–330`）。

```text
ROBUSTNESS (IS only)
  pca_3: {"cagr": 0.025739794440674535, "ann_vol": 0.0301931972276687, "sharpe": 0.8568530982359704, "sharpe_excess": 0.7513707618693102, "max_drawdown": -0.06781994829664795, "total_return": 0.19422247135598347, "turnover": 1.0247052785332447, "n_trades": 935}
  pca_5: {"cagr": 0.023902747234623378, "ann_vol": 0.02995446106129769, "sharpe": 0.8035932148894132, "sharpe_excess": 0.6974385069194508, "max_drawdown": -0.0679450373769267, "total_return": 0.179364690615615, "turnover": 0.9251225812564381, "n_trades": 889}
  cutoff_0.8: {"cagr": 0.024463009251274315, "ann_vol": 0.029894993896693117, "sharpe": 0.8234324737464298, "sharpe_excess": 0.7170749179256596, "max_drawdown": -0.06785525156805061, "total_return": 0.1838791298721949, "turnover": 0.9050439108677866, "n_trades": 954}
  cutoff_1.2: {"cagr": 0.02445984309958882, "ann_vol": 0.029888648604935855, "sharpe": 0.8234976525342487, "sharpe_excess": 0.7170929066180634, "max_drawdown": -0.06778007115434825, "total_return": 0.18385357634168265, "turnover": 0.9472543988344014, "n_trades": 955}
  diagonal_residual: {"cagr": 0.025773731572132474, "ann_vol": 0.030235225045222795, "sharpe": 0.8567979448897647, "sharpe_excess": 0.7517137367966602, "max_drawdown": -0.0683552688142568, "total_return": 0.19449845178458447, "turnover": 0.8303852165729676, "n_trades": 975}
BENCHMARK: monthly equal weight in the same ETF universe, net of the same costs
STRATEGY IS: {"cagr": 0.024541780309230488, "ann_vol": 0.029894703077087373, "sharpe": 0.8260125348557972, "sharpe_excess": 0.7195963361091278, "max_drawdown": -0.06775313137097405, "total_return": 0.18451503130480962, "turnover": 0.9432272350811107, "n_trades": 954}
BENCHMARK IS: {"cagr": 0.051695591705823496, "ann_vol": 0.09213134893517894, "sharpe": 0.5932288029451298, "sharpe_excess": 0.5586207777874618, "max_drawdown": -0.16460981960109855, "total_return": 0.42194537682079214, "turnover": 0.4433897927361624, "n_trades": 2520}
STRATEGY OOS: {"cagr": 0.029112945731937234, "ann_vol": 0.05240489040866793, "sharpe": 0.5738663008067545, "sharpe_excess": 0.09138317363688468, "max_drawdown": -0.14180474463494763, "total_return": 0.2219219436230635, "turnover": 1.0297403058822017, "n_trades": 914}
BENCHMARK OOS: {"cagr": 0.10594039466209249, "ann_vol": 0.13343303159456127, "sharpe": 0.8219100896133081, "sharpe_excess": 0.6323220550206854, "max_drawdown": -0.2758478837124039, "total_return": 1.0203559589948386, "turnover": 0.361536464794975, "n_trades": 2520}
STRATEGY FULL: {"cagr": 0.026824819314120063, "ann_vol": 0.04265553235787848, "sharpe": 0.6419659659968647, "sharpe_excess": 0.30854960267641907, "max_drawdown": -0.14180474463494752, "total_return": 0.4473849093027078, "turnover": 0.9864837704816563, "n_trades": 1868}
BENCHMARK FULL: {"cagr": 0.07847699917778517, "ann_vol": 0.11465403337667106, "sharpe": 0.7166120543615919, "sharpe_excess": 0.5924561493523179, "max_drawdown": -0.27584788371240376, "total_return": 1.8728358154250304, "turnover": 0.40246312876556867, "n_trades": 5040}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **严重度 高｜事后固定资产池。** 配置直接锁定现有历史记录完整的 30 只基金，文档明确承认事后选择。基准使用同一池，样本内外的相对表现均以该池为条件。源码未提供可按历史日期重建、包含退市基金的候选池。`config.yaml:2–32`、`strategy.py:274–276`、`strategy.py:332–334`、`README.md:48`。
2. **严重度 中｜公司行动的可用时间与现金到账。** 代码按除息日读回顾快照，并在该日开盘成交之后将分配计入现金。后续调仓可用这笔钱，可能早于实际派息。快照只有抓取时间，无法逐笔核实首次公告、入库时刻或后续修订。缺失分配按零处理。`strategy.py:78–85`、`strategy.py:104–109`、`strategy.py:231–236`、`README.md:41`、`README.md:50–51`。
3. **严重度 中｜成交模型简化。** 每笔买卖按成交额扣交易费 5 基点和滑点 5 基点，卖出减收、买入加付，和文档一致。开盘单价直接成交、碎份额和卖款即时可用均已披露。模型未计入成交量限制、变动价差、市场冲击或结算延迟。`config.yaml:43–44`、`strategy.py:199–221`、`strategy.py:288–290`、`README.md:28`、`README.md:50`。
4. **严重度 低｜退化协方差。** 在全部资产的窗口收益恒为零时，样本矩阵和按其迹计算的对角正则项均为零。优化器按对角均值缩放会除以零。官方样本的日志无此错误。`strategy.py:113–121`、`strategy.py:143–150`。
5. **严重度 低｜缓存与读取版本。** 缓存键区分标的和请求日期，日志只记录缓存的抓取时间，未记录输入 CSV 的内容哈希。复跑日志还报出 `float_precision` 参数弃用警告，退出码为 0。`strategy.py:44–47`、`strategy.py:78–85`、`strategy.py:292–294`、`backtest_results.md:15–17`。

## 数据与滞后

- 唯一行情来源是 yfinance 访问的 Yahoo Finance 免费公开日线和公司行动。读取路径为同一来源的本地 CSV。复跑日志的抓取时间与缓存头、配置请求与缓存键均吻合。BIL 仅用于超额夏普；未发现 CRSP、WRDS、PERMNO、加密货币抓取、付费数据接口、券商接口或实际下单路径。`strategy.py:38–86`、`strategy.py:242–255`、`strategy.py:272–303`、`config.yaml:2–34`。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/) · [Yahoo Finance 公开历史行情说明](https://help.yahoo.com/kb/SLN2311.html)
- 默认月末交易日收盘计算信号，下一交易日开盘成交。样本内为 2012-01-03 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。五个变体在样本内停止，默认组合连续模拟后分段计分，样本外接续既有持仓和现金。执行代码中没有依据样本外绩效选参的分支。切分边界为回顾性设定。`config.yaml:35–55`、`strategy.py:169–195`、`strategy.py:263–268`、`strategy.py:308–328`、`README.md:26`、`README.md:48`。
- 实现与 README 描述的改编一致。论文式（24）的残差距离用于平均连接聚类，代码固定 PCA 阶数和剪树阈值，保留未收缩的共同成分特征值，并采用 Ledoit–Wolf 等方差对角目标。原论文使用 Bai–Ng 定阶、共同成分特征值收缩、窗口内交叉验证和块内常相关目标。README 披露了这些差异及个股样本与本资产池的差别。`strategy.py:113–145`、`config.yaml:38–41`、`README.md:9–13`、`README.md:49`。[论文第 3–5 节](https://arxiv.org/html/2407.03781#S3) · [Ledoit–Wolf 实现文档](https://scikit-learn.org/stable/modules/generated/sklearn.covariance.ledoit_wolf.html)

## 第二遍：滞后与幸存者偏差

- 沿行情、月度日程、信号切片、PCA 与优化、模拟成交重新读码。日收益由当日收盘及当日分配相对前收盘计算，含信号日收盘的切片在 `signal + 1` 停止。成交索引严格晚于信号日。开收盘报价缺失或无效时中止，无前向或后向填充，也无以未来收益为标签或用全期拟合参数的步骤。全期日期索引只用于排定交易日和限定区间。`strategy.py:90–109`、`strategy.py:169–195`、`strategy.py:292–303`、`strategy.py:323–326`。
- 财报和宏观数据的发布滞后不适用。历史公司行动按事件日期入表，首次可得时间及事后修订仍无法重建。成交当日分配在开盘换仓后才入账。Open/Close 采用同一拆股口径，价格和每份分配一致缩放时，收益和成交金额保持一致，份额按该口径表示。`strategy.py:52–63`、`strategy.py:94–109`、`strategy.py:231–236`、`strategy.py:296`、`README.md:41–42`、`README.md:51`。
- 配置内标的在缓存中自预热首条记录起到回测结束均有有效开收盘价，代码未填造上市前或退市后报价。程序没有按当时已知的上市、退市或清算信息增删基金的规则，缺价会令整次运行中止。未发现借用当前指数成分股名录的路径。历史上可以持有这些基金，但事后挑定存续名单的过程无法仅凭当时可知信息重建。`config.yaml:2–36`、`strategy.py:94–102`、`strategy.py:274–276`、`strategy.py:299–303`、`README.md:48`。

## 成交数量检查

**PASS。** `simulate` 将开盘价、原持仓、开盘前现金、滞后目标权重及费率传给 `fill_at_open`（`strategy.py:228–235`）。成交函数先用开盘价计算持仓市值，加现金得开盘组合价值，再解计入双边费用后的目标余额，按卖出所得和可用现金确定买卖金额，最后按同一开盘价换算份额（`strategy.py:199–221`）。当日收盘价只在成交后用于估值，收盘净值不传入下笔成交求解（`strategy.py:234–238`）。因此买卖金额、成交份额和目标剩余市值均未用到成交日收盘价或之后的价格。

## 参数敏感性

- 主参数为 252 个交易日窗口、4 个主成分、聚类截断 1.0、单只权重上限 15%、按月调仓并滞后 1 个交易日、每侧 5 基点交易费和 5 基点滑点，以及固定资产池。官方日志共计 6 个策略参数组合，包含 5 个只跑样本内的对照。`config.yaml:2–55`、`strategy.py:169–179`、`strategy.py:307–327`。
- 已测邻域内，截断 0.8 和 1.2 的样本内夏普约为 0.8234 和 0.8235，默认约为 0.8260。主成分取 3 或 5 时，样本内夏普约为 0.8569 和 0.8036，因子阶数的影响较明显。对角残差对照的样本内夏普约为 0.8568，年化双边换手约为 0.8304，默认约为 0.9432。默认组合波动略低，但日志没有显示分块对样本内夏普或换手的增益。`backtest_results.md:21–27`。
- 默认配置的样本外年化波动约为 5.24%，低于等权的 13.34%，但超额夏普约为 0.091，低于样本内的 0.720 和样本外等权的 0.632。等权对照可以衡量整体配置差异，无法归因于分块本身。现有日志也不足以判断窗口长度、权重上限、成本、执行滞后或股票池变动下的敏感性。分块结构和权重可能在残差关系变化时跳变。仅据既有日志和代码判断，未新增探测、改参或用样本外结果选参。`backtest_results.md:27–30`、`strategy.py:123–145`、`strategy.py:148–166`。

## 建议

1. 将结果解释为事后固定资产池上的历史模拟。后续若需评估基金选择偏差，按历史上市和退市记录重建当日候选池，并记录候选规则及其生效时间。
2. 保存输入快照的 SHA-256 和依赖版本，并统一文档中运行命令、工作目录和日志的记录口径。后续用带可得时间和实际派息日的记录检验分配处理。
3. 如需检验分块的增量价值，预先规定样本内的选参规则与同约束消融对照。当前日志足以完成本次核对。
