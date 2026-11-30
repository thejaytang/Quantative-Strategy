# 961 · 广义失望厌恶下的动态配置

研究回测，待 Gatekeeper 审查。

## 论文与策略

- **Dynamic portfolio selection under generalized disappointment aversion**，Zongxia Liang, Sheng Wang, Jianming Xia, Fengyi Yuan，2024。arXiv 非独占发布许可。[论文入口](https://arxiv.org/abs/2401.08323) · [2024 年第 2 版](https://arxiv.org/pdf/2401.08323v2) · [2026 年第 3 版](https://arxiv.org/html/2401.08323v3) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)
- 论文的确定性等价依赖未来收益分布，低于内生阈值的结果按失望厌恶强度加罚。作者以局部偏离刻画时间一致的连续时间均衡。第 4.1 节采用单风险资产的 Black–Scholes 模型、假设漂移与波动率及零无风险利率做数值实验，原文没有历史市场样本、实盘成交或实证收益序列。
- 保留第 2 版式 (4.1) 与 (4.2) 的对数效用数值求解，采用实验设定 `ρ=1`、`β=0.5`、`δ=0.9`、三年模型期限。每次以过去 252 个交易日 SPY 相对 BIL 的总收益对数比估算年化方差 `σ²` 和算术漂移 `μ`。将两者在模型期限内视为常数，求解内生失望阈值及累计方差的常微分方程，再用 GDA 风险容忍度乘以 `μ/σ²` 得到股票权重。
- 实证适配采用月度滚动期限、仅做多、不加杠杆，股票目标权重限制在 `[0, 1]`，其余配置 BIL。权重限制在求解之后施加。论文的固定终点连续时间均衡及其证明适用于原模型，实证适配以滚动权重为研究对象。

## 开源同类实现

- 未找到 C377 的作者代码或直接公开复现。检索词包括 `"2401.08323" implementation code github quantconnect quantopian pypi`、`"Dynamic portfolio selection under generalized disappointment aversion" Liang Wang Xia Yuan code numerical example github replication`、`"generalized disappointment aversion" "portfolio choice" software replication scripts matlab GitHub code quantopian quantconnect`。作者发表列表为 C377 提供论文链接，页面没有附代码，页面许可未标注。[作者发表列表](https://fy-yuan.github.io/publications/)
- SciPy 数值实现，BSD 3-Clause。使用公开 `brentq` 接口解标量隐式阈值，使用 `solve_ivp` 从终端零方差反向积分。方程和信号来自论文第 4 节，数值例程由已安装的库提供，策略代码独立编写。[求根源码](https://github.com/scipy/scipy/blob/main/scipy/optimize/_zeros_py.py) · [积分源码](https://github.com/scipy/scipy/blob/main/scipy/integrate/_ivp/ivp.py) · [许可](https://github.com/scipy/scipy/blob/main/LICENSE.txt)
- statsmodels Markov Switching Regression 示例，BSD 3-Clause。示例演示了切换均值和方差并绘制事后平滑状态概率。论文第 3 版使用可观察的一次漂移切换，策略采用第 4 节的确定性系数近似及仅向后看的滚动估计。示例仅供方法比较。[示例源码](https://github.com/statsmodels/statsmodels/blob/main/examples/python/markov_regression.py) · [许可](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- yfinance 行情与分派处理源码，Apache-2.0。经由其公开接口抓取日线及公司行动，保留价格与分派两个字段，由回测自行计算除息日收益和开盘成交。[行情源码](https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py) · [许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)

## 数据、时间和成交

- 唯一行情来源为 Yahoo Finance 公共日线，通过 yfinance 下载 SPY 与 BIL。请求区间为 2007-06-01 至 2025-12-31，较早数据用于预热。缓存保存下载表原样序列化的 CSV 字节，首行记录 UTC 抓取时间。
- 正式区间 2009-01-02 至 2025-12-31。IS 截至 2018-12-31，OOS 从 2019-01-02 开始。全期为一条连续路径，OOS 以原持仓及已知历史开始。基准为同日开盘买入持有 SPY，扣除一次建仓成本。超额夏普使用同期 BIL 总收益，首日两侧均从开盘计收益。
- 每月首个交易日开盘调仓。默认信号来自前一交易日收盘及之前的 252 个日收益，开盘按可观察开盘价和当时仓位确定成交名义金额。对每笔 ETF 买入和卖出各收取 2 bp 成本及 3 bp 滑点。以卖出所得扣费后覆盖另一腿买入和费用，初始建仓先预留费用，组合现金余额始终非负。
- 价格口径为 `auto_adjust=False`，Yahoo 开盘、收盘及每份分派已统一到拆股调整后的口径。用开收盘原始字段及除息日分派构造总收益。分派模拟在除息日开盘按该 ETF 开盘价再投资，归属此前持仓。逐日使用相邻价格比率，成交计算不读取 `Adj Close` 或当天收盘价，也不重复应用拆股倍数。[Yahoo 字段口径](https://finance.yahoo.com/quote/BIL/history/)
- 年化采用 252 个交易日。换手率是日内各腿实际模拟成交金额之和除以开盘交易前组合价值，再取年化平均。成交次数逐腿计数。默认路径首先投入单位资金，末日按收盘价估值。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 6`，含 1 组正式配置、4 组单变量邻近敏感性检验（`β=0.35/0.65`、`δ=0.85/0.95`）与 1 组 `β=0` 的期望效用对照。所有替代规格仅运行在 IS，以检查收益与换手对偏好参数的敏感性。正式路径固定使用论文参数，基准及同配置复跑不另计规格。
- 信号滞后检查覆盖月初交易日与信号日映射。开盘成交金额只依赖历史及开盘数据，修改成交日收盘价只会影响当天收盘估值和此后的信息。
- 可得性检查采用历史交易日收盘后的行情作信号，开盘映射采用已交易日期。除息日分派视为开盘已知。策略没有宏观发布或修订序列。
- 公司行动检查覆盖 BIL 于 2017-11-30 的反向拆股及分派再投资。使用相邻价格比率，拆股口径下同一区间内的比例缩放相互抵消。IS/OOS 检查重跑截断到 IS 的输入并比对共同期间，正式参数及报告分割日期独立于替代规格表现。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 BIL 是事后指定且存续的美国 ETF。宽基基金降低逐股存续偏差，这两个存续载体的筛选与美国市场代表性仍限制外推。
- IS/OOS 按历史日历事后划分，OOS 是回顾性的时间留出，论文发布日期晚于部分回测日期。结果可能受到研究候选筛选及试验多重性影响。
- 论文的连续交易、固定终点、确定性系数和零息账户是理论假设。月度滚动估计、截断权重、BIL 代理及执行成本均属额外改动。原论文的多风险资产推导、`δ>1`、纯失望厌恶的 `δ=1` 极限、第 2 版随期限变化的风险厌恶及第 3 版随机切换漂移均在本回测适用范围之外。[论文](https://arxiv.org/abs/2401.08323)
- 过去一年的漂移估计噪声较大。常参数对数正态模型弱化厚尾、跳跃和波动聚集，滚动期限与月底集中调仓会改变风险敞口。BIL 承担费率、久期、跟踪和基金市场价格风险。
- 开盘模拟采用小数份额与同时成交，以固定滑点和费用近似成交摩擦，分派当日再投资先于实际到账。未建模开盘竞价深度、冲击、税、最低费用、结算时差及末日清仓。
- Yahoo 历史行情和分派是抓取时的快照，可能事后补录或修订，缺少同期版本。同步缺失的交易日可能无法从两只基金的行情中识别；日线也不记录历史分派消息的首次公布时间。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
