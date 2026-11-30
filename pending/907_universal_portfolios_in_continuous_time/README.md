# 907 · 连续时间通用投资组合的日频近似

策略将美国股票 SPY、长期美国国债 TLT 和黄金 GLD 的不同比例视为一组恒定再平衡组合。每天收盘后，用过去一段时间的价格路径估算每个恒定组合期末的理论价值，再按该价值混合各自的权重。目标只含长仓，权重和为一。用同一资产池的日频等权组合作为基准，以检验随历史路径变化的权重是否带来增益。

## 论文与实现

**Universal portfolios in continuous time: an approach in pathwise Itô calculus**，Xiyue Han, Alexander Schied，2025 年首次提交。所读正文为 2026 年 7 月修订的 v4，使用 arXiv 永久非独占许可。论文是理论研究，未指定历史数据集、样本区间、估计窗口或实盘成交规则。第 2 节建立连续正价格路径上的自融资表示，定理 3.1 用恒定组合的价值加权积分得到通用组合，定理 4.1 给出恒定组合的路径价值公式及相对于成分资产加权几何平均的界。 [论文条目](https://arxiv.org/abs/2504.11881) · [全文与许可](https://arxiv.org/html/2504.11881v4)

- 对三资产单纯形作等面积三角划分，取每个小三角形的重心作为一个等先验权重的恒定组合。默认每边分 20 段，产生 400 个积分点。
- 对每个收盘日，令 \(R\) 为最近 252 个交易日的成分资产对数总收益向量之和，\(Q\) 为逐日对数总收益向量的外积之和。恒定权重 \(b\) 的对数价值按定理 4.1(a) 近似为 \(b^\top R + \tfrac12[b^\top\mathrm{diag}(Q) - b^\top Q b]\)。用这些价值的归一化加权平均得到次日目标。滚动窗口、三只 ETF 和日频时间步长是本研究设定。
- 论文对连续路径及其二次协变差使用细化分割极限。本实现使用固定日频观测和滚动重置的理论组合价值。模拟收益另由滞后的开盘成交、持仓变化和费用生成。理论组合价值采用毛收益口径。

## 开源同类实现

- Marigold `universal-portfolios`，Feedback MIT License。在 Python 的 `UP` 实现中，固定再平衡组合逐步乘上当期的组合价格相对值，然后按累计价值混合。仓库教程提供在线组合调用范例。借鉴了按组合价值更新混合权重及区分信号时点的思路。本实现以论文的二次变差公式计算对数价值，用等面积重心网格、固定滚动窗和显式开盘成交。 [GitHub](https://github.com/Marigold/universal-portfolios) · [UP 源文件](https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/up.py) · [教程](https://github.com/Marigold/universal-portfolios/blob/master/On-line%20portfolios.ipynb) · [许可证](https://github.com/Marigold/universal-portfolios/blob/master/LICENSE) · [PyPI](https://pypi.org/project/universal-portfolios/)
- Bin Li、Doyen Sahoo、Steven C.H. Hoi 的 OLPS MATLAB/Octave 工具箱，Apache-2.0。其 UP 以随机游走在权重空间抽样，用截至前一日的价格相对值计算当日权重，并用组合换手近似扣费。本实现沿用前一日结束后形成信号的时间约束，以确定性积分代替随机抽样，并按实际模拟买卖额扣费及支付约束求解。 [GitHub](https://github.com/OLPS/OLPS) · [抽样](https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_expert.m) · [权重](https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_kernel.m) · [回测](https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_run.m) · [许可证](https://raw.githubusercontent.com/OLPS/OLPS/master/LICENSE)
- 搜索索引还列出 AdrianRasoOnGit 的 Cover 复现框架，直接访问时未能取得源码及许可证，未采用。 [索引所列仓库地址](https://github.com/AdrianRasoOnGit/universal-portfolio-framework)
- 作者的连续时间复现代码及专用 QuantConnect 或 Quantopian 笔记本未找到。检索包括 `2504.11881 Han Schied GitHub code replication`、`Cover universal portfolios simplex Python GitHub PyPI tutorial`、`OLPS UP MATLAB JMLR toolbox` 和 `Cover universal portfolio QuantConnect Quantopian notebook`。以上资料仅作阅读参考，策略实现为独立编写。

## 数据、样本与成交

- 免费日线来自 Yahoo Finance，由 yfinance 的日线解析器读取匿名图表端点。原始返回表保留全部列，以带 `# fetched_at=` 首行的 CSV 快照存入 `data_cache/`。模型使用快照中的开盘、收盘、股息及资本利得分配。交易日日历检查常规休市与样本内临时全日休市，缺行、重复行或无效报价会终止运行。 [Yahoo Finance](https://finance.yahoo.com/) · [yfinance，Apache-2.0](https://github.com/ranaroussi/yfinance) · [NYSE 日历规则](https://www.nyse.com/trade/hours-calendars) · [Cboe 历史休市说明](https://datashop.cboe.com/faqs)
- 价格从 2008-01-02 至 2026-10-30。2010-01-04 之前为预热。样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2026-10-30。样本外沿用同一配置、滚动历史和连续持仓。
- 使用 `auto_adjust=False`。Yahoo 的开盘价、收盘价和分配金额以同一拆分调整尺度表示。模型以当日收盘价加当日除息分配、再除以前收，构造向前累乘的总收益。模拟中只有隔夜持仓享有当日分配，分配于当日收盘按该资产的收盘价折算成额外份额。`Adj Close` 保存在源表中，模型和成交均不用该字段。
- 收盘 \(t\) 的信号默认在下一交易日 \(t+1\) 的开盘定量并模拟成交。定量使用该日开盘价、隔夜头寸和成交前现金。旧仓先承担隔夜价格变动，求解买卖及扣费后的目标金额，现金余额维持非负。允许分数份额及同一轮卖出所得支付买入。收盘用于当日估值及形成后续信号。
- 买卖每边均扣模拟成交额的 2 bps 成本及 3 bps 滑点。基准每日开盘等权再平衡，沿用同一扣费及定量规则。换手按买卖成交额之和除以成交前组合价值，再按 252 个交易日年化。每笔涉及单只 ETF 的非零金额买卖计一笔。超额夏普使用策略日收益减同日 BIL 总收益，BIL 仅用于事后计量。

## 参数、稳健性与前视自查

- `PARAM_COMBOS_TRIED: 6`。一套默认配置及五套单变量样本内检验。窗口分别改为 189、315 个交易日，单纯形边分段分别改为 16、24 段，另将成本和滑点一同加倍。固定等权基准无待选参数。正式结果始终采用默认配置，所有敏感性结果仅报告样本内表现。
- 信号的窗口终点为当日收盘，定量及成交最早安排在下一交易日开盘。成交日收盘及分配均不参与开盘定量。策略没有财报或宏观序列，ETF 分配按除息日纳入收盘后可用信息。拆分调整在同一资产上统一比例，信号基于同比例的价格与分配计算，份额按该尺度对应换算。没有全样本拟合。脚本在截断至样本内的输入上先完成全部检验，并逐日比对正式回测的样本内路径。

在本策略目录运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 资产池按当前仍存续的代表性 ETF 事后固定，存在幸存者偏差及资产池选择偏差。等权基准承受相同偏差，不能衡量退市、替换或不同资产范围的影响。
- 样本内外划分是历史回溯。策略选题及论文都晚于部分样本外行情，样本外切片只能检验参数锁定后的时间顺序，缺少真正前瞻留出样本。
- 模拟按同一批开盘价定量并全额成交，未刻画开盘流动性、延迟、部分成交和随成交额变化的冲击。允许碎股、即时使用卖出款及零息现金。分配在除息日收盘就以免税且无额外费用方式再投资，早于可能的实际派付日。BIL 含基金费用和市场波动，其总收益只是短期无风险利率的代理。
- Yahoo 历史报价、拆分及分配数据可能被修订，缓存只有下载时间，缺少逐日数据版本和原始发布时间。价格调整单位用于历史模拟，无法还原实际券商股数与结算。
- 日线可能跨越跳跃及隔夜间隔，逐日外积并未实现论文的细分路径极限。有限网格、滚动窗和毛收益打分替代了连续模型。开盘滞后及摩擦下的组合收益不享有论文的连续时间价值恒等式或理论界。 [论文](https://arxiv.org/html/2504.11881v4)
- 组合始终承担三类资产的市场风险。股票、长久期国债与黄金可能同时下跌。滚动权重可能在震荡期增加换手，或在新环境中迟迟无法反映风险变化。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
