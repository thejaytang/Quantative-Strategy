# REVIEW（Codex 自审）— 754_regime_detection_in_latent_factor_models

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写策略的会话分开，本会话未编写此策略副本。
- 审查时间：2026-11-27 19:58:25 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器在字节副本上运行的官方日志。本会话未再次运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/754_regime_detection_in_latent_factor_models_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 19:51:31 CET（Europe/Oslo），退出码 0，耗时 193 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/754_regime_detection_in_latent_factor_models_self/codex_rerun_logs/rerun_20261127_195455.log`，实算 SHA-256 为 `23385fa07774989715b3fe3823113045786c245495ba9f08d2ebd3ae9340d67c`，与 `backtest_results.md` 记录一致。结果文档第 5、7 行登记了原目录命令和日志路径。副本内两份日志及文档中的日志正文逐字节相同。

## 数字核对

`backtest_results.md:15`–`backtest_results.md:37` 的日志正文逐字节匹配官方日志，包含 `RESULTS_JSON` 全精度结果。`backtest_results.md:9` 的 223 笔与 JSON 的全样本计数一致。IS 和 OOS 分别有 113 和 110 笔模拟成交，统计口径为单边成交，起始买入计一笔，其后每次换仓分别计卖出和买入（`strategy.py:236`–`strategy.py:263`）。官方日志关键行原文如下。

```
IS 2009-01-02 to 2017-12-29 | OOS 2018-01-02 to 2025-12-31
ROBUSTNESS | IS only | specifications fixed in config
Run / period                          CAGR      Ann. vol        Sharpe    Sharpe BIL  Max drawdown  Total return      Turnover    Trade legs
Default / IS                         2.47%        10.75%         0.281         0.275       -26.18%        24.51%        112.89           113
Lookback 210 / IS                    1.22%        10.87%         0.166         0.160       -32.22%        11.50%        130.87           131
Lookback 294 / IS                    3.85%        10.79%         0.404         0.398       -27.94%        40.39%        132.87           133
False-alarm 0.75 / IS                1.57%        10.49%         0.201         0.196       -26.18%        15.07%        120.88           121
False-alarm 1.25 / IS                3.41%        10.97%         0.360         0.355       -26.18%        35.13%        130.87           131
2x frictions / IS                    1.19%        10.77%         0.164         0.158       -26.76%        11.21%        112.77           113
OFFICIAL | default configuration | 已回测 | pending review / new
MODEL_FITS: IS 452/453, OOS 403/404
Run / period                          CAGR      Ann. vol        Sharpe    Sharpe BIL  Max drawdown  Total return      Turnover    Trade legs
Strategy / IS                        2.47%        10.75%         0.281         0.275       -26.18%        24.51%        112.89           113
Benchmark / IS                      15.13%        16.40%         0.941         0.936       -27.13%       254.66%          1.00             1
Strategy / OOS                      10.80%        10.54%         1.026         0.795       -14.55%       126.67%        109.89           110
Benchmark / OOS                     14.25%        19.46%         0.782         0.657       -33.72%       189.53%          0.00             0
Strategy / FULL                      6.31%        10.65%         0.628         0.517       -26.18%       182.24%        222.78           223
Benchmark / FULL                    14.71%        17.90%         0.857         0.791       -33.72%       926.85%          1.00             1
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **中｜样本外属于事后时序留出。** 敏感性分支只拟合和模拟 IS，默认参数直接用于 OOS。完整路径延续 IS 仓位，且代码逐日比较完整路径中的 IS 回报、换手和成交笔数与截断路径。论文发表于回测截止后，材料未提供配置在 OOS 开始前冻结的证据。OOS 年化收益低于 SPY，波动和最大回撤较小（`strategy.py:311`–`strategy.py:318`、`strategy.py:331`–`strategy.py:369`、`README.md:35`）。[论文发布日期](https://arxiv.org/abs/2610.20366)
2. **中｜开盘执行与分配款处理有简化。** 每个买卖方向都扣 5 bps 佣金和 5 bps 滑点，策略和 SPY 基准均计入场成本，与 README 一致。模型允许同一开盘卖出后马上动用所得买入，采用碎额总回报单位，并在除息日开盘把已有头寸的应收分配视为即时再投资。开盘深度、部分成交、税、到账时差和再投资摩擦未单独计入（`config.yaml:19`–`config.yaml:20`、`strategy.py:96`–`strategy.py:102`、`strategy.py:233`–`strategy.py:253`、`strategy.py:359`–`strategy.py:361`、`README.md:27`–`README.md:28`、`README.md:43`）。
3. **低｜缺报和配置边界。** 利率配对报价没有最大沿用期限。若两只 ETF 的开盘与收盘同时整日缺失，该日期可能从模拟日历脱落。滞后校验只限制下界，非整数信号滞后可通过校验，却会把换仓排到不会被整数日序取出的键。官方配置使用整数，缓存中带有 ETF 报价的日期均具备两只 ETF 的有效开收盘价（`strategy.py:88`–`strategy.py:107`、`strategy.py:239`–`strategy.py:262`、`strategy.py:299`–`strategy.py:300`、`config.yaml:17`–`config.yaml:18`）。
4. **低｜辅助检查缺少可复核输出。** `README.md:37` 记载了截断特征、改动收盘价、利率滞后和拆股口径等辅助检查。官方路径可复核的逐日断言是 IS 模拟结果一致性，复跑日志未附其余辅助检查的输出（`strategy.py:331`–`strategy.py:360`）。

论文用粒子滤波估计连续潜因子与离散状态的联合后验，以模拟路径比较最优停时的识别损失。代码用双状态高斯回归、共享滞后利差斜率和网格动态规划处理可反复切换的 ETF 持仓，与 README 对研究改编的描述一致。论文的识别损失结果不构成 ETF 回报证据（`README.md:7`–`README.md:13`、`strategy.py:116`–`strategy.py:156`、`strategy.py:172`–`strategy.py:219`）。[论文原文](https://arxiv.org/html/2610.20366v1)

## 数据与滞后

代码的唯一行情来源是免费的公开 Yahoo Finance 日线与现金分配，经 `yfinance` 获取或读其缓存。标的只有 SPY、BIL、`^TNX`、`^IRX`。本次只读核对的缓存下载时间与日志首行一致。代码没有 CRSP、WRDS、PERMNO、加密货币数据请求、付费行情、券商接口或真实下单路径（`config.yaml:3`–`config.yaml:7`、`strategy.py:48`–`strategy.py:77`、`strategy.py:307`、`strategy.py:322`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance)

利差信号为十年期国债报价减十三周国库券报价，期限口径与 README 所记载的候选 FRED 十年减两年利差不同。输入是市场日线报价。代码先在同一日期配对双边报价，只沿用截至该日的历史配对值，再按两只 ETF 的共同交易日滞后一期。缓存无首次公布时间或历史版本，无法据此逐日确认供应商当时版本。周五收盘信号排到下一个有行情的 ETF 交易日开盘，周五休市则跳过信号（`config.yaml:15`–`config.yaml:18`、`README.md:25`、`strategy.py:104`–`strategy.py:112`、`strategy.py:259`–`strategy.py:262`、`strategy.py:316`–`strategy.py:318`）。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 从成交循环反查，开盘先取此前已有的目标，当日收盘估值后才写入 `pending[i + lag]`。正式滞后为一日，入口禁止零滞后。模型拟合、标准化及状态方差排序均止于信号日。决策使用窗末前向过滤概率，窗内概率之和用于筛除状态占用不足的拟合。路径中没有全样本平滑或未来收益标签（`strategy.py:116`–`strategy.py:128`、`strategy.py:141`–`strategy.py:168`、`strategy.py:235`–`strategy.py:262`、`strategy.py:299`）。
- **报价与可用时点。** ETF 开收盘价未填补。利率 `ffill` 仅将过去的同日配对报价沿用至后续日期，并另滞后一日。路径不使用按观测日回填的宏观发布数据。分配因子只累乘到当日开盘，未取未来收盘价或直接使用 Yahoo `Adj Close`。拆股向后重标的比例单位在经济敞口计算中抵消（`strategy.py:84`–`strategy.py:112`、`README.md:33`–`README.md:34`）。
- **标的范围。** 发行人列示 SPY 于 1993 年成立，BIL 于 2007 年 5 月成立并上市，均早于预热和回测。缓存有两只基金贯穿样本的报价。策略直接持有 ETF，不读取现今指数成分，不按未来上市、退市状态或未来流动性选券。SPY、BIL 是固定且持续存在的事后选定标的，结论适用于该资产对。代码未模拟基金退市后的替代资产（`config.yaml:3`–`config.yaml:13`、`strategy.py:81`–`strategy.py:94`、`strategy.py:232`–`strategy.py:253`、`README.md:26`）。[SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日开盘全数卖出原持有的总回报单位，以既有数量乘以当日开盘价，扣卖出滑点和佣金。新买入数量以可用现金除以计入买入滑点和佣金的当日开盘价。起始买入使用预设现金和当日开盘价。开盘价的分配因子依赖截至开盘的报价和按除息日列示的分配。`close_row` 在数量、名义换手及现金确定后才用于估值和日回报，`previous_value` 也只参与回报计算。未使用成交日收盘价或后续价格来解算持仓（`strategy.py:96`–`strategy.py:102`、`strategy.py:236`–`strategy.py:257`）。

## 参数敏感性

- 主要参数为 252 个交易日的滚动窗、两状态高斯模型、120 次迭代上限和 10 个交易日的最低预期状态占用。决策默认用四周、每周五个交易日，误报与延迟损失各 1.0，切换损失 0.12。数值近似用 101 个信念网格点和 21 个求积节点。周五信号、信号及利率各一日滞后、每方向佣金及滑点各 5 bps 也影响结果（`config.yaml:15`–`config.yaml:39`）。
- 日志的六组设定含默认配置，替代设定仅在 IS 各改一个维度。窗口 210 和 294 的 CAGR 为 1.22% 和 3.85%，超额夏普为 0.160 和 0.398，默认分别为 2.47% 和 0.275。误报损失 0.75 和 1.25 的 CAGR 为 1.57% 和 3.41%，超额夏普为 0.196 和 0.355。双倍摩擦时 CAGR 降至 1.19%，超额夏普降至 0.158，成交仍为 113 笔。窗口和损失权重会改变持仓路径，成本明显侵蚀收益（官方日志第 5–12、22 行，`strategy.py:331`–`strategy.py:355`）。
- 切换损失、延迟损失、决策期、信号频率和数值网格未单独扰动。滚动拟合接受首个满足筛选条件的解，周频行动在两个损失接近时会对估计变化敏感（`strategy.py:129`–`strategy.py:158`、`strategy.py:211`–`strategy.py:225`、`strategy.py:259`–`strategy.py:262`）。官方结果仍取默认配置。本会话仅据官方日志和代码判断敏感性，未追加探针或按 OOS 表现选择设定。

## 建议

保留默认配置与本次官方日志作为研究记录。后续若评价信号的增量作用，可预先固定规则及基准，加入风险水平相近的静态 SPY/BIL 配置，并另行评估分配款到账时点和开盘成交约束。为复核执行时序，可保存一项小型测试的输出，分别改动成交日收盘价和截断未来行情，检查开盘成交数量与此前信号是否保持一致。补充整数滞后、利率报价有效期及交易日日历检查，并在结果文档登记本次实际审查文件。
