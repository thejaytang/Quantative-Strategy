# 606 · 跨资产市场状态配置

研究用途 · 已回测 · 待审查

## 论文与思路

**Regime-Adaptive Continual Learning for Portfolio Management**  
Chaofan Pan, Lingfei Ren, Linbo Xiong, Yonghao Li, Wei Wei, Xin Yang  
2026 · https://arxiv.org/abs/2606.00143

原论文用 Yahoo Finance 的日线 OHLCV 构造技术指标、VIX 和市场扰动，覆盖 DOW30、NAS100、SP500、NIKKEI30 和商品 ETF。离线阶段以 PPO 训练基础策略，通过 CUSUM 检测变化点，并将各状态训练得到的参数增量存入策略库。在线阶段用门控网络混合策略向量，检测到变化后用已结束的区间更新门控和新向量。原文使用 PyTorch、FinRL、10 个随机种子、每笔 10 bps 交易成本，Appendix B 还测试了 HMM 状态检测与加费情景。全期连续挂牌筛选带来生存者偏差。作者在 Appendix C 指出缓慢的状态迁移可能难以识别，相似度合并可能抹掉少见但有用的策略，短周期适应与高频泛化仍受限。[论文全文 §4–5、Appendix B–C](https://arxiv.org/html/2606.00143v1)

本实现保留「识别状态、拟合各状态配置、以概率混合配置」三步。每月用过去 756 个交易日拟合标准化和采用对角协方差的三状态高斯混合模型。五项观测是 SPY 的 63 日趋势和 21 日波动、SPY 与 TLT 的 63 日收益相关性、TIP 相对 IEF 的 63 日收益差，以及滞后一交易日的期限利差代理。每个状态按历史归属概率估计下一可执行开盘至再下一开盘的资产收益，均值和协方差向总体矩收缩，总体协方差另向其对角阵收缩 20%。状态配置解含方差惩罚的多头均值–方差问题，单资产权重上限 55%。用当前状态概率加权各状态配置，再按混合分布的估计波动将总敞口缩至 10% 年化目标，余下为零息现金。

每次月度重估重建固定大小的配置集合。此简化将原文的 CUSUM、基础及增量 PPO 策略、神经门控与策略向量增删合并替换为统计模型，不复现论文的日频强化学习实验。状态数、风险约束和观察窗口是预设研究参数，费用及 IS/OOS 日期沿用论文。

## 开源同类实现

- **Dumail/ReCAP**，论文作者的最小实现。阅读了 `ard.py`、`recap.py`、`gate.py`、`data.py` 和 `env.py`，借鉴基础方案之上的状态专属配置与概率组合。该实现使用 CUSUM、PPO 及按收盘价比计算的日收益。本实现使用滚动 GMM、收缩均值–方差配置及次日开盘成交。仓库未列明代码许可证，仅借鉴思路，未复制代码。[GitHub](https://github.com/Dumail/ReCAP)
- **cookfishbro/regime-switching-allocation**，阅读了状态推断、配置和回测模块。借鉴滚动拟合、状态条件风险估计及基于漂移后仓位计算的换手。该实现使用 HMM、历史状态平滑与单次混合矩优化。本实现用 GMM 当前观测后验混合各状态的独立配置，并以逐日价格和现金流模拟成交。仓库未列明代码许可证，仅借鉴思路，未复制代码。[GitHub](https://github.com/cookfishbro/regime-switching-allocation)
- **QuantConnect Hidden Markov Models**，研究笔记本展示切换方差的二状态模型，并示例将状态接入配置。其用于历史可视化的平滑概率会用到拟合区间后续观测。本实现直接计算当前特征的 GMM 后验，未引用示例代码。[QuantConnect 教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/hidden-markov-models)
- **PyPI**：查阅 `hmmlearn`（BSD）作为 HMM 实现参考，实际调用 `scikit-learn`（BSD-3-Clause）的 `GaussianMixture` 和 `StandardScaler`，均通过库接口使用。[hmmlearn](https://pypi.org/project/hmmlearn/) · [scikit-learn](https://pypi.org/project/scikit-learn/)

检索覆盖论文链接、GitHub、复现包、QuantConnect／Quantopian 风格笔记本及 PyPI。关键词包括论文全名、`2606.00143 ReCAP Dumail replication`、`ETF walk-forward regime conditional allocation HMM`、`QuantConnect market regime HMM notebook`、`ReCAP Dumail PyPI`。除作者仓库外，未找到针对同一论文的独立复现包。

## 数据、区间和成交

- **公开数据**：yfinance 下载 SPY、EFA、TLT、IEF、TIP、GLD 的日开盘、收盘和现金分派。BIL 为超额夏普参照，`^TNX` 与 `^IRX` 为期限利差代理。两者报价口径有差异，且 TIP 相对 IEF 的收益也受久期、票息和流动性影响，均为市场代理。FRED 最新版本 CSV 未进入信号，以避免把事后修订当成当日可得数据。原始行情和抓取时刻缓存在 `./data_cache/`。[yfinance](https://github.com/ranaroussi/yfinance) · [FRED 期限利差](https://fred.stlouisfed.org/series/T10Y3M) · [FRED 盈亏平衡通胀率](https://fred.stlouisfed.org/series/T10YIE)
- **区间**：2004-11-18 起预热。IS 为 2008-05-01 至 2020-04-30，OOS 为 2020-05-01 至 2025-04-29，组合连续运行并跨区间承接。基准为同池月度等权，成交规则一致。换手为累计买卖参考金额除以各次调仓的开盘组合价值，成交笔数按有实际成交金额的 ETF 买卖方向逐笔统计。
- **信号和成交**：每月首个交易日收盘后生成配置，默认下一个交易日开盘成交。按该次开盘价和可支配现金定数量，先卖后买，买单按预算同比缩减。每方向以参考开盘价计 5 bps 不利滑点，再对成交金额收取 10 bps 成本。模拟使用零碎单位，现金余额始终非负。
- **价格与分派**：`auto_adjust=False` 读取 Yahoo Finance 已拆股归一的开收盘价，价格未做股息总回报调整。除息日将现金分派记给开盘前已持有的单位，记入当日收盘估值，延后 60 个日历日才可投入，作为无法取得统一支付日时的保守假设。特征、训练标签及 BIL 日收益直接加计适用的现金分派。成交使用开盘价，不读取当日收盘价计算数量。
- **生存者偏差**：固定 ETF 在评估开始前已成立，组合回测不依赖后来公布的历史指数成分。按今天仍存续的代表性 ETF 回看仍有存续和选池偏差，结果不代表当时所有可投资基金，ETF 内部换仓和费用反映在其历史报价中。

## 前视自查与稳健性

- **信号时点**：滚动特征只读信号日及以前的价格；信号和成交至少隔一个交易日；成交数量使用成交日开盘与当时可支配现金。
- **数据可得时间**：在 ETF 日历上沿用此前最近的同日配对报价，随后整体滞后至少一个 ETF 交易日。报价超过 10 个日历日即视作缺失。未使用宏观发布后的回填和初值未知的修订序列。
- **拆股与复权**：使用拆股归一的开收盘与分派单位，不重复处理拆股。若拆股改变历史价格的计量单位，头寸数量按相反比例变化，收益和成交金额不变。除息现金流独立入账，不用回溯的总回报价格计算成交量。
- **IS/OOS 分离**：每次标准化及 GMM 仅拟合滚动子样本，所有训练标签的退出开盘都已发生。OOS 仅逐月吸收此前可见观测，配置参数保持固定。程序检查独立 IS 运行的配置和逐日结果与全期运行的 IS 前缀完全一致。
- **参数组合**：`PARAM_COMBOS_TRIED: 5`。默认三状态；只在 IS 比较两、四状态，并加入单状态消融及 20 bps 成本压力情景（滑点维持 5 bps）。重复运行同一默认配置及基准不计为额外组合。官方输出固定使用默认配置。

## 风险与运行

GMM 的分布假设和固定状态数可能漏判渐变或新状态，月度节奏也有应对延迟。状态条件收益有估计误差，股债可能同步下跌，目标波动无法约束开盘跳空。固定滑点忽略市场冲击、流动性变化与税费。Yahoo Finance 可能更正历史行情及分派。本研究受限于固定 ETF 池和单个历史样本。

在策略目录运行以下命令。程序输出抓取时间、价格口径、IS 稳健性、策略与基准的分期结果，末行输出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
