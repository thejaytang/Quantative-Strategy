# REVIEW（Codex 自审）— 630_self_consistent_adjoint_policy_iteration
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写策略的会话分开。
- 审查时间：2026-11-27 18:49:48 CET (Europe/Oslo)
- 结论：PASS
- 复跑：编排器报告命令为 `cd /workspace/codex_runs/quant_burn/review_runs/630_self_consistent_adjoint_policy_iteration_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 18:40:34 CET（Europe/Oslo），退出码 0，耗时 10 秒。本会话复用该官方日志，未另行运行策略。日志为 `/workspace/codex_runs/quant_burn/review_runs/630_self_consistent_adjoint_policy_iteration_self/codex_rerun_logs/rerun_20261127_184707.log`，实算 SHA-256 为 `6a94c2ccee6bfcd724bdd4b29d67080a5a0f1994a41edb8a6e88f8d308e5925f`，与 `backtest_results.md:8` 一致，日志正文与该文档第 15–28 行逐字一致。

## 数字核对

样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。样本内 191 次、样本外 133 次、全样本 324 次模拟成交，与 `backtest_results.md:9,24–28` 一致。代码按调仓时成交金额超过成交前资产价值阈值的标的计次，并要求两段均有成交（`strategy.py:255–262,293–294,371–372`）。以下为官方日志原文。

```text
DATA_FETCHED_AT: 2026-11-27T17:37:32+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close
ROBUSTNESS (IS only)
  lookback_100: {"cagr": 0.11776840339373962, "ann_vol": 0.18920195156873637, "sharpe": 0.6831652214411424, "sharpe_excess": 0.6708427626439488, "max_drawdown": -0.24299513499163272, "total_return": 2.0391406581250164, "turnover": 14.531987496609215, "n_trades": 167}
  lookback_140: {"cagr": 0.09859512394830738, "ann_vol": 0.17821691074494597, "sharpe": 0.616912184673963, "sharpe_excess": 0.6038339918746188, "max_drawdown": -0.23814439292581746, "total_return": 1.5569866114960478, "turnover": 16.387408771363827, "n_trades": 215}
  myopic_no_continuation: {"cagr": 0.09379857560464666, "ann_vol": 0.18452713523538591, "sharpe": 0.5782156169156332, "sharpe_excess": 0.565527458809308, "max_drawdown": -0.2723184606256176, "total_return": 1.447684747387326, "turnover": 15.968837869858746, "n_trades": 194}
  higher_friction: {"cagr": 0.08236278276518072, "ann_vol": 0.18470486971847463, "sharpe": 0.5209182133098189, "sharpe_excess": 0.5082847753147303, "max_drawdown": -0.2781605082242026, "total_return": 1.2038544291320479, "turnover": 15.974472085171584, "n_trades": 191}
