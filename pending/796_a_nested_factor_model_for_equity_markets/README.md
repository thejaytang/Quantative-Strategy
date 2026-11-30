# 796_ a_nested_factor_model_for_equity_markets

研究用途，待审查。

## 来源与思路

**A Nested Factor Model for Equity Markets: Reconciling Multifractal Stock Returns and Rough Index Volatilities**，Othmane Zarhali, Cecilia Aubrun, Emmanuel Bacry, Jean-Philippe Bouchaud, Jean-François Muzy，2025（arXiv 首发）。阅读了修订版第 5–8 节及附录 H。 [arXiv 原文](https://arxiv.org/abs/2505.02678)

论文将个股收益分解为市场与残差，再将各部分对数波动率分解为共同与特有成分。作者用 Yahoo Finance 日 OHLC 和 Garman–Klass 方差，先拟合收益协方差的非对角部分，再用载荷加权方差代理共同因子，经高斯化后用二阶协方差矩的 GMM 估计 Hurst 指数。第 7.1 节用 2016–2019 年的标普 500 样本比较不同规模的成分股组合，第 7.2 节在修订版用 1994 年初至 2026 年初的 243 只全期成分股研究特有波动。论文指出，小样本难以抵消残差，因子二次变差代理有偏，接近零的特有 Hurst 指数难以区分。单因子框架对行业残差波动、杠杆效应和 Zumbach 效应留有研究空间。 [论文方法与实证](https://arxiv.org/html/2505.02678#S5)

本研究检验共同波动能否为 SPY 控制风险敞口。每周在截至信号日的 504 个交易日内，用行业 ETF 相对 SPY 的收盘总回报回归估计 β。仿照论文式 (44)，行业因子盘中方差以 `Σ(β² × GK) / Σβ⁴` 代理，再与 SPY 盘中 GK 等权混合，并加入 SPY 隔夜对数收益的平方。每次用当期窗口重新估计载荷并构造该窗口的方差历史。对聚合后的对数方差计算二阶结构函数，以对数斜率的一半估计 H，向论文采用的 0.11 收缩并限制在配置区间内。采用离散粗糙波动核预测自成交日起五个交易日的方差，按目标年化波动率 15% 除以预测波动率设置 SPY 权重，上限为 100%，余额留作零利率现金。行业 ETF 仅提供信号。连续时间嵌套模型、高斯化、个股残差估计和 GMM 均属于原文的统计建模；ETF 载荷、离散预测和仓位规则是本研究的简化与扩展。 [论文校准方法](https://arxiv.org/html/2505.02678#S5) [粗糙波动预测公式](https://arxiv.org/html/1410.3394#S5)

## 开源同类实现

未找到 C327 的公开原样复现（none found）。查阅了论文的代码入口，并在 GitHub、论文复现资源、QuantConnect/Quantopian 和 PyPI 中组合搜索 `2505.02678 Zarhali replication code`、`Reconciling Multifractal Stock Returns GitHub`、`rough volatility Hurst Garman Klass` 和 `rough volatility forecasting Python notebook`。

- Florian Bourgey 的 QuantMinds Workshop Python 教程（GPL-3.0）。阅读第一讲的 Hurst 估计和方差预报函数，参考有限历史的粗糙核及对数正态均值修正。这里改用积分得到每个交易日区间的权重、用滚动 ETF 窗口估计参数并预测持有期方差。 [教程](https://github.com/fbourgey/RoughVolatilityWorkshop2024/blob/main/QM2024_1_Econometrics.ipynb) [许可](https://github.com/fbourgey/RoughVolatilityWorkshop2024/blob/main/LICENSE)
- Michael Lumor 的 RoughVolLab（MIT）。阅读其多矩阶结构函数拟合及噪声审计，参考对数增量矩的尺度关系与代理噪声风险。这里固定二阶矩、在单条滚动因子序列上拟合并采用论文先验收缩。 [估计实现](https://github.com/Michaellumor/roughvollab/blob/main/layer1c_roughness_audit.py) [许可](https://github.com/Michaellumor/roughvollab/blob/main/LICENSE)
- 另找到两项相关研究。Elisa Battista 比较 RFSV 与 HAR-RV 的预测，Anthony Gedeon 使用日 GK 和逐期重估比较多类模型。这里采用双方均未研究的标普行业共同因子及 SPY 周频配置。PyPI 的 `hurst-estimators` 提供通用估计器，本策略直接实现固定二阶矩估计。策略的估计、成交与回测代码独立编写。 [预测比较](https://github.com/elisabattista/rough-volatility-forecasting) [日 GK 应用](https://github.com/AnthonyGedeon04/market-risk-forecasting) [PyPI](https://pypi.org/project/hurst-estimators/)

## 数据与执行

- `yfinance` 提供免费日 OHLC。SPY 是模型标的及买入持有基准，九只早期 Select Sector SPDR ETF 是信号池，BIL 的收盘总回报仅用于计算超额 Sharpe。数据缓存在 `data_cache/`，程序打印首次下载的 UTC 时间。 [早期行业基金资料](https://www.sec.gov/Archives/edgar/data/1222333/000119312517295782/d464950dfwp.htm)
- 预热请求自 2007-06-01 起。正式样本为 2010-01-04 至 2025-12-31，样本内截至 2019-12-31，样本外从 2020-01-02 开始。样本外沿用同一套配置，滚动估计随信息更新，跨年延续持仓。这是历史样本切分，覆盖论文发布前的行情。
- 每周首个交易日开盘调仓，配置默认使用上一交易日收盘后已知的 OHLC。旧仓承担到调仓开盘的隔夜变动，按开盘价值、目标权重及可用现金确定成交量，新仓承担开盘至收盘的变动。成交额双向计费，每次成交扣 5 bps 成本和 5 bps 滑点；买入金额含费用受现金约束。基准在首日开盘建仓后持有，采用同样的建仓费率。
- 价格采用 `yfinance auto_adjust=True` 的拆分与股息调整 OHLC。只用单标的价格比值模拟可分割的总回报敞口，同日 OHLC 的调整乘数相消，之后的公司行动对历史区间的共同乘数也相消。股息以总回报代理处理，不单独模拟到账日、税费与整股成交。 [调整实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/utils.py)
- 每个交易日记录收盘到收盘收益，首日从初始现金计量。年化交易日数为 252，换手为单边成交额除以成交前开盘组合价值再年化，成交笔数统计实际发生的 SPY 买入或卖出。超额 Sharpe 使用当期策略日收益减 BIL 日总回报。

## 稳健性与前视检查

`PARAM_COMBOS_TRIED: 5`。正式配置一次。其余四项仅使用样本内日期，分别为 441 和 567 日滚动窗口、只用 SPY 方差及成本和滑点各翻倍。正式指标来自预设的 504 日配置。基准、数据检查和相同配置的因果检查不计入参数试验。

- 信号与成交。程序检查信号日期早于成交日期，修改一次成交日的收盘、高、低后核对该日信号和开盘成交不变。
- 数据可用时间。信号输入仅限当时已收盘的 ETF 日 OHLC。BIL 只用于报告超额指标。
- 拆分与调整。程序给每只 ETF 的历史 OHLC 乘以独立的固定乘数，核对比值构造的信号及收益不变。
- 样本分离。稳健性只收到截至样本内末日的数据，程序将完整历史中的样本内记录与截断运行逐项比较。

## 风险

固定使用早期行业 ETF 避免用今日标普成分股回填历史，样本仍有存续基金筛选偏差。行业成分及分类随时间变更，小规模基金池与相关残差削弱了论文大样本近似在这里的适用性。日 OHLC 和隔夜跳变只提供粗略方差代理，H 对噪声、窗口和市场状态敏感。周频信号在跳空或快速回升时可能反应较慢。开盘价和固定摩擦仅近似实际流动性，历史报价也可能被数据供应方修订。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
