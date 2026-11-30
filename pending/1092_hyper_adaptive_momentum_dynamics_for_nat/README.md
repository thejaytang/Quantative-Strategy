# 1092｜精确基数约束的三阶 ETF 配置

状态为已回测，待 Gatekeeper 审阅。研究候选为 C552。

## 论文与策略

*Hyper-Adaptive Momentum Dynamics for Native Cubic Portfolio Optimization: Avoiding Quadratization Distortion in Higher-Order Cardinality-Constrained Search*  
Greg Serbarinov，2026 年。arXiv 永久非独占分发许可。[论文](https://arxiv.org/abs/2603.15947) · [全文](https://arxiv.org/html/2603.15947v1)

论文以二元变量表示是否选中资产，将因子模型生成的收益均值和协方差写成均值–方差目标，再给同一行业内的资产对与行业锚点添加三元惩罚。三元系数来自按二次项尺度缩放的指数分布。实验使用程序生成的组合实例，主要规模为 200 至 1,000 个变量，固定选择其中 20%，另用小规模穷举校准最优解。文中评估的是求解器目标、可行性和计算时间。HAMD 以连续动力学搜索、精确基数投影、交换改进和迭代局部搜索求解原目标，并与 Rosenberg 二次化后的模拟退火和禁忌搜索比较。[论文第 3–7 节](https://arxiv.org/html/2603.15947v1)

本策略保留均值–方差项、三元惩罚、20% 的选取比例及精确基数约束。每月末用过去 252 个交易日的日总收益计算均值、协方差及三阶交叉中心矩。协方差以固定 20% 权重向自身对角矩阵收缩。对三个不同的 ETF，取 `Cᵢⱼₖ = max(0, −mean[(rᵢ−μᵢ)(rⱼ−μⱼ)(rₖ−μₖ)])`，使负协偏度增加目标惩罚。

对每个四只 ETF 的组合赋予相同权重，以 `−μᵀw + (γ/2)wᵀΣw + λγ² Σᵢ<ⱼ<ₖ Cᵢⱼₖwᵢwⱼwₖ` 为最小化目标。`γ=30` 和默认 `λ=1` 为固定研究设定，日收益用小数表示。穷举 4,845 个候选集合，在原三次目标上直接取最小值。同值时按配置中的资产顺序取首个集合。这里使用滚动市场估计，以及适合小池的精确求解，论文中的合成行业因子、行业锚点、连续动力学和局部搜索留在原实验范围内。

## 开源同类实现

- HAMD Community Edition 是论文官方研究发布，采用 Noncommercial Research and Evaluation License v1.0。阅读了梯度、精确基数投影、交换改进和扰动搜索的参考实现。这里采用同样的原空间目标与精确基数思想，小样本池用独立编写的穷举器求解。官方源码、合成实例和结果均供阅读比较。[项目](https://github.com/symplectic-opt/hamd-community) · [求解器源码](https://raw.githubusercontent.com/symplectic-opt/hamd-community/main/hamd/core/native_cubic_hamd.py) · [许可证](https://raw.githubusercontent.com/symplectic-opt/hamd-community/main/LICENSE)
- Riskfolio-Lib Tutorial 57（BSD-3-Clause）示范从公开日收益估计高阶协矩，并用半正定松弛和 SCS 求一个静态均值–方差–偏度–峰度组合。借鉴从同步收益估计协矩的做法，本策略用逐月滚动的三阶惩罚、等权整数选择和次日开盘模拟。实现为独立编写。[教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2057%20-%20Mean%20Variance%20Skewness%20Kurtosis%20Optimization.ipynb) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- CUDA-Native-HUBO 公布了用直接交换搜索处理同一合成基准的说明。求解器源码未公开，未找到其许可证。本策略使用实证 ETF 收益与精确枚举。[项目](https://github.com/MysticCodingCat/CUDA-Native-HUBO)

原论文实证回测复现包为 `none found`。检索覆盖 arXiv、GitHub、PyPI、QuantConnect 和 Quantopian，使用了 `"2603.15947" replication cubic portfolio solver code`、`"cubic portfolio" "HAMD" GitHub replication PyPI`、`site:pypi.org "Hyper-Adaptive Momentum Dynamics" hamd`、`portfolio optimization mean variance skewness coskewness github python tutorial PyPI Riskfolio-Lib`、`site:quantconnect.com "mean-variance-skewness-kurtosis" portfolio optimization` 及 `site:quantopian.com "coskewness" portfolio optimization notebook`。

## 数据与模拟规则

- 数据来自 Yahoo Finance 公共日线图表接口，由 yfinance 解析，字段包括开盘、收盘、分红和资本利得分配。下载请求自 2007-07-01 至 2025-12-31，原始返回表按 CSV 保存至 `data_cache/`，首行为 UTC 抓取时间。正式回测为 2010-01-04 至 2025-12-31。IS 为 2010-01-04 至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31。OOS 承接 IS 末的仓位、现金和应收分配。
- 固定池覆盖美国行业股、发达及新兴市场股票、美国国债及公司债、黄金和商品期货基金。代码及配置保留完整名单。基准使用同池全部 ETF 等权，采用相同调仓日、分配与成本规则。`sharpe_excess` 以 BIL 同期的收盘到收盘日总收益为参照，BIL 仅用于评价。
- 月末收盘形成信号，默认滞后一个交易日，次月首个交易日开盘成交。用当日开盘价标记原仓位并计算成交份额。按可用现金及卖出所得预算一次性求解扣费后目标金额。买卖两方向均按开盘名义金额计 2 bps 成本和 3 bps 滑点，可成交零碎份额，闲置现金收益为零。
- 模拟使用 Yahoo 拆股口径的开盘与收盘价（`auto_adjust=False`）。日总收益为 `(当日收盘 + 当日每份现金分配) / 前一收盘 − 1`。分配按除息日开始前的持仓确认应收，63 个交易日后释放为可用现金。开盘新买入的份额不获得当日分配。分配应收只计入组合估值，释放前不能用于成交。
- 年化使用 252 个交易日。换手为双边成交金额除以成交前开盘组合价值后年化。交易笔数为达到数值容差的单资产买入或卖出次数。

## 稳健性与运行

`PARAM_COMBOS_TRIED: 5` 包含一组正式参数和四组仅在 IS 执行的规格。灵敏度使用 `λ=0.75` 和 `λ=1.25`。另以 `λ=0` 对照去掉三阶惩罚的影响，并将两种摩擦同时翻倍检验成本敏感性。默认参数在回测前固定，样本外仅执行默认规格与同池等权基准。

在本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视偏差自查

- 信号截断在月末收盘。每个滚动窗口以该收盘日为端点。用交易日标签定位下一自然月的首个交易日，成交股数只依赖滞后成交日的开盘价、已有份额与可用现金，收盘价用于当日成交后的估值。
- 信号只用已收盘行情和当日或更早的除息事件，模型未使用带有另行发布时间的经济、成分股或财务序列。同日除息金额在买卖前只登记应收，已有应收按约定的滞后释放。BIL 同日收益仅在事后计算指标。
- 拆股使用供应商的统一份额口径。后来拆股对已完成窗口的价格与每份分配共同缩放，日收益比率不变，模拟用复核后的统一份额计量。
- IS 和 OOS 按固定日期切分。稳健性窗口及模拟均在 IS 末截断。官方运行逐月更新过去的数据估计，参数、资产池及划分在运行前固定。

## 已知缺陷与局限

- 无独立非作者审查
- 固定池由事后选取的存续长历史 ETF 构成，存在生存者偏差和事后选池风险。个别市场与行业暴露重叠，底层指数规则和基金暴露会变动。
- OOS 是事后划分的历史样本，涵盖论文发布前的年份。固定参数只在这段历史和同一资产池上评估。
- Yahoo 价格、拆股或除息记录可能发生历史修订，缓存保留一次抓取的快照。数据的历史版本及公告时点未单独重建。
- 模拟在开盘价出现后即按同一报价计算份额并撮合，同时假设卖出所得可在该开盘用于买入。固定费率、零碎份额及分配 63 个交易日后释放均为近似，模型未逐笔重建实际到账、结算、盘口、市场冲击或税负。
- 252 日内三阶中心矩对极端值敏感，采样误差会影响选集。四只等权资产可能产生集中度和高换手，目标函数没有换手惩罚。稳健性仅覆盖预设的局部权重、去三阶项和摩擦倍增。
- 论文考察特定的合成行业锚点和系数结构，规模扩展主要用单种子且主要比较二次化求解器。本文未复现 HAMD 动力学、合成生成器、计算预算比较、二次化基准或求解器消融。精确穷举仅适用于小资产池。[论文讨论](https://arxiv.org/html/2603.15947v1#S7)