PARAM_COMBOS_TRIED: 5
LOOK_AHEAD_CHECK: prior-close windows, later opening fills, market-close ETF factors, consistent adjusted prices, and identical IS targets with or without OOS data
IS: {"cagr": 0.09455023879924807, "ann_vol": 0.18457547734991528, "sharpe": 0.5818354996883832, "sharpe_excess": 0.5691456224016044, "max_drawdown": -0.2711734461655051, "total_return": 1.4645305824421828, "turnover": 15.985146249650635, "n_trades": 191}
OOS: {"cagr": 0.1681497901555915, "ann_vol": 0.2228817390874323, "sharpe": 0.8096043468471618, "sharpe_excess": 0.6960522827809771, "max_drawdown": -0.3341046104631379, "total_return": 1.9608631967112657, "turnover": 14.815611303645381, "n_trades": 133}
FULL: {"cagr": 0.12426495291410689, "ann_vol": 0.2012148939261294, "sharpe": 0.6831568930650891, "sharpe_excess": 0.6245565103462648, "max_drawdown": -0.33410461046313766, "total_return": 6.297137898722401, "turnover": 15.503766103493184, "n_trades": 324}
BENCHMARK (SPY): {"is": {"cagr": 0.12995782480093943, "ann_vol": 0.164633647815136, "sharpe": 0.824712010814026, "sharpe_excess": 0.8098763305106159, "max_drawdown": -0.27131718376472513, "total_return": 2.3867261538647133, "turnover": 0.10008892026773628, "n_trades": 1}, "oos": {"cagr": 0.1722365958321268, "ann_vol": 0.19775766361042954, "sharpe": 0.9029495537477993, "sharpe_excess": 0.7749501215870236, "max_drawdown": -0.3371727693638181, "total_return": 2.033971153980345, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14717189850165524, "ann_vol": 0.17899382155078844, "sharpe": 0.8569437233902503, "sharpe_excess": 0.7907793737681751, "max_drawdown": -0.33717276936381824, "total_return": 9.275229457256406, "turnover": 0.05889235813695614, "n_trades": 1}}
RESULTS_JSON: {"strategy": "630_self_consistent_adjoint_policy_iteration", "data_range": {"start": "2009-01-02", "end": "2025-12-31", "is_end": "2018-12-31", "oos_start": "2019-01-02"}, "is": {"cagr": 0.09455023879924807, "ann_vol": 0.18457547734991528, "sharpe": 0.5818354996883832, "sharpe_excess": 0.5691456224016044, "max_drawdown": -0.2711734461655051, "total_return": 1.4645305824421828, "turnover": 15.985146249650635, "n_trades": 191}, "oos": {"cagr": 0.1681497901555915, "ann_vol": 0.2228817390874323, "sharpe": 0.8096043468471618, "sharpe_excess": 0.6960522827809771, "max_drawdown": -0.3341046104631379, "total_return": 1.9608631967112657, "turnover": 14.815611303645381, "n_trades": 133}, "full": {"cagr": 0.12426495291410689, "ann_vol": 0.2012148939261294, "sharpe": 0.6831568930650891, "sharpe_excess": 0.6245565103462648, "max_drawdown": -0.33410461046313766, "total_return": 6.297137898722401, "turnover": 15.503766103493184, "n_trades": 324}, "benchmark": {"ticker": "SPY", "cagr": 0.14717189850165524, "ann_vol": 0.17899382155078844, "sharpe": 0.8569437233902503, "sharpe_excess": 0.7907793737681751, "max_drawdown": -0.33717276936381824, "total_return": 9.275229457256406, "turnover": 0.05889235813695614, "n_trades": 1, "is": {"cagr": 0.12995782480093943, "ann_vol": 0.164633647815136, "sharpe": 0.824712010814026, "sharpe_excess": 0.8098763305106159, "max_drawdown": -0.27131718376472513, "total_return": 2.3867261538647133, "turnover": 0.10008892026773628, "n_trades": 1}, "oos": {"cagr": 0.1722365958321268, "ann_vol": 0.19775766361042954, "sharpe": 0.9029495537477993, "sharpe_excess": 0.7749501215870236, "max_drawdown": -0.3371727693638181, "total_return": 2.033971153980345, "turnover": 0.0, "n_trades": 0}, "full": {"cagr": 0.14717189850165524, "ann_vol": 0.17899382155078844, "sharpe": 0.8569437233902503, "sharpe_excess": 0.7907793737681751, "max_drawdown": -0.33717276936381824, "total_return": 9.275229457256406, "turnover": 0.05889235813695614, "n_trades": 1}}}
```

## 主要问题

1. **中｜固定基金名单有幸存者偏差。** 风险资产、防御资产和因子代理均写死，整个数据期要求有效行情，缺少当时可得的入选记录，以及对停牌、清盘或退市资产的处理。初始时已有行情可支持上市时点检查，但无法证明当时就会选定相同名单。README 已明示此限制。（`config.yaml:2–9`，`strategy.py:63–73,328–333`，`README.md:32`）
2. **中｜开盘成交与模型收益口径。** 模拟按同一组日线开盘价即时确定分数份额并全部成交，对开盘流动性、价差变化或市场冲击只用固定摩擦近似。模型的训练标签为收盘到收盘的相对收益，执行则从次日开盘开始，信号后隔夜价格变动可能削弱预测与持仓收益的对应。论文的连续时间控制、HJB 对照与收敛条件也不直接适用于此离散版本，README 已披露工程简化。（`strategy.py:152–169,241–273`，`README.md:9–15,30–32`）[原论文第 2、4–6 节及附录 C](https://arxiv.org/html/2608.17808v3)
3. **中｜样本外指标的解释受设计记录限制。** 代码在全样本使用固定默认配置，保持跨分界仓位，也未按样本外表现选参。现有材料缺少可追溯的冻结记录，无法判定研究者选择建模方案和默认参数时是否接触过样本外。日志中默认策略的样本内、样本外和全样本 CAGR 与 Sharpe 均低于 SPY；报告期内较高的样本外绝对收益没有带来对应的基准优势。（`strategy.py:298–303,344–372`，`backtest_results.md:24–28`）
4. **低｜数据完整性检查遗漏整行缺日。** 加载器检查日期排序、唯一性、首尾范围和现有报价的有效性，但缺少与交易所日历的逐日核对。行情源若整日漏报全部标的，月初信号日与次日执行索引可能被移位。所附缓存各配置标的在已记录日期上都有正常开收盘字段。（`strategy.py:63–73,218–227`）
5. **低｜运行记录路径有差异。** `backtest_results.md:5–7` 列的是原策略目录下的命令及日志路径，复跑命令及日志路径按编排器提供的审查副本记录。审查副本中两份日志字节相同，且同结果文档的哈希和日志正文一致。退出码、起始时间与耗时采用编排器记录，与结果文档一致。路径差异不影响本次数字核对。（`backtest_results.md:5–10,15–28`）

## 数据与滞后

- 唯一行情入口是通过 `yfinance` 读取免费公开的 Yahoo Finance 日线，或读取本地同口径 CSV 缓存。配置仅含基金和交易所上市的基金代理。未发现 CRSP、WRDS、PERMNO、加密货币行情、付费数据调用、券商连接或实盘下单代码。来源论文和复现库是静态参考链接，脚本不从这些链接取行情。（`config.yaml:2–8`，`strategy.py:3–12,35–88,328–333`）[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 状态变量是 IEF–SHY、HYG–LQD 和 SPY–BIL 的尾随 ETF 收益差。README 明示以行情代理替代候选说明中的 FRED 利差，实际代码与该说明一致。信号依赖常规收盘行情在次日开盘前可用；没有宏观序列或财报发布日期输入。论文方法的连续时间模型在此被改为联合线性预测、残差抽样和有限轮次的梯度更新。（`strategy.py:145–209,212–237`，`README.md:7–15,28,36–38`）[原论文](https://arxiv.org/html/2608.17808v3)
- 样本内稳健性使用截断数据；默认策略全程按月滚动拟合，样本分界只切分统计。佣金 2 bp、滑点 5 bp，各自按买卖成交金额扣除，合计 7 bp。双边成交额进入自筹资金求解，SPY 基准首笔同样扣费。费用已披露，滑点按固定比例处理。（`config.yaml:9–15`，`strategy.py:243–262,298–303,306–318,344–370`，`README.md:29–31`）

## 第二遍：滞后与幸存者偏差

- 从执行入口逆查到特征与标签：`make_targets` 每月首个报价交易日以该日收盘为窗口终点，尾随差分只用当前和更早收盘，收益及因子转移标签最晚止于该次信号收盘。默认目标只挂到下一交易日，代码拒绝执行日不晚于信号日的目标。策略与基准均先进入开盘成交分支，再用当日收盘估值。未发现同收盘生成信号并成交、成交数量吃入当日收盘回报、前向或反向补报价、未实现标签混入训练，或遗漏额外宏观发布滞后。缺值直接报错。前缀目标一致性检查使用同一历史快照，历史行情修订仍可能影响结果。（`config.yaml:13`，`strategy.py:51–73,152–162,207–237,265–277,344–368`）
- 从资产入口复查：配置中的固定标的从预热首日已有开收盘数据，未见上市前拼接或上市前交易。策略直接使用基金自身行情，无指数成分表或以未来成分回填的逻辑。程序从开始便要求同一批基金可覆盖全段，未纳入历史退出者，也无退市或清盘收益、替代及逐期入选规则。名单中的基金当时可以存在，但以全段数据完整或事后存续来筛选名单无法在当时执行。幸存者偏差仍成立。（`config.yaml:2–12`，`strategy.py:63–73,212–217,328–338`，`README.md:32`）[BIL 发行人上市资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [HYG 发行人成立资料](https://www.ishares.com/us/products/239565/ishares-iboxx-high-yield-corporate-bond-etf-hyg)

## 成交数量检查

**PASS。** `fill_at_open` 将上次持有份额乘以成交日开盘价得到现有市值，加上结转现金，然后用已滞后的目标权重及双边摩擦求解成交后可分配金额。目标金额减当前金额给出成交额，目标金额除以同一开盘价给出新份额，剩余现金也在该步确定。收盘价仅在随后估值，`last_value` 仅是记收益的分母，均未传入求解。基准按同一路径处理。（`strategy.py:231–237,241–262,265–277,366–368`）

复权开盘是原开盘乘以 `Adj Close / Close`。在标准乘数式复权下，原收盘价格水平在该比值中抵消；未来公司行动对同一标的此前行情施加的一致乘数，在信号价格比率中相消，在成交环节由份额的反向缩放抵消，因而不改变目标权重、成交金额和现金。这里的份额是复权模拟单位。缓存仅保存事后快照，不能检验供应商对单根行情的非一致修订。（`strategy.py:43–61,79–88,212–217,241–273`，`README.md:31,38`）[yfinance 复权实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py) · [Yahoo 复权收盘说明](https://help.yahoo.com/kb/SLN28256.html)

## 参数敏感性

- 默认按月调仓，滞后 1 个交易日。主要参数为 120 日估计窗口、21 日因子回看及 21 日预测期、岭惩罚 0.35、协方差收缩 0.20、CRRA 风险厌恶 3。续期设定为 2 轮更新、阻尼 0.5、2 个续期区间、16 个锚点、64 条路径、投影求解 24 步和固定种子 630。费用为佣金 2 bp 加滑点 5 bp。（`config.yaml:13–32`，`strategy.py:145–209,218–226`）
- 官方日志共报 5 个组合，四个变体仅在样本内执行。默认样本内 CAGR／Sharpe 约为 9.46%／0.582。100 日变体为 11.78%／0.683，140 日为 9.86%／0.617，说明结果对估计窗口有一定敏感性。去续期项为 9.38%／0.578，与默认结果接近，现有样本内对照显示的续期增益有限。摩擦翻倍降至 8.24%／0.521，表明净表现对成本有实质敏感性。（`strategy.py:344–359`，`codex_rerun_logs/rerun_20261127_184707.log:3–10`）
- 相邻预测标签重叠，短窗下拟合的收益和因子动力可能不稳定。日志未覆盖其他预测期、风险厌恶、正则、种子、路径数或组合扰动，无法从现有记录判断这些参数的稳健性。本会话仅依据官方样本内变体及源码评估，未运行探针或按样本外结果选参。（`config.yaml:16–32`，`strategy.py:152–179,344–365`）

## 建议

- 保存样本起点时可取得的基金名单与入选依据，补齐上市、停牌、清盘和退出规则，并以交易所日历检验整日缺失。（`config.yaml:2–12`，`strategy.py:63–73,218–227`）
- 保留可追溯的未复权行情、公司行动及时间记录，用于抽查开盘成交和复权，并在样本内衡量开盘价差与成交延迟的影响。保留已检查的成本假设和 SPY 对照。（`strategy.py:43–61,241–277,344–370`）
- 固定候选选取与默认参数记录，在样本内比较简单策略和续期版本；归档时明示编排器的复跑命令、日志路径及哈希。（`strategy.py:344–372`，`backtest_results.md:5–8`）
