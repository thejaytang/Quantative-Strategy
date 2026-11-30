# 914 Cholesky 分解稀疏切线组合

研究状态为已回测，待 Gatekeeper 审查。

## 论文与策略

Hyunglip Bae, Haeun Jeon, Minsu Park, Yongjae Lee, Woo Chang Kim（2025），*A Cholesky decomposition-based asset selection heuristic for sparse tangent portfolio optimization*，CC BY 4.0。[论文](https://arxiv.org/abs/2502.11701)

论文的 OSCAR 先求全资产切线方向，再把方向变换到协方差的 Cholesky 坐标，按坐标绝对值选出前 `k` 个候选，最后在候选内重新求权重。本文实现按论文第 2 节的记号使用下三角矩阵 `Σ = L Lᵀ`，因此对 `w ∝ Σ⁻¹μ` 有 `Lᵀw ∝ L⁻¹μ`，可直接用三角方程得到排序分数。论文用 2014 年 1 月至 2023 年 12 月 Yahoo Finance 日收盘价，在 EuroStoxx50、FTSE100、S&P100、KOSPI200、Nikkei225 和 S&P500 的固定子集上比较目标夏普、求解时间和入选重合率。成员在该十年内发生变动的公司被排除。CPLEX 对照有一天求解时限。[全文第 2 至 4 节](https://arxiv.org/html/2502.11701v1)

这里把相同的三步法用于跨资产 ETF。每月用最近 252 个交易日的收益估计相对 BIL 的日均超额收益，协方差用资产日总收益的样本估计，并向其对角部分收缩 10%。ETF 按配置中的固定顺序进入分解，取前四个候选，对应论文试验中的 20% 基数档。最终通过非负最小二乘求最大夏普方向并归一化，只做多。候选预期超额收益均不为正时保留现金。以上滚动窗口、收缩、做多限制和现金规则属于研究设定。

## 开源同类实现

- 本论文作者代码及独立 OSCAR 复现包 `none found`。检索了 arXiv 的代码入口、GitHub、PyPI 与 QuantConnect/Quantopian 风格教程，关键词包括 `2502.11701 OSCAR Bae Jeon replication code`、`Optimize Select with Cholesky OSCAR github`、`sparse tangent portfolio Cholesky PyPI`、`QuantConnect Quantopian sparse maximum Sharpe Cholesky portfolio notebook`。
- PyPortfolioOpt（MIT）`EfficientFrontier.max_sharpe` 用变量代换把正超额收益下的最大夏普问题转成凸二次问题，并对无正超额收益的情形作显式检查。这里独立推导并用 SciPy 非负最小二乘求候选子集的方向，把无正超额收益作为持有现金的规则。候选由 OSCAR 生成，调仓与成交由本脚本逐日模拟。[源代码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI 与许可证](https://pypi.org/project/pyportfolioopt/)
- SparsePortfolioSelection.jl（MIT）用二元入选变量和外逼近割平面显式处理基数约束。它帮助核对显式约束与启发式预选的差异。这里采用 Cholesky 排序预选和候选内连续优化，保留论文的计算结构。[源代码](https://github.com/ryancorywright/SparsePortfolioSelection.jl/blob/master/src/miop_formulation.jl) · [许可证](https://github.com/ryancorywright/SparsePortfolioSelection.jl/blob/master/LICENSE.md)

策略代码为独立实现。行情读取调用 yfinance（Apache-2.0）的日行情解析器。[yfinance](https://github.com/ranaroussi/yfinance)

## 数据、样本与成交

- Yahoo Finance 的美国上市 ETF 美元日行情与公司行动，通过 yfinance 读取。资产池含 20 只覆盖股票、债券、房地产、黄金和商品的 ETF。SPY 开盘买入并持有作为基准，BIL 日总收益作为超额收益参照。数据自 2012 年起用于预热。回测 2014 年 1 月至 2025 年 12 月，样本内为 2014 至 2019 年，样本外为 2020 至 2025 年，切分时延续持仓。原始缓存保存 yfinance 返回表的 CSV 序列化字节，首行为 UTC 获取时间。Yahoo 的接口响应格式为 JSON，缓存保留库返回的各列。
- 每月首个交易日前的收盘形成信号，默认在下一交易日开盘成交。按开盘前现金及旧仓位开盘市值计算成交金额，先卖后买，买入根据扣除费用后的可用现金等比缩减。手续费和滑点默认分别为 5 和 5 个基点，买卖两侧各按成交名义金额收取。SPY 计入首次买入的相同摩擦。现金收益设为零。
- 使用 yfinance `auto_adjust=False` 的拆股调整开盘价和收盘价。`Adj Close` 仅保留于原始缓存。除息日把现金股息及资本利得分派加到旧仓位隔夜回报中，按当日开盘价模拟再投资。新成交仓位只计开盘至收盘的价格变动。滚动信号和 BIL 参照使用同口径的日总收益。即使之后发生拆股，早期价格和分派的共同缩放在收益比率中抵消。
- 输出的收益、波动率、夏普及换手按每年 252 个交易日计算。普通夏普用策略日收益，超额夏普用策略日收益减 BIL 日总收益。年化换手为买卖成交金额之和除以当日成交前组合市值后按交易日年化，成交笔数按每次实际调整的 ETF 计数。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。参数见 `config.yaml`。

## 参数敏感性与前视自查

- `PARAM_COMBOS_TRIED: 6`。默认配置运行全期。其余五项仅运行样本内，逐一变更窗口为 189 或 315 日、候选数为 3 或 5、交易摩擦为默认的两倍。默认设定按候选研究窗口及论文基数档固定，样本内敏感性、样本外数据和基准结果均不参与参数选择。
- 信号窗口结束于信号日收盘，默认至少滞后一个交易日。成交尺寸依据开盘价、旧仓位及现金，成交日收盘价仅用于盘后估值及随后的信号。
- 信号仅使用已结束交易日的行情与已生效的公司行动。不使用宏观发布值或财报。隔夜分派仅归属除息日前持有的仓位。
- 拆股按 Yahoo 行情口径处理，分派使用除息日记录，权重估计只使用窗口内收益率。样本内敏感性的数据在切分日截断，样本外每次估计仍只访问该信号时点可见的历史。
- 在原始行情上扰动首次成交日的收盘价，开盘目标及成交金额一致。扰动或删去样本外行情，样本内逐日收益和交易明细一致。用同一拆股倍数缩放一只 ETF 的全段价格及分派，隔夜与日内收益一致。逐次检查开盘再平衡的现金非负、持仓数上限和扣费后资金守恒。

## 已知缺陷与局限

- 无独立非作者审查
- 资产池为事后固定的当前存续 ETF，存在存续与资产池选择偏差。ETF 及其指数也会在样本中变更。样本外是回顾性时间切分，其中包含论文发布前的历史，无法提供前瞻实盘证据。
- OSCAR 代理问题的入选集合未必是原基数问题的最优集合，Cholesky 坐标对资产输入顺序敏感，资产相关性高时近似误差可能扩大。滚动均值易受估计噪声影响，集中权重、资产相关性变化和频繁换仓都可能放大损失。[论文第 2、4 节](https://arxiv.org/html/2502.11701v1)
- 论文的六个股票样本、可做空权重、CPLEX 对照、入选重合率与协方差诊断未复现。此处是带交易摩擦的跨资产 ETF 滚动应用，基准为 SPY，股债风险敞口可能不同。[论文第 3 至 5 节](https://arxiv.org/html/2502.11701v1)
- 开盘成交按给定价与统一基点摩擦模拟，假设可用分数份额、同次卖出资金可用于买入、分派可在除息日开盘再投资。实际支付时滞、价差、容量、冲击、结算和税费可能改变结果。开盘价用于确定尺寸和模拟成交，现实中同时观察并按该价完成组合成交可能困难。空置现金不计息，BIL 本身有费用、价格波动与分派时点效应。
- 数据是下载时的历史版本，Yahoo 可能回补或修订行情及公司行动，缺少独立的历史版本与发布时间档案。共同拆股尺度的抵消依赖 Yahoo 对价格与分派使用一致口径。缓存 CSV 以 yfinance 返回表为原始输入，保留其解析后的数值。[yfinance](https://github.com/ranaroussi/yfinance)
- 新下载依赖 Yahoo 公开行情端点与 yfinance 1.8 的日行情解析器。端点或库接口变更可能影响重新获取数据。回测要求所有标的具有对齐的日行情，出现缺失会中止。[yfinance](https://github.com/ranaroussi/yfinance)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
