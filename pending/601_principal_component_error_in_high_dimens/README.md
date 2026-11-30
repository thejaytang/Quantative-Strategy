# 601 · 高维因子模型的主成分误差与行业分散

仅供研究。已回测，待 Gatekeeper 审查。

## 论文与方法

**Principal component error in high-dimensional factor models**  
Alex Bernstein, Lisa R. Goldberg, Nicholas Gunther, Alec N. Kercheval, Tian Lan, Yian Lin, Dayi Yao，2026。作者署名依 arXiv 条目。 [arXiv:2609.20550](https://arxiv.org/abs/2609.20550)

论文将样本主方向与总体主方向之间的角度误差分解为子空间外误差和子空间内误差。第 7 节定理 2 用尾部特征值的均值 `ℓ` 与第 `j` 个尖峰特征值 `θⱼ` 的比值估计子空间外误差。由有限样本的潜在因子序列引起的旋转误差需要额外模型假设。第 8 节用三个厚尾因子和厚尾特质收益生成类似美股的数据，实验覆盖 20 至 250 个观测值及最多 50,000 个资产。论文的数值结果来自模拟，未给出历史组合回测。 [论文全文](https://arxiv.org/pdf/2609.20550)

每月末取最近 21 个交易日的 ETF 总回报，用该窗口内各自的均方根将收益标准化。对标准化收益的未去均值二阶矩做 PCA。以前三个方向为候选因子，用对偶谱其余特征值的平均值计算 `ℓ`，并令 `eⱼ = clip(ℓ / θⱼ, 0, 1)`。把第 `j` 个因子的方差分量缩为 `θⱼ × (1 − eⱼ)²`。第一个可靠度乘数扣掉估计的噪声特征值，第二个进一步降低方向估计不稳的风险模式在模型中的影响。舍弃其余方向的交叉项，以对角项将各资产的标准化方差补回 1。由此得到半正定的风险矩阵 `C`。

令 `e` 为等权向量，最小化 `wᵀ C w + λ‖w − e‖²`。默认 `λ = 1`，每只 ETF 的目标权重在 0 至 10% 之间，总权重为 100%。组合以标准化共振风险分配权重，未设预期收益模型。三因子参考论文的模拟设计，21 日窗口接近论文考察的 20 日短窗。标准化、第二次收缩、等权锚和持仓上限是本研究的配置规则。模型不估计子空间内的旋转误差，也不把有限样本的 `eⱼ` 解释为真实误差的保证下界。

## 开源同类实现

- 论文作者的 `factor_lab_pc_concentration_code`（MIT）。阅读了模型设定和绘制论文谱误差图的笔记本。笔记本在每条模拟路径上用对偶谱尾部均值除以尖峰，检验可观测误差，并以已知模拟载荷计算实际角度。这里独立实现同一比值，使用 ETF 历史价格、未去均值的标准化收益和滚动窗口。在风险模型中应用收缩并进行权重和成交模拟。 [模拟代码](https://github.com/alexbstl/factor_lab_pc_concentration_code) · [谱误差笔记本](https://github.com/alexbstl/factor_lab_pc_concentration_code/blob/main/notebooks/ex-3_pathwise_formula31_flplot_mono_sharedB.ipynb)
- `skfolio` 的 `DenoiseCovariance`（BSD-3-Clause）。源码将协方差转换为相关矩阵，拟合 Marchenko–Pastur 噪声谱，再压平噪声段并恢复对角线。本研究借鉴标准化后的谱降噪和恢复对角线的做法，以论文的误差比值控制三个主方向的方差贡献。两份参考均只借鉴方法，代码为独立实现。 [PyPI](https://pypi.org/project/skfolio/) · [估计器源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/moments/covariance/_denoise_covariance.py)

## 数据与回测

- **资产池**采用 2016-07-20 SEC 备案的 State Street Sector Model Universe 中的 28 只美国股票行业 ETF。纳入 Select Sector SPDR、SPDR S&P 系列及道琼斯 REIT 基金，排除黄金信托 GLD 和跟踪摩根士丹利指数的 MTK。名单按备案当时的基金类型确定，在全部报告期内固定。行情仅从 yfinance 免费获取。BIL 仅用于超额夏普比率。 [2016 年 SEC 备案](https://www.sec.gov/Archives/edgar/data/1222333/000119312516652391/d193131dfwp.htm)
- **样本**从 2016-08-01 开始预热。样本内为 2017-01-03 至 2021-12-31，样本外为 2022-01-03 至 2025-12-31。全期为连续模拟，分界日后承接原有份额和现金。日线与美股交易日历逐日核对，缺完整开收盘行情时中止。 [NYSE 常规假日及 Juneteenth](https://ir.theice.com/press/news-details/2021/NYSE-Group-Announces-2022-2023-and-2024-Holiday-and-Early-Closings-Calendar/default.aspx) · [2018 年临时休市](https://ir.theice.com/press/news-details/2018/New-York-Stock-Exchange-to-Honor-President-George-H-W-Bush/default.aspx) · [2025 年临时休市](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)
- **复权**使用 `auto_adjust=False` 获取 Yahoo 的拆股基准开收盘价、分红和资本利得分配。用除息日前收盘减当日分配作分母，逐日链接开收盘总回报价格。除息日开盘总回报价只依赖当日开盘、已知分配及前一日的价格。分红按除息日隐含再投资处理，份额按可分割的总回报单位计量。 [Yahoo 复权因子的定义](https://help.yahoo.com/kb/SLN28256.html)
- **信号和成交**在月末交易日 `t` 收盘后计算目标权重。默认 `t+1` 开盘估值并确定份额，同时以该开盘价格结算模拟成交。求解扣除本次双边执行费用后的可配置金额，现金余额保持非负。旧仓承担前收盘至成交开盘的价格变化，新仓承担当日开盘至收盘的价格变化。两次调仓之间份额保持固定，未使用的现金不计息。
- **成本与基准**每笔按模拟成交额扣单边手续费 3 基点及单边滑点 7 基点。换手率为每日买卖总额除以成交前组合价值后按 252 日年化，每只 ETF 的非零成交计一笔。基准在同一篮子上按月等权，采用相同日期、延迟及费率。零利率夏普用日组合回报计算，超额夏普用组合日回报减同期 BIL 日总回报计算。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7`。正式配置在首轮回测前固定。另六组逐项只在样本内运行，包括窗口分别改为 18 日或 25 日、因子数改为 2 或 4、保留三个尖峰但关闭误差收缩，以及将手续费与滑点均翻倍。等权基准独立记报。稳健性统计见脚本输出。

- **信号滞后**滚动窗口止于信号日收盘。至少间隔一个交易日开盘成交，成交日收盘只用于估值及日后信号。
- **信息发布时间**备案在预热开始前公开。信号基于交易所日线与除息日已生效的公开公司行动，无宏观或财报发布事件输入。Yahoo 历史快照不含原始发布时间和更正日志。
- **拆股与分红**Yahoo 的拆股基准同时用于同一段价格及分配额，后续拆股造成的共同缩放在历史价格比值中相消。分配只在对应除息日进入链接，成交数量仅依赖截至开盘的数据。总回报基准化也不使用全样本终点价格。
- **样本隔离**样本外使用相同的配置，仅按月用当时可见窗口重估模型。样本外表现未参与参数选取。论文发表于报告区间之后，样本外代表回顾性的时间切分。

## 风险

历史备案名单缓解了按今天成分回溯的偏差。研究仍局限于一家发行人的固定、存续基金篮子，无法量化基金和指数产品的幸存者偏差，也不覆盖后来上市的行业及基金。基金间常有成分重叠，权重上限无法消除共同经济敞口。资产数与样本长度处于同一量级，实际收益存在异方差和结构变化，定理的高维极限与模拟假设只能作为启发。开盘模拟允许在观察开盘报价后按该价格和指定滑点取得分数份额。实际买卖受价差、竞价成交比率、冲击及税费影响，分红现金也可能晚于除息日支付。

## 运行

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。行情快照存入 `data_cache/`，输出抓取时间、快照哈希、复权口径、样本内稳健性统计和策略与基准的分段统计。末行为 `RESULTS_JSON`。 [本次回测日志](logs/official.log)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
