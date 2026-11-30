# 743 行业 ETF 分层风险配置

已回测，待审阅。研究问题是，在相同的行业组合、估计窗口和成交规则下，沿相关性树配置风险的 HERC，与 HRP、长仓最小方差及标普 500 指数基准表现有何差异。主策略预设为 HERC，HRP 和最小方差是事先指定的对照方法。

## 论文与实现

Jaydip Sen, Arup Dasgupta, Partha Pratim Sengupta, Sayantani Roy Choudhury (2023). *A Comparative Study of Portfolio Optimization Methods for the Indian Stock Market*. [arXiv:2310.14748](https://arxiv.org/abs/2310.14748)

论文从 NSE 的 14 个行业各选若干高自由流通市值股票，另纳入 NIFTY 50，使用 Yahoo Finance 日收盘价。作者按 2019-07-01 至 2022-06-30 的数据估计权重，再以 2022-07-01 至 2023-06-30 的收益测试，并按固定目标权重加总日收益。原文按训练末期公布的名单回看训练期，测试期也只有一年。这里保留三类配置方法的比较，用固定的美国行业 ETF 组合做逐年滚动实验，年度之间让权重随价格漂移。论文的 MVP 从随机长仓权重中选最大夏普，本实现按候选任务规则用 SciPy 求长仓全投资最小方差，省去预期收益估计。论文的权重收益计算没有逐笔开盘成交和费用模型，本实现显式模拟两者。[原论文方法与结论](https://arxiv.org/pdf/2310.14748)

主策略用最近 756 个交易日的复权日收益估计协方差及相关性，以 Pearson 相关距离 `sqrt((1-rho)/2)` 做 Ward 层次聚类。HERC 每年用该窗口内的主轴坐标拟合均匀参考分布，使用固定随机种子和 64 个参考样本计算 Gap Statistic。以一标准误规则在 1 至 4 簇间选取切点，未触发时用搜索上限。沿实际树枝递归分配，子树风险取末端簇方差之和，每个子树按对侧风险所占比例获得权重，最终在簇内按资产方差的倒数分配。该分法忽略簇间协方差，属于分层风险配额近似。若统计量选中单簇，HERC 当年退化为全池逆方差。HRP 共享 Ward 树并按叶序拟对角化，递归平分资产列，各子组按逆方差组合估计风险。三种方法均为长仓、目标权重和为 1。[Gap Statistic](https://doi.org/10.1111/1467-9868.00293) · [HERC 原始方法](https://ssrn.com/abstract=3237540)

## 开源同类实现

- **Riskfolio-Lib（BSD-3-Clause）**。阅读了 HERC 源码和教程索引，参考沿真实树枝划分、累加末端簇风险、按逆风险分配及簇内朴素风险平价的算法。论文的簇间公式与风险度量描述存在歧义，本实现采用库中方差口径的分支思想，使用论文提到的模拟 Gap Statistic，库则提供二阶差分和标准化轮廓选择。成交、费用和滚动估计为本地实现，未复制代码。[HERC 源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/HCPortfolio.py) · [教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/README.md) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **PyPortfolioOpt（MIT）**。阅读了 HRP 源码及最小波动优化文档，参考叶序拟对角化、组内逆方差组合与长仓全投资约束。HRP 沿用论文的 Ward 连接方式，库的默认方式为单连接。最小方差由 SciPy 求解，未复制代码。[HRP 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/hierarchical_portfolio.py) · [最小波动文档](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/MeanVariance.rst) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- 原论文专用复现包未找到。检索使用论文全名、`2310.14748 Jaydip Sen GitHub code replication`、`HERC HRP Ward Gap Statistic Riskfolio PyPI` 和 `QuantConnect hierarchical risk parity HERC research notebook`。该论文的代码索引提供向作者请求代码的入口。[CatalyzeX 索引](https://www.catalyzex.com/paper/a-comparative-study-of-portfolio-optimization)

## 数据、时点与执行

- 使用 yfinance 免费日线 `Open`、`Close`、现金分红及资本利得派发。下载区间为 2007-06-01 至 2024-12-31，含预热。资产池为 `XLB XLE XLF XLI XLK XLP XLU XLV XLY`，九只基金在回测前已公开列名。以证券池固定在历史时点规避用当前成分股回填，仍有固定基金家族及长期存续产品的样本选择风险，也会受基金行业定义变化影响。[SEC 2007 年基金报告](https://www.sec.gov/Archives/edgar/data/1064641/000095013507007332/b67232a1nvcsr.txt) · [yfinance 历史行情接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 绩效区间为 2011-01-03 至 2024-12-31。IS 截至 2017-12-31，OOS 从 2018-01-01 起按首个交易日计。上一年最后一个交易日收盘后计算权重，默认下一交易日开盘定量并成交。旧仓承担至开盘的隔夜收益，新仓承担开盘后的日内收益。样本切分日延续已有头寸，不重置或提前结算。
- Yahoo 的 `Open`、`Close` 已按其拆分口径调整。按当日除息派发额构造向前累计的总回报价格，隔夜按 `(当日开盘价 + 当日派发额) / 前日收盘价`，日内按 `当日收盘价 / 当日开盘价`。假设旧仓所得派发在除息日开盘再投资，开盘新买入不享有该次派发。未来拆分对历史相邻价格及相同口径的派发额施加共同缩放，价格比率抵消该缩放。保留 Yahoo 对拆分及类似重组的处理，例如 2016 年 XLF 实物派发由其拆分调整隐含计入。供应商历史修订、公司行动识别和实际派发时间差异均可能影响结果。[XLF 基金重组公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
- 每笔成交收 5 bps 费用，另施加 5 bps 不利滑点。模拟按开盘价和已有数量分配可用资金，计入卖出净回款及买入总支出，使用分数份额并保留浮点计算余量。现金不计息。SPY 买入持有基准承担相同的开仓费用和滑点，BIL 的同期日总回报仅用于超额夏普。
- 指标使用扣减费用和滑点后的日收盘收益。CAGR、波动率和夏普按 252 个交易日年化，超额夏普用逐日减去 BIL 后的收益均值和标准差。换手率为开盘基准价下买卖名义额之和相对再平衡前价值的比例，按年折算，含首笔建仓。成交笔数按每次调仓的各标的净买卖统计。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 6`，包含默认 HERC、预设 HRP 和最小方差两种对照，以及三项仅在 IS 运行的 HERC 稳健性检查。两项用 630 和 882 个交易日代替 756 日估计窗口，一项把费用和滑点分别提高到 10 bps。SPY 买入持有为固定市场基准。正式 `RESULTS_JSON` 始终取默认 HERC，敏感性检查和对照的表现均不参与配置选择。

- 信号滞后。估计窗口截至信号当日收盘，成交日期至少晚一个交易日。扰动建仓日收盘价后，当日收盘估值改变，开盘定量输入保持一致。
- 发布时点。信号只用已有日收盘价及已发生的除权收益，资产池来自样本前公开记录。BIL 不进入信号、簇数选择或成交模型。
- 拆分与复权。使用 `auto_adjust=False` 获取日线与公司行动，同一交易日的派发仅计入跨除息日的隔夜收益。没有把期末复权因子或成交日收盘价格用于信号或成交定量。历史快照仍可能含供应商的事后数据修订。
- IS/OOS。参数事先设定，稳健性函数只接收截止 IS 的切片。两段均按相同规则以当时可用价格滚动估计。截断 OOS 行情后复算，样本内目标权重和日结果逐项一致。

相关结构和风险估计可能跨市场状态变化，年度更新可能反应较慢。最小方差可能集中并高度依赖协方差估计。样本是美国大型股行业代理，不能外推原论文的印度股票结论。点差、市场冲击、资金交收、税费及分红再投资的实际成交存在模拟误差。

## 运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

从本目录运行。首次运行将行情和抓取时间缓存于 `./data_cache/`，之后使用相同配置时复用该快照。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
