# REVIEW（Codex 自审）— 607_error_propagation_in_spectral_functional

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 18:40:02 CET (Europe/Oslo)
- 结论：PASS
- 复跑：复用编排器的正式日志，本会话未启动第二次回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/607_error_propagation_in_spectral_functional_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 18:30:30 CET（Europe/Oslo），耗时 26 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/607_error_propagation_in_spectral_functional_self/codex_rerun_logs/rerun_20261127_183110.log`，实算 SHA-256 为 `d9e985ef8a902e45bb62a26fd4bcb4567555c246b04a2448ad6bdf968d8d9f27`，与 `backtest_results.md:8` 一致。结果文件页首记录的工作目录和日志路径与本副本的记录不同，副本内的两份日志及结果文件内嵌的日志正文逐字节一致（`backtest_results.md:5–15`）。

## 数字核对

`backtest_results.md:15–35` 与复跑日志全部 21 行逐字节相符，涵盖全部 IS 参数情景、策略与基准各期间的指标和 `RESULTS_JSON`。单独打印的六组指标也与 JSON 逐项一致。策略样本内 5,081 笔、样本外 3,179 笔，合计 8,260 笔，与 `backtest_results.md:9` 一致。下列为日志第 11–20 行原文。

```text
LOOK_AHEAD_CHECK: IS prefix identical | observed close to later open | open-only sizing and nonnegative cash
DATA_AVAILABILITY: daily ETF quotes assumed available before the next open; BIL excess is ex post
PARAM_COMBOS_TRIED: 7
DEFENSIVE_FILLS: 151 BIL buy/sell fills
IS: {"cagr": 0.12874712603770266, "ann_vol": 0.14980380600098644, "sharpe": 0.8836283460314595, "sharpe_excess": 0.8559788869737913, "max_drawdown": -0.2296447997633544, "total_return": 2.7802423961549496, "turnover": 4.0469442031488585, "n_trades": 5081}
BENCHMARK IS: {"cagr": 0.13742941487475369, "ann_vol": 0.1589831869691972, "sharpe": 0.8897589725331955, "sharpe_excess": 0.8636498993688339, "max_drawdown": -0.27824543586448514, "total_return": 3.11205955444881, "turnover": 0.61426217012479, "n_trades": 4995}
OOS: {"cagr": 0.11149417194078004, "ann_vol": 0.15960244644718471, "sharpe": 0.742484459810735, "sharpe_excess": 0.5703466464069226, "max_drawdown": -0.2805432840374268, "total_return": 1.0704624505020894, "turnover": 5.083238820340634, "n_trades": 3179}
BENCHMARK OOS: {"cagr": 0.12992923340266782, "ann_vol": 0.18957848130649635, "sharpe": 0.7396896290678325, "sharpe_excess": 0.5947378223979723, "max_drawdown": -0.36814338432613725, "total_return": 1.318748308120211, "turnover": 0.7619867208779065, "n_trades": 3114}
FULL: {"cagr": 0.12206661746385405, "ann_vol": 0.1536370859195569, "sharpe": 0.8267936501524075, "sharpe_excess": 0.7413670601490175, "max_drawdown": -0.28054328403742657, "total_return": 6.826849935034905, "turnover": 4.446315851489092, "n_trades": 8260}
BENCHMARK FULL: {"cagr": 0.13453308485385884, "ann_vol": 0.17140144376335278, "sharpe": 0.8225348765099386, "sharpe_excess": 0.7459484879594551, "max_drawdown": -0.36814338432613736, "total_return": 8.53483113476765, "turnover": 0.6711928888179614, "n_trades": 8109}
```

`strategy.py:188–202,222–231,255–256,319–324` 在模拟中实际改变 ETF 份额，按单只 ETF 的非微量买卖计数。日志记录了 151 次 BIL 买卖，且正式运行要求 IS 和 OOS 均出现 BIL 成交。

## 主要问题

1. **中｜历史 OOS 的证据限于事后时间切分。** `config.yaml:4–7`，`strategy.py:260–265,283–318`，`README.md:23,34`。固定参数的正式路径延续 IS 末的状态，备选情景只读取截至 2019-12-31 的行情，运行中没有依据 OOS 更换参数的分支。日志能证明同一快照的 IS 前缀一致，无法追溯研究设计和名单在历史上何时首次冻结。OOS 从 2020-01-02 开始，论文于 2026-07-07 公开。OOS 策略最大回撤约 −28.05%，等权基准约 −36.81%，同时策略年化复合收益约 11.15%、BIL 超额 Sharpe 约 0.5703，低于基准的 12.99% 和 0.5947。 [论文提交记录](https://arxiv.org/abs/2607.06373)
2. **中｜缓存整日缺行可能被静默跳过。** `strategy.py:71–86,205–211,319–322`，`README.md:27`。代码拒绝已有行里的坏价和重复日期，首尾覆盖允许四个日历日的容差，成交滞后按缓存行号计算。若所有基金同一交易日的整行都缺失，缺行不会触发坏价检查，可能漏掉周五信号或顺延成交。审查副本缓存的已有行日期唯一、报价齐全，未逐日与外部交易所日历对账。
3. **中｜开盘成交与摩擦采用简化假设。** `config.yaml:22–23`，`strategy.py:51–53,188–202,222–231,325–329`，`README.md:26–27,40`。每只 ETF 的买卖金额各扣 3 bps 费用和 2 bps 滑点，统一计入现金摩擦，基准使用同口径。模型假定各基金能按所报开盘价同时定量并全额成交，允许分数复权份额，省略开盘价差时变、冲击和成交容量约束。分配通过复权价格体现，现金分配的实际入账时间未单列。
4. **低｜说明中的两项自查缺少随档证据。** `README.md:31,33` 描述收盘扰动和统一缩放检查。`strategy.py:313–324,338–345` 的正式入口只展示 IS 前缀、成交滞后、现金和 BIL 成交检查，正式日志和本副本都未提供两项扰动检查的记录。本次成交数量判断依据代码路径。
5. **低｜谱退化时缺乏保护。** `strategy.py:128–147,156–172`，`README.md:9–11,40`。主方向边界的特征值接近或并列时，固定秩投影可能对微小变动敏感。退化窗口还可能让收缩协方差失去正定性，导致 Cholesky 分解中止。正式运行完成，未见该故障。

## 数据与滞后

- 行情入口只有本地 Yahoo Finance 快照和 `yfinance.download` 的免费公开日线途径，标的是九只行业 ETF 和 BIL。代码无收费接口、CRSP、WRDS、PERMNO、加密资产行情、券商接口或实盘订单路径。缓存时间与正式日志一致（`config.yaml:2–7`，`strategy.py:23–28,89–120,268–294`）。 [yfinance 数据来源说明](https://github.com/ranaroussi/yfinance/blob/main/README.md?plain=1)
- 周五收盘生成目标，周五休市则跳过，默认在下一交易日开盘模拟成交。历史快照只有抓取时间，无法逐条核对发布或修订时刻，回测假定信号日收盘报价在下一交易日开盘前可取得。无宏观、财报或成分公告等需另行施加发布滞后的输入。BIL 同日收盘收益仅用于事后超额 Sharpe（`config.yaml:8–9`，`strategy.py:150–172,205–231,239–252,291–292,339`，`README.md:24,26,32`）。
- README 与源文献的主要方法描述相符。实现采用论文第 2 节的谱统计量和第 4.3 节算法 2 的重叠窗口高斯自举思路。Ledoit–Wolf 的恒等目标收缩在收缩强度小于一时保留样本主方向，完全收缩采用样本方向的延拓约定。附录 B 使用股票面板、QIS 及后续风险诊断，九行业周度信号、股票与 BIL 配置属于本项目规则。FRDS 的吸收比率和 RegimeLab 的滚动标准化及开盘定量仅作方法参考（`README.md:7–18`，`strategy.py:123–185,188–202`）。 [论文全文](https://arxiv.org/html/2607.06373v1) · [Ledoit–Wolf 文档](https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html) · [FRDS 源码](https://github.com/mgao6767/frds/blob/main/src/frds/measures/_absorption_ratio.py) · [RegimeLab 吸收比率](https://github.com/AlgorithmicMind/regimelab/blob/main/src/regimelab/features/absorption.py) · [RegimeLab 开盘执行说明](https://github.com/AlgorithmicMind/regimelab/blob/main/docs/next_open_execution.md)

## 第二遍：滞后与幸存者偏差

- 沿正式调用重读了读价、信号、权重、成交和报告路径。两个协方差窗口最晚止于信号日，吸收率基线先 `shift(1)`，自举仅依赖当期拟合值和固定日期种子，无未来收益训练标签。代码没有前填或后填报价。目标沿信号日期索引向后移动一行，未发现信号日同收盘成交或成交日收盘进入定量。发布时点仍依赖下一次开盘前可取得报价的假设。IS 前缀检查复用同一事后复权快照，无法覆盖供应商历史修订（`strategy.py:71–86,104–107,133–185,205–231,291–321,338–339`）。
- 九只行业基金的代码在 2004 年登记报告中已完整列出，BIL 于 2007-05-25 上市，均早于 2007-06-01 行情起点。用当时已有的这组基金并固定持有范围是历史上可以定义的规则。本次实现硬编码了持续存续至期末的名单，未留下当时冻结选池的证据，也无 ETF 退市、清算或替换处理。结果有 ETF 层面的事后选池及幸存者风险。代码使用基金历史报价，未用现今股票成分去回建历史指数，也没有将后上市的行业基金回填至历史。行业重分类仍会改变基金敞口（`config.yaml:2–7`，`strategy.py:71–86,270–272,291–292,306,313`，`README.md:22`）。 [基金信托 2004 年登记报告](https://www.sec.gov/Archives/edgar/data/1064641/000095013504002995/b50474stnvcsr.txt) · [BIL 发行方资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `strategy.py:222–229` 取已滞后的目标权重，并用成交日开盘价给旧份额估值。`strategy.py:188–202` 将该估值与现金相加，解出扣除双边摩擦后的目标净值，再计算各基金成交名义额、目标份额和现金余量。目标份额是目标名义额除以成交日开盘价。`strategy.py:230–232` 在成交后才用该日收盘价估值，所得净值只进入收益的计算链。

`strategy.py:104–107` 使用复权开盘价。上游用当日复权收盘与未作分配复权的收盘之比取得缩放因子。按供应商披露的乘数定义，实际收盘价在该比率中约去，后续公司行动对截至成交时的同一基金历史价格施加共同因子。份额反向缩放，持仓价值、成交名义额及现金余量因此不变。此结论适用于该总回报口径，缓存无法逐日重建当时的报价版本及真实股数账簿。 [yfinance 复权实现](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py) · [Yahoo 复权乘数说明](https://help.yahoo.com/kb/SLN28256.html)

## 参数敏感性

- 正式参数为 90 日协方差窗口、2 个主方向、5 日窗口步长、52 个周度观测的吸收率基线、2.0 个标准差的集中度阈值、转动零假设第 95 百分位、199 次自举和种子 607。股票配置为 100%／65%／35%，每边摩擦合计 5 bps，周五收盘信号滞后 1 个交易日（`config.yaml:8–31`，正式日志第 4–10 行）。
- 正式日志包含默认及六项 IS 检查。默认 IS 年化复合收益 12.87%、Sharpe 0.8836、最大回撤 −22.96%。窗口改为 75／105 日时，年化复合收益为 12.59%／13.36%，最大回撤为 −28.24%／−25.37%，说明回撤对窗口较敏感。阈值改为 1.75／2.25 时，年化复合收益为 12.35%／13.16%，Sharpe 为 0.8642／0.8756。
- 去掉转动告警后，IS 年化复合收益与 Sharpe 升至 13.53% 和 0.9046，年化双边换手由约 4.05 倍降至 1.43 倍，最大回撤扩大至 −24.94%。转动告警在该比较中降低回撤并显著增加换手。摩擦翻倍时，年化复合收益与 Sharpe 降至 12.65% 和 0.8701。
- 这些单项变化下，IS 仍维持正收益。回撤、换手及转动告警的边际贡献存在参数脆弱性。主方向数、步长、基线、转动分位数、自举次数和种子、仓位阶梯、交易日与滞后均缺少单独扰动证据。重叠窗口带来序列相关，薄尾高斯假设也限制了转动阈值在厚尾或波动聚集环境下的解释。以上仅使用正式日志和静态代码，未新增探针或用 OOS 选参。

## 建议

- 为已有缺价校验补充交易所日历核对，并留存历史选池依据、缓存哈希与复权来源。将退市或停牌的处理规则写清楚。
- 为 README 声明的成交日收盘扰动和价格缩放检查补上可复查的测试记录，测试同时覆盖成交份额、名义额和现金余量。
- 保持正式参数冻结。积累规则发布后的观察，按同成本基准比较回撤、收益与换手，并明确开盘执行假设。
