# Heston 随机方差择时

C415 · `999_ portfolio_optimisation_via_the_heston_mo` · 研究，待审查

## 论文与研究思路

Jarosław Gruszka、Janusz Szwabiński（2023），[Portfolio Optimisation via the Heston Model Calibrated to Real Asset Data](https://arxiv.org/abs/2302.01816)。预印本采用 arXiv 非独占分发许可。[许可条款](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

原文第 2 节用带 Merton 跳跃的 Heston 模型描述价格及其潜在方差，结合贝叶斯回归和粒子滤波估计漂移、方差回复、价格与方差冲击相关性及跳跃参数。第 3 节先用蒙特卡洛模拟研究漂移和跳跃如何影响 MACD、RSI 相对被动策略的表现，再用 2018 年初至 2022 年中的 S&P 500、DAX 和 WIG20 日收盘值拟合参数，并在三条指数的该段历史上比较三种管理方式。作者指出，三条指数在主动策略选择图上的差异较小，增长潜力和跳跃频率往往同时上升，使策略选择接近分界。配套论文进一步说明了估计过程及先验设置，同样采用 arXiv 非独占分发许可。[投资组合论文全文](https://arxiv.org/pdf/2302.01816) · [参数估计论文](https://arxiv.org/abs/2211.14814)

本策略采用论文以价格历史估计潜在方差和市场状态的思路，研究标普 500 波动较高时转入短债能否改善风险收益表现。每月用最近 252 个交易日的 SPY 数据估计无跳跃 Heston 模型。方差代理由除息调整后的隔夜收益平方和日内高低价区间的 Parkinson 方差估计合成，再取过去 10 日均值。按前期方差倒数加权拟合方差的均值回复和收益漂移，从两方程的标准化残差估计波动率的波动和两类冲击的相关性。512 个粒子按当日收盘收益更新潜在方差，收益冲击经相关系数传入方差转移。

取 CIR 条件均值在未来 21 个交易日内的平均值，再开平方得到年化波动率预测。预测不超过 20% 时持有 SPY，否则持有 BIL。只做多、不加杠杆。窗口、阈值、成本和分割日期是本研究在运行前设定的参数，20% 为研究用的波动率阈值。论文的主动或被动策略选择图、跳跃估计和三指数实验均未复现。

## 开源同类实现

检索包括论文标题与 `2302.01816 GitHub replication`、`Heston historical returns particle filter`、`Heston UKF volatility timing`，并查找了作者配套论文、PyPI 与 QuantConnect / Quantopian 教程。原论文的作者回测代码与直接复现包均未找到。以下资源用于阅读和比较，程序代码独立编写。

- `heston-particle-filter-calibration`，仓库未标明许可。阅读了 `heston/model.py` 的 Euler 状态空间模型和粒子滤波接口，参考其区分区间收益与期初方差的时标。该实现的基础转移未使用 `rho`。本策略用已观测的当期收益冲击及估计的相关性更新期末方差，参数由滚动代理回归给出。[GitHub](https://github.com/MichaelCarloH/heston-particle-filter-calibration)
- `Volatility_Timing_Short_Volatility_Carry`，仓库未标明许可。阅读了 `realized_vol_timing/heston_ukf.py`，参考其在滚动窗口终点提取方差状态的设计。该项目用无迹卡尔曼滤波及数值似然为期权波动率策略择时，本策略使用粒子滤波及 21 日方差预测在两只 ETF 之间配置。[GitHub](https://github.com/theov07/Volatility_Timing_Short_Volatility_Carry/)
- `svolfit`，MIT。阅读了 PyPI 说明和发行包的 Heston 树模型。项目用历史收益来拟合，并用反向遍历重建潜在状态，提示短样本参数可能不稳定。这里仅使用每个信号日已完成的正向滤波结果。[PyPI](https://pypi.org/project/svolfit/)
- `hestonpy`，MIT。该包包含 Heston 与 Bates 定价、模拟和波动率微笑校准。这里采用历史 ETF 报价估计实际测度下的方差，省略期权曲面。[PyPI](https://pypi.org/project/hestonpy/)
- QuantConnect 的 Heston 教程，页面未标明复用许可。仅阅读其展示的期权曲面校准思路，本策略无需期权报价、平台数据或平台代码。[QuantConnect](https://www.quantconnect.com/learning/articles/introduction-to-options/local-volatility-and-stochastic-volatility)

## 数据、样本与成交

- 资产池固定为美股 ETF SPY 和短期国库券 ETF BIL。两只基金的纽约交易日 OHLC、拆并股和分配事件来自 Yahoo Finance，通过 Apache-2.0 许可的 yfinance 读取。公开行情端点返回 JSON，`data_cache/` 保存 yfinance 解析后的完整未筛选表的 CSV 字节，首行记录 UTC 获取时间。[SPY 行情](https://finance.yahoo.com/quote/SPY/history/) · [BIL 行情](https://finance.yahoo.com/quote/BIL/history/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 下载从 2007-07-01 起，包含预热，截止 2025-12-31。回测为 2009-01-02 至 2025-12-31。IS 为 2009-01-02 至 2023-02-28，OOS 为 2023-03-01 至 2025-12-31。OOS 从预印本发布后首个完整月份开始，延续 IS 末日的仓位及现金。
- 每个月最后一个交易日收盘后生成信号，默认在下一交易日开盘成交。数量由该时点开盘价、现金及卖出净所得确定，先卖后买。买卖各按开盘成交金额计 2 bp 佣金及 3 bp 滑点；买入预算预留全部费用。使用分数份额，剩余分配款在下次调仓开盘投入。基准买入 SPY 并持续持有，按相同成本在月度开盘再投入分配款。
- `auto_adjust=False`，使用 yfinance 已在统一拆并股份额基准上表示的开盘价和收盘价。分配单列处理，除息日前持有的份额在除息日收盘获得现金，新买份额不参与当天分配。信号与超额夏普参考分别用 SPY 和 BIL 的当期收盘价加当期分配款计算日总收益。普通夏普用零利率，波动率及夏普按每年 252 个交易日年化。换手为每个买卖腿开盘成交额占成交前开盘组合价值的累计和。

## 稳健性与运行

共实际运行 `PARAM_COMBOS_TRIED: 7`。正式配置 252 日、20% 阈值保留。只在 IS 比较 210 日和 294 日拟合窗口，18% 和 22% 的阈值，佣金和滑点同时提高至三倍，以及同一阈值下用 21 日历史实现波动率替代 Heston 预测。每个敏感性配置只改变所述设置。正式 OOS 沿用默认配置，样本外只按当时可见的数据滚动估计状态。

在本目录运行以下命令。输出先展示 IS 稳健性结果，再展示正式 IS、OOS、全期及 SPY 基准指标。最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视自查

- 信号滞后。信号窗口含月末收盘数据并在该日截断，成交落在之后的交易日。成交数量由开盘价和开盘可用现金决定，收盘价用于日终估值。
- 数据可得时间。OHLC 当日收盘后进入模型。日内和隔夜方差代理均按当日收盘归档。模型只使用已发生的分配事件，分配现金自除息日收盘计入，翌日开盘方可用于再投入。无宏观或财报输入，也无需估计其发布滞后。BIL 日总收益仅用于事后计算超额夏普。
- 拆并股及复权。审查 BIL 2017-11-30 的反向拆股，统一份额基准上的回报连续。成交和信号不读取 `Adj Close`。在同一标的内将报价、分配额按同一常数缩放时，份额按倒数缩放，市值、成交金额及基于相对变动的信号保持一致。
- IS／OOS。敏感性检验接收在分割日前截断的输入。程序对比追加 OOS 行情前后的正式 IS 每日结果。OOS 期间的每次参数更新只取该信号日及此前的窗口。

## 已知缺陷与局限

- 无独立非作者审查
- 固定选用事后仍存续的 SPY 和 BIL，存在基金选择与存续偏差。回测不依赖当前指数成分股名单，研究结论仅覆盖这组美元资产。
- IS／OOS 为回溯分割。OOS 跨越的市场环境有限，分割和参数在本次实现中预设，其日期早于实际策略设计。
- Yahoo Finance 历史价格、分配和拆并股记录可能被更新或修正。缓存保留单次下载的历史快照，缺少逐日发布版本。两基金如果同一天都缺行，交叉日历校验无法检测。无缓存时依赖 yfinance 当前版本的公开行情读取接口，后续版本和端点可能变动。[yfinance](https://github.com/ranaroussi/yfinance)
- 分配现金按除息日收盘计入，实际发放可能更晚。仿真允许分数份额及同一开盘以卖出净所得换仓，忽略结算与资金占用、税费、盘口深度、冲击及部分成交。BIL 本身承担短债价格、ETF 追踪、费用和流动性风险。
- 日度高低价和隔夜收益构成的方差代理有测量误差。重叠平滑会改变方差的自相关，漂移、均值回复及相关性可能难以在单年内估准。Euler 方差下限和参数边界影响预测，模型未强制 Feller 条件，也未区分价格跳跃和连续波动。
- 方差高低只反映一种风险维度。月频和开盘执行难以应对盘中突变，高波动时离开 SPY 也可能错过快速反弹。论文的贝叶斯与跳跃估计、蒙特卡洛主动策略选择图、MACD／RSI 规则以及 DAX、WIG20 比较均未复现。[原论文](https://arxiv.org/abs/2302.01816)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
