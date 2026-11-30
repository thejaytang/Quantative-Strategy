# 825_ improving_bayesian_optimization_for_port

待审阅 · 已回测（仅研究）

## 论文与策略

*Improving Bayesian Optimization for Portfolio Management with an Adaptive Scheduling*，Zinuo You、John Cartlidge、Karen Elliott、Menghan Ge、Daniel Gold，2025（arXiv 首次提交与 ICAAI 会议年份），2026 年更新的 v4 正式版采用 CC BY 4.0。[论文条目](https://arxiv.org/abs/2504.13529) · [v4 全文](https://arxiv.org/html/2504.13529v4)

论文用树结构 Parzen 估计器（TPE）区分得分较高与较低的超参数，按拟合密度之比寻找下一组参数。评价函数同时考察夏普比率的均值和方差，以余弦调度逐步提高方差惩罚，并对重要性比率截尾。论文在三种黑盒组合模型和四种行情设定中各使用 500 次评估。模型包括趋势跟随、均值回归和阈值混合。四种行情分别是约一年高波动、约三年稳定牛市，以及约五年和四年的横盘期。作者因商业限制只披露了场景类别和大致长度，具体标的、日期、回测设置与参数未公开。

本实现以公开的跨资产 ETF 配置作为评价函数。每月以快、慢两档相对 BIL 的总回报趋势估计超额收益，以近期相对 BIL 的收益估计向对角矩阵收缩的协方差，求解长仓均值–方差配置。风险资产有单只权重上限，BIL 承接剩余配置比例。TPE 搜索快慢窗口、协方差收缩强度及风险厌恶系数。样本内各候选均从相同初始状态独立回放，使用三个顺序子区间的扣费后 BIL 超额夏普作为重复观测。离散核、有限评估预算、公开组合评价函数与统一终点惩罚下的候选选择是本实现的设定。

## 开源同类实现

- **作者的 TPE-AS 参考实现**。公开仓库与包配置未标明代码许可证，仅读取并借鉴了方法。`custom_tpe.py` 和 `objective.py` 说明了如何用较稳定的候选拟合目标密度，以及如何用截尾后的重要性比率调整方差项。本实现独立编写离散核，在未评估的格点上计算采集函数，用样本内的历史子区间取代合成噪声，并在同一终点惩罚下比较已评估的候选。[仓库](https://github.com/pixelhero98/TPE-AS) · [采样器](https://raw.githubusercontent.com/pixelhero98/TPE-AS/main/src/tpeas/custom_tpe.py) · [目标函数](https://raw.githubusercontent.com/pixelhero98/TPE-AS/main/src/tpeas/objective.py)
- **Optuna**（MIT）。阅读了 TPE 采样器及教程，借鉴按目标值分组、对数密度相减与随机启动的做法。本实现自行实现离散格点上的平滑及密度比，并加入论文的余弦调度和截尾方差惩罚。无 Optuna 运行依赖。[仓库](https://github.com/optuna/optuna) · [TPE 源码](https://github.com/optuna/optuna/blob/master/optuna/samplers/_tpe/sampler.py) · [教程](https://optuna.readthedocs.io/en/v4.0.0/tutorial/10_key_features/003_efficient_optimization_algorithms.html) · [PyPI](https://pypi.org/project/optuna/)
- 另外以 `"2504.13529" portfolio implementation GitHub PyPI Quantopian QuantConnect notebook TPE-AS` 和 `"Bayesian optimization" "portfolio" tree parzen estimator GitHub QuantConnect Quantopian PyPI backtest` 寻找复现包与组合笔记本，未找到独立复现论文金融回测设置的公开实现。

## 数据、样本与执行

- 数据为 Yahoo Finance 免费日线，经 yfinance `PriceHistory` 读取。每只基金的 yfinance 原始返回表直接序列化为 `data_cache/` 下的 CSV，首行记录 UTC 抓取时间。启动时复用这些快照。风险资产为 SPY、EFA、EEM、IEF、TLT、GLD、VNQ，BIL 用作防守敞口和超额夏普的基准。[yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance) · [日线接口文档（Apache-2.0）](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 预热从 2007-06-01 开始。样本内交易从 2009-01-02 到 2017 年末，用预设起始配置回放。TPE 仅以该段数据校准，分别统计 2009–2011、2012–2014、2015–2017 三段表现。样本外为 2018-01-02 至 2025-12-31。参数在 2017 年最后一个交易日收盘后确定，首个样本外开盘起沿用该组参数，此后只滚动更新信号输入。现金、份额与待结算分派跨样本边界连续。
- 月初首个交易日以前一交易日收盘为信号截点。按当日开盘价计算份额和交易预算。卖出所得可用于同一开盘的买入，资金不足则同比例缩减买入量，每方向计 2 bps 交易费用和 3 bps 滑点。剩余现金不计息。
- `auto_adjust=False`。Yahoo 日线开盘及收盘价按拆分调整，分派独立计入。信号与 BIL 对照序列使用由收盘价和除息日分派合成的总回报。模拟使用拆分调整份额，按除息日前持有的份额在除息日收盘确认应收，25 个交易日后才可用于买入。
- 基准为 SPY，按相同开盘成交规则和费用买入，月初把已结算分派再投入。换手率按买卖双边开盘名义金额除以开盘时的组合价值，再按日均值年化。成交数按标的和方向计数。

## 运行与稳健性

在本目录运行以下命令。输出样本内、样本外、全段及 SPY 基准统计，末行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED: 41`。实际评估 36 组校准候选（包含预设起始配置）、4 组邻域敏感性配置和 1 组高成本配置。敏感性检验在样本内分别将快窗口改为 105 或 147 日、风险厌恶系数改为 3 或 5。高成本配置将单边费用和滑点加倍，沿用预设起始模型。稳健性回放只使用样本内数据，主结果使用 `config.yaml` 中预先定义的校准流程与费用。

## 前视自查

- **信号与成交滞后**。逐个核对信号索引早于成交索引。扰动首个样本外成交日的收盘价后，同日目标、开盘成交份额及剩余现金一致。
- **数据发布时间**。价格信号有一个交易日滞后。分派在除息日收盘入账，使用固定延后到账口径。用受控现金回放检查开盘前持有的份额取得分派，分派到期前无法为买入提供资金。策略的输入为市场日线和公司行动，不用财报或宏观发布序列。
- **拆分与复权**。检查 EEM 2008-07-24 一拆三和 BIL 2017-11-30 反向拆分附近的开盘及前收盘价格衔接。把一只 ETF 的价格和每份分派统一缩放后，收益序列与组合结果一致。
- **样本内外隔离**。扰动样本外价格和公司行动后，校准输入、样本内目标及完整样本内逐日回放一致。正式运行另断言全段回放的样本内前缀与独立样本内回放逐日相等。

## 已知缺陷与局限

- 无独立非作者审查
- 资产池由事后选定的固定存续 ETF 构成，存在存续偏差与资产选择偏差。样本切分也是事后历史切分，对后续实时表现的推断有限。
- 论文的具体标的、市场日期、黑盒模型、参数和回测细节未公开。本实现只检验一个公开的跨资产趋势及均值–方差组合，使用较小搜索预算、离散搜索空间与三段历史子样本近似重复观测。分段得分可能相关，有限样本下的稳定性目标和经验重要性比率仍可能偏误。本回测未单独比较 TPE-AS 与无调度 TPE 或随机搜索，无法识别优化器自身的增益。[论文 §4–§5](https://arxiv.org/html/2504.13529v4)（CC BY 4.0）
- 开盘模拟采用单一日线价格、固定滑点、可分割份额和卖出资金即时复用。实际成交受竞价、深度、最小交易单位、结算及市场冲击影响。现金不计息，分派付款采用固定延迟近似，未使用真实付款日，税费与预扣税未建模。
- 使用 Yahoo 的回溯日线及公司行动快照，缺少逐日历史版本与公告时刻，日线及分派可能被修订。拆分后的统一计价单位对本模型的比例计算不变，但不能校复数据源错报。
- 历史趋势与协方差对市场切换敏感。股债同时下跌或相关性快速上升时，分散化与风险估计可能失效。BIL 的市场价格与分派是短债回报代理，仍受 ETF 费用、流动性与价格波动影响。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
