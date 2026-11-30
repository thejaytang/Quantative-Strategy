# REVIEW（Codex 自审）— 993_a_tale_of_tail_covariances_and_diversifi

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 20:44:50 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方复跑，本会话未重新运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/993_a_tale_of_tail_covariances_and_diversifi_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。交接记录的开始时间为 2026-11-28 20:05:19 CET（Europe/Oslo），耗时 1 秒，退出码 0。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/993_a_tale_of_tail_covariances_and_diversifi_self/codex_rerun_logs/rerun_20261128_200547.log`。实算 SHA-256 为 `79292d167d6978b8433d715395f5d49c5b8933a436eeffbc40a7a61e4f65bb7b`，与 `backtest_results.md:8` 一致，日志正文与结果文件逐字节相同。路径记载差异见下文。

## 数字核对

`backtest_results.md:15` 起的整段日志、副本中的 `logs/run_20261128_200519.log` 与官方复跑日志逐字节一致。日志内 `RESULTS_JSON` 与分行指标一致。IS 267 笔、OOS 458 笔，合计全样本 725 笔，与 `backtest_results.md:9` 一致。成交计数来自超过数值阈值的单标的模拟买卖，成交后会更新持仓和现金，两段都通过代码的非零成交断言（`strategy.py:189`、`strategy.py:198`、`strategy.py:219`、`strategy.py:307`）。

```text
PARAM_COMBOS_TRIED: 5
IS: {"cagr": 0.013819640598035088, "ann_vol": 0.0602295588370124, "sharpe": 0.25798357842742553, "sharpe_excess": 0.18309172066141202, "max_drawdown": -0.1124564184827741, "total_return": 0.05637751440225203, "turnover": 2.1827972949889123, "n_trades": 267}
OOS: {"cagr": 0.04798753365219399, "ann_vol": 0.08601177189445243, "sharpe": 0.5880321772563358, "sharpe_excess": 0.2954115029775535, "max_drawdown": -0.19434933675852706, "total_return": 0.4036496827151925, "turnover": 1.4725461241834261, "n_trades": 458}
FULL: {"cagr": 0.03569955594741514, "ann_vol": 0.07781872316053405, "sharpe": 0.48972260130617784, "sharpe_excess": 0.2607804972790655, "max_drawdown": -0.19434933675852617, "total_return": 0.4827839629182078, "turnover": 1.7252750743605016, "n_trades": 725}
BENCHMARK: {"name": "monthly_equal_weight", "cagr": 0.06725766912491249, "ann_vol": 0.10830317245871543, "sharpe": 0.6554231429050711, "sharpe_excess": 0.4907828055206419, "max_drawdown": -0.22989308804372743, "total_return": 1.0771532971230422, "turnover": 0.4057962339205285, "n_trades": 1215}
TAIL IS: {"bottom_5pct_mean": -0.008768185432467011, "top_5pct_mean": 0.008157496662770436}
TAIL OOS: {"bottom_5pct_mean": -0.012486184921676625, "top_5pct_mean": 0.011745904590623942}
TAIL FULL: {"bottom_5pct_mean": -0.011399712220000762, "top_5pct_mean": 0.010753066458736154}
TAIL BENCHMARK: {"bottom_5pct_mean": -0.01591420130135787, "top_5pct_mean": 0.014554604795672941}
```

## 主要问题

1. **中｜固定池有幸存者偏差。** 基金池使用事后选定的持续存续标的。代码要求各基金覆盖同一份日历及样本首尾，缺少上市、退市和替换规则。结果的适用范围是这组基金的历史组合（`config.yaml:2`、`strategy.py:92`、`strategy.py:98`、`README.md:25`）。
2. **中｜开盘成交与除息均有模拟假设。** 使用各标的当日开盘报价计算数量并按开盘估算成交。README 已披露分数份额、固定滑点，以及未建模的竞价容量、市场冲击、税费和未成交。除息乘数将分配隐含再投资于旧仓，未单独记录应收、付款日或再投资成交。这些假设会影响开盘资金和收益（`strategy.py:104`、`strategy.py:180`、`strategy.py:216`、`README.md:31`、`README.md:55`）。
3. **中｜尾部目标的增量效果证据有限。** 论文式（10）的混合矩结构与代码的 ETF 四阶切片相符。README 列明了滚动约束优化对原文 Russell 3000、白化、ICA 和熵分析的替换。全样本相对等权的下尾损失较小，同时上尾均值、波动和 Sharpe 也较低。日志仅报告等权的全段结果，普通最小方差对照仅有 IS，因此现有对照无法把下尾变化归因于四阶目标（`strategy.py:117`、`strategy.py:304`、`README.md:9`、`README.md:11`、`codex_rerun_logs/rerun_20261128_200547.log:6`、`codex_rerun_logs/rerun_20261128_200547.log:11`、`codex_rerun_logs/rerun_20261128_200547.log:12`、`codex_rerun_logs/rerun_20261128_200547.log:15`、`codex_rerun_logs/rerun_20261128_200547.log:16`）。[论文第 4、6 节](https://arxiv.org/html/2302.13646v1)
4. **低｜回测记录的路径不同。** `backtest_results.md:5` 和 `backtest_results.md:7` 列原目录命令和日志路径，交接记录列审查副本路径。标准输出不含工作目录。两份本地日志与结果文件内嵌正文完全一致，哈希及指标一致。`backtest_results.md:4` 记载的审查文件名也与本次交付的 `REVIEW_OUT.md` 不同。

## 数据与滞后

- 数据入口仅为本地 Yahoo CSV 和缓存缺失时的免费公开 Yahoo Finance 日线及分配，经 `yfinance` 获取。策略没有 CRSP、WRDS、PERMNO、加密资产数据请求、付费数据接口、券商连接或下单代码。BIL 仅进入超额 Sharpe 的绩效计算，模拟现金不计息（`strategy.py:37`、`strategy.py:52`、`strategy.py:207`、`strategy.py:227`、`strategy.py:274`、`strategy.py:284`、`README.md:22`）。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance#download-market-data-from-yahoo-finances-api)
- 官方配置在月末交易日收盘后确定目标权重，下一交易日开盘执行。佣金和滑点各 5 bps，每笔买入或卖出的金额同时承担两项，合计单边 10 bps。卖出后才按剩余现金支付买入金额和费用（`config.yaml:16`、`strategy.py:163`、`strategy.py:192`、`strategy.py:207`）。
- IS 截至 2018-09-28，OOS 自 2018-10-01 至 2025-12-31。四个替代规格只在 IS 数据上运行，默认规格的 OOS 沿用 IS 末的持仓，每月继续用已结束的窗口更新。代码中没有依据 OOS 成绩选参的分支，现有材料无法追溯作者在记录前的选参过程。OOS 为历史时间切分，其前段早于论文发表（`config.yaml:5`、`strategy.py:287`、`strategy.py:293`、`strategy.py:302`、`README.md:23`、`README.md:53`）。

## 第二遍：滞后与幸存者偏差

- **时序。** 单独回读了价格整理、目标生成和开盘模拟。窗口截到信号日收盘，下一交易日开盘才执行，代码拒绝小于一交易日的滞后。先完成开盘调仓，再用当天收开比估值。窗口去均值只用窗口内收益，没有未来收益标签或全样本拟合变换。月末由相邻报价行的日期判断，依赖日历完整及月末交易安排事前可知（`strategy.py:119`、`strategy.py:155`、`strategy.py:169`、`strategy.py:215`、`strategy.py:260`）。
- **报价与发布。** 没有前填、后填或补零报价。代码检查各标的日期一致及值有效，共同漏掉的交易日不会触发交叉校验。开盘旧仓估值用前收减当日除息分配作分母，依赖该金额开盘前已公布。缓存仅记录下载时点和除息日，无法核对实际公告时点或后来修订。拆股后价格与分配若同比缩放，比例计算会抵消单位变化。策略无宏观或财报输入，BIL 当日值只用于事后绩效（`strategy.py:68`、`strategy.py:84`、`strategy.py:104`、`strategy.py:114`、`strategy.py:284`、`README.md:30`、`README.md:56`）。
- **基金上市与退市。** 缓存中全部标的自预热起点就有开收盘报价并贯穿期末，未见上市前填值。代码没有引用任何时点的 Russell 3000 或其他指数成分股名单。池中基金当时已存在，但选取规则依赖事后可知的存续状态和完整历史，未模拟样本期间可能遭遇的退市、清盘或替换（`config.yaml:3`、`strategy.py:83`、`strategy.py:92`、`strategy.py:274`、`README.md:25`）。

## 成交数量检查

**PASS。** 成交日旧仓名义金额由上一收盘持仓乘以 `当日开盘价 /（前收盘价 − 当日除息分配）` 得到。求解器以这些开盘金额、已有现金、滞后权重和费率求扣费后组合金额，再算各标的目标金额减旧仓金额，并用卖出后的现金约束买入。代码按金额模拟，隐含份额由开盘价折算。成交日收盘价只在成交完成后通过收开比进入持仓估值及后续信号，未用于求解当日成交金额、隐含份额或目标持仓金额（`strategy.py:104`、`strategy.py:114`、`strategy.py:181`、`strategy.py:188`、`strategy.py:194`、`strategy.py:216`、`strategy.py:220`）。

## 参数敏感性

基准规格为月度调仓、尾部阶数 `k=2`（四阶混合矩）、252 个交易日窗口、单标的目标权重上限 30%、矩阵缩放后正则 0.05、滞后 1 个交易日及佣金与滑点各 5 bps。基金池也是影响结果的固定设定（`config.yaml:2`、`config.yaml:10`、`config.yaml:16`、`strategy.py:123`、`strategy.py:134`）。

- **窗口。** 默认 IS CAGR 为 1.382%，窗口改成 189 或 315 个交易日后分别为 2.365% 和 2.066%，对应超额 Sharpe 为 0.350 和 0.296，高于默认的 0.183。窗口变化对收益和换手有明显影响（`codex_rerun_logs/rerun_20261128_200547.log:4`、`codex_rerun_logs/rerun_20261128_200547.log:5`、`codex_rerun_logs/rerun_20261128_200547.log:9`）。
- **风险目标。** 同约束的最小方差对照 IS CAGR 为 2.847%，超额 Sharpe 为 0.451，最差 5% 日均收益为 −0.810%，均优于默认规格的 1.382%、0.183 和 −0.877%。这组样本内数据不支持四阶目标相对普通方差的增量优势（`codex_rerun_logs/rerun_20261128_200547.log:6`、`codex_rerun_logs/rerun_20261128_200547.log:9`、`codex_rerun_logs/rerun_20261128_200547.log:13`）。
- **摩擦。** 佣金和滑点同时加倍后，IS CAGR 降至 1.161%，超额 Sharpe 降至 0.147。净收益对成本假设敏感。现有日志未改变阶数、正则、权重上限、滞后或基金池。立方项放大极端日的影响，现有结果无法判断这些设定的稳健范围（`config.yaml:20`、`strategy.py:123`、`codex_rerun_logs/rerun_20261128_200547.log:7`、`codex_rerun_logs/rerun_20261128_200547.log:9`）。

敏感性数字均取自复用的官方日志并作四舍五入。本会话未新增探测、选参或 OOS 搜索。

## 建议

- 保留官方参数和时间切分。将已回测结论限定在本固定基金池与开盘成交模型，并在后续报告中单列同期等权及普通最小方差对照，以评估四阶目标的增量效果。
- 如需进一步降低历史假设的影响，先确定当时可用的基金纳入与退出规则，使用事前交易日历，并为除息分配保留公告时间和付款日，区分应收分配与可用现金。
