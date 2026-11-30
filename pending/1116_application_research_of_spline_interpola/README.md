# 1116_ application_research_of_spline_interpola

研究状态为已回测，待审查。

## 论文与策略思路

Application Research of Spline Interpolation and ARIMA in the Field of Stock Market Forecasting，Xitai Yu，2023。[arXiv 原文](https://arxiv.org/abs/2311.10759) · [全文 PDF](https://arxiv.org/pdf/2311.10759) · [arXiv 非排他分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文以一只未具名股票的 3,272 条日线为例。第 2.1 节给出的起止日期为 2010-01-04 和 2022-12-03，第 3.3 节的拟合图则标至 2022-12-31。作者对开盘价和收盘价作三次样条插值并按日期展示结果，先用 ADF 检查一阶差分后的平稳性，再结合 ACF/PACF 和 AIC/BIC 确定阶数，最后用 Ljung–Box 检查残差。第 2.7 节用逐段扩展的训练集比较不同预测长度的均方误差，第 3 节展示 2023 年 1 月的预测。论文指出，预测期越长或价格波动越剧烈，预测误差越大。

本策略保留开盘 ARIMA(2,1,2) 和收盘 ARIMA(2,1,3)，用公开的 SPY 替代原标的。每周首个交易日收盘后，分别截取最近 126 个交易日的开盘与收盘总回报对数价格，按窗口末值重定基准，以三次平滑样条拟合交易日网格（曲率惩罚 λ=1）。无漂移的 ARIMA 根据窗内平滑后的序列外推。两个模型各预测预计入场日与其后第 5 个交易日的同类价格变化，取两项对应简单收益率的均值。单模型拟合失败时采用另一模型，两者失败时沿用当前仓位。只有预测收益严格大于一次完整买卖的摩擦时才持有 SPY，否则持有零息现金。周间距会因休市变化，5 日是固定预测长度。

## 开源同类实现

未找到原论文的作者代码或复现包（none found）。检索了 arXiv 关联代码、GitHub、PyPI 及量化笔记，包括 `"2311.10759" github replication "Xitai Yu"`、`"spline interpolation" "ARIMA" stock github "Xitai Yu"`、`"Application Research of Spline Interpolation and ARIMA in the Field of Stock Market Forecasting" Kaggle replication code Quantopian PyPI` 和 `site:quantconnect.com ARIMA rolling window stock forecast`。本策略独立编写，调用下列软件库的接口。

- SciPy，BSD-3-Clause。阅读了平滑样条接口和实现，使用固定 λ 的三次曲率惩罚。论文对缺失日期做精确插值，本策略在实际交易日上平滑观测值，休市日无合成价格，成交用原始开盘报价对应的总回报单位。[接口](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.make_smoothing_spline.html) · [实现](https://github.com/scipy/scipy/blob/v1.18.0/scipy/interpolate/_bsplines.py) · [许可](https://github.com/scipy/scipy/blob/main/LICENSE.txt)
- statsmodels，BSD-3-Clause。官方教程的逐时点样本外预测用于确认训练样本截止点和多步预测接口。本策略以固定长度窗口替代教程中的扩展样本，并采用论文的两种 ARIMA 阶数和独立的次日开盘撮合逻辑。[滚动预测教程](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_forecasting.html) · [ARIMA 接口](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html) · [PyPI](https://pypi.org/project/statsmodels/) · [许可](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- yfinance，Apache-2.0。通过日线接口获取行情和分派，限定访问 `query2.finance.yahoo.com` 的公开图表接口。[日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- QuantConnect 社区 ARIMA 讨论，示例片段的许可未明确，仅供查阅。讨论用于了解滚动预测接口的预热语义，本策略使用独立的预热条件与开盘模拟。[社区讨论](https://www.quantconnect.com/forum/discussion/12511/arima-models-on-forecasting/)

## 数据与执行

- 数据为 Yahoo Finance 经 yfinance 下载的 SPY、BIL 日线和分派记录。预热从 2010 年首个交易日开始。回测为 2011-01-03 至 2025-12-31，样本内截至 2023-12-29，样本外从 2024-01-02 开始，沿用分界日前的仓位和现金。SPY 买入持有基准在回测首日开盘按相同摩擦买入，持有至期末估值。超额 Sharpe 每日减去 BIL 的同期总回报，再用超额收益自身的波动率年化。
- `auto_adjust=False`，Yahoo 的开收盘价已按拆股统一股数基准。本地从头累计分派再投入系数，除息日计入隔夜持有者的权益，并按该日开盘再投入。开盘价格和成交数量仅依赖已发生的分派、当日开盘和此前资金；当日收盘用于期末估值和之后的信号。[Yahoo Finance 价格调整说明](https://help.yahoo.com/kb/SLN28256.html)
- 信号生成于每周首个交易日收盘后，默认推迟 1 个交易日在常规开盘成交。手续费单边 2 bps，滑点单边 3 bps，买卖分别以开盘价加减滑点后按成交额收费。买入数量按扣除两项摩擦后的现金预算计算，现金余额不会为负。只在多头和现金之间切换，允许零碎单位。期末以收盘估值。
- 缓存位于 `data_cache/`，记录首次下载的 yfinance 原始表 CSV 字节与头部 `# fetched_at=` 的 UTC 时间。遇到缺价或两标的日线日期不一致时终止。每笔进场、出场各计一笔交易，换手率为实际成交名义金额相对开盘成交前组合价值的日均比例乘以 252。

在本目录使用以下命令运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 5` 含默认配置。四项稳健性试验均在样本内完成，分别将 λ 改为 0.5 和 2、取消样条（λ=0）以检查对平滑的依赖，以及将单边滑点提高到 8 bps 并同步提高预测收益门槛。`RESULTS_JSON` 使用 `config.yaml` 固定的默认模型和摩擦。
- **信号与成交滞后**由实际交易日控制。周内首个交易日可由当前及以前的交易日判定。每次样条与 ARIMA 只读取截至信号收盘的窗口，信号按交易日行向后移动，份额以成交开盘估算。
- **数据可用时间**按收盘后的常规日线和除息日开盘可知的分派处理。信号只依赖 SPY 行情及分派。BIL 只用于事后计算同期超额收益。
- **拆股与分派**使用同一拆股股数基准，窗口内只使用相对对数价格。统一的后续拆股价格比例会在相对价格和收益率中抵消，分派系数仅使用当前或之前的除息日与开盘信息。
- **样本切分**以样本内截止日截断稳健性试验的模型输入。默认阶数和参数固定，样本外逐周更新拟合系数时只读取当时已经结束的交易日。
- 用行情扰动复核了时序。更改样本外价格和分派后，分界前的信号保持一致。更改成交日收盘价后，该日信号、开盘成交数量和换手保持一致。另检查了拆股比例、除息日分派和进出场费用的计算。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 和 BIL 是事后固定且持续存续的 ETF。单标的结果有选择偏差，无法代表含退市或清盘产品的历史标的池。
- 样本外分界虽位于论文发布之后，仍是历史数据上的回顾式切分。未覆盖前瞻观察期，样本内稳健性也无法衡量其他标的和市场制度下的稳定性。
- 论文未披露标的或原始行情供应商。本策略未重建其日期缺失插值、ADF 与 AIC/BIC 选阶、白噪声检验、扩展窗口误差比较和 2023 年 1 月的水平预测。论文绘图日期与样本说明存在出入，预处理是否在每次训练前重新截断也未交代。其价格预测误差不能直接说明成本后的择时收益。[原论文](https://arxiv.org/pdf/2311.10759)
- Yahoo 的日线、拆股和分派为下载时可见的历史快照，后续可能修订。没有逐日快照可检查历史发布遗漏。两个标的同时缺少某个交易日时，日期比对可能无法发现。初次拉取依赖 Yahoo 图表接口和 yfinance 的日线解析器，公开接口或库版本变化可能影响复跑。
- 日频开盘只近似成交条件。模拟允许零碎单位、立即再投入除息分派和即时动用卖出资金，并采用固定滑点、零息现金。不计税、分派实际到账延迟、成交容量、冲击、部分成交或结算限制。BIL 自身有净值波动和费用。
- 平滑会削弱突发跳跃，并可能产生短期自相关。固定窗口和模型阶数在结构突变或高波动时可能失效。长短交易周使固定预测长度与实际持有期不完全一致。按周切换有信号滞后和错失上涨的风险。滑点试验同时改变选仓门槛，结果包含资金暴露变化的影响。
