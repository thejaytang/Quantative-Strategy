# 989_ forecasting_and_backtesting_gradient_all

已回测，待审查。

## 策略与论文

**Forecasting and Backtesting Gradient Allocations of Expected Shortfall**，Takaaki Koike、Cathy W.S. Chen、Edward M.H. Lin，2024 年。预印本采用 arXiv 永久非独占许可。本实现依据第 2、4、5 节及附录 S2。[预印本](https://arxiv.org/abs/2401.11701) · [正文与补充材料](https://arxiv.org/html/2401.11701v2)

论文检验等权 AMZN、GOOGL、TSLA 组合的风险预测。作者使用 2010-06-30 至 2023-05-30 的 3,249 条日度负对数收益，以 2,249 条观测滚动预测后 1,000 个交易日的次日风险。论文采用 97.5% 置信水平，比较历史模拟、copula-GARCH、HAR-GARCH 及两种成分回归。其 CR.OPT 模型先估计总 VaR 和 ES，再用等距对数比坐标描述风险贡献比例，并在实际损失超过事前 VaR 时用平方评分拟合。成分比例相加为一，因此各项贡献加总为 ES。作者指出高维、零或负贡献以及变量与坐标变换的选择仍值得研究。[论文第 4–6 节与附录 S2](https://arxiv.org/html/2401.11701v2#S4)

这里把风险预测用于九只美国行业 ETF 的月度多头配置。首先对每只 ETF 的日度总收益做因果 EWMA 波动缩放。用过去 504 个交易日的联合标准化情景乘以当前预测波动率，按等权组合损失排序，计算 97.5% ES 和各行业的 Euler 风险贡献。边界情景按剩余尾部概率计入，跨行业的同日冲击保留在同一条情景中。滚动成分模型以经验风险贡献比例为基准，用过去 7 日行业损失与组合损失乘积的正负两组中心化对数比调整比例。模型只拟合两个共享系数，以最近 1,008 个已实现交易日中超过事前 VaR 的观测估计，使用带界的岭惩罚平方评分。训练超限数低于配置门槛时沿用经验比例。

将预测风险贡献比例取倒数，再归一化并与等权各混合一半。比例下限缓和低贡献导致的集中。低贡献行业获得较大倾斜。配置只做多，目标为满仓，资金不足时按可用现金缩减买入。所预测的贡献属于等权参考组合，实际配置权重是一项独立的研究假设。

## 开源同类实现

- 论文作者代码及独立复现包 `none found`。查阅 arXiv 正文、附录、出版页和作者发表目录。检索词包括 `"Forecasting and Backtesting Gradient Allocations of Expected Shortfall" Koike GitHub replication code`、`"2401.11701" CR.OPT code software replication Zenodo`、`historical expected shortfall risk budgeting CVaR QuantConnect Quantopian notebook`、`CVaR risk budgeting skfolio PyPI` 与 `Cetingoz Fermanian Guéant expected shortfall stochastic risk budgeting GitHub`。
- **skfolio**（BSD-3-Clause）。阅读了 CVaR 配置教程及优化器源码。其凸优化用对数预算约束直接求实际投资组合的 CVaR 风险预算，示例按时间顺序切分数据。本实现沿用历史联合情景和按时间切分的思路，对固定等权组合预测风险贡献，然后另行确定投资权重。代码独立编写，样例数据未引入。[GitHub](https://github.com/skfolio/skfolio) · [优化器](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py) · [CVaR 教程](https://skfolio.org/auto_examples/risk_budgeting/plot_2_risk_budgeting_CVaR.html) · [PyPI](https://pypi.org/project/skfolio/)
- **stochastic_rb**（MIT）。阅读了 ES 梯度与随机小批量优化。其实现以组合损失越过阈值时的情景计算梯度，并直接求目标风险预算。本实现用确定性的经验尾部平均计算 Euler 贡献，用滞后 VaR 标记成分回归训练样本。代码独立编写。[GitHub](https://github.com/rengimcetingoz/stochastic_rb) · [优化器](https://github.com/rengimcetingoz/stochastic_rb/blob/main/risk_budgeting/risk_budgeting.py)

## 数据与执行

- 免费数据来自 Yahoo Finance，通过 `yfinance` 获取 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY 的日线和分配事件。BIL 仅用于计算超额 Sharpe。下载范围从 2004-01-01 起，排除 2026-01-01 及以后，前段用作滚动预热。样本内为 2011-01-03 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。组合跨过切分点连续记值。基准用同一组 ETF 等权，采用同一调仓日、成本和滑点。
- `auto_adjust=False` 保留 Yahoo 的拆股调整开盘价和收盘价。现金分配在除息日开盘按该价格即刻再投资于前一日持有的 ETF。跨夜总收益由前收、今开和当日除息分配构成，盘中收益由今开与今收构成。拆股沿用 Yahoo 已调整的价格。两种收益连乘构成收盘信号使用的日度总收益。
- 默认在每月第一个交易日开盘调仓，目标依据前一交易日收盘已知的数据计算。开盘用当时价格和资金决定买卖金额，先卖再买，买入预算包含摩擦成本。佣金和滑点分别为每边 2 和 3 个基点，允许碎股，现金按零利息计。每只 ETF 的每笔买入或卖出计一次成交，双边名义成交额除以交易前开盘组合价值后按 252 日年化。风险与收益指标亦按 252 个交易日年化。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次运行将 `yfinance` 返回的原表序列化为 CSV，原样保留字段，在首行写入抓取时间。后续运行读取 `data_cache/` 中同一份原表快照。程序输出 IS、OOS、全期及基准，最后一行为 `RESULTS_JSON`。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。一个默认配置及四个样本内变体。将情景窗口单独改为 378 或 630 日，比较只使用经验风险贡献比例的模型，以及将默认佣金和滑点同时加倍。基准独立报告。正式 IS、OOS 和全期输出来自默认配置。
- **信号滞后。** 当日风险预测只用截至前一交易日收盘的历史情景和特征。每次调整的评分样本止于信号日，开盘成交量只依赖开盘可用价格、除息事件和资金。成交日收盘价在成交完成后用于估值。
- **数据可用时间。** 模型使用已经结束的交易日的日线。开盘用当日开盘价与当时已生效的分配事件。BIL 的当日收益用于事后指标，组合没有宏观发布数据输入。
- **拆股与分配。** 价格及分配按 Yahoo 的拆股尺度处理，模型只用相邻价格和分配计算收益。逐一核对样本里的拆股或拆股式调整日期，计算所得收益未出现机械性的拆股跳跃。除息处理与回测开盘估值采用同一口径。
- **IS/OOS 分离。** 灵敏度与替代模型只读取样本内及其预热数据。样本外系数按相同规则以前序数据滚动拟合，参数、基准与拆分日期固定。执行时用截至 IS 末日的数据另算权重，并与完整数据得到的每个 IS 权重逐项比较。

## 已知缺陷与局限

- 无独立非作者审查
- 行业池为事后固定的九只存续 ETF，存在存续与选择偏差。行业成分及分类会变动，新增行业基金、关闭基金和当期完整基金池未纳入。
- IS/OOS 切分是回溯设定。OOS 各次拟合遵循当时可见的窗口，仍缺少前瞻样本和其他市场的独立检验。五次研究设定也无法穷尽其它设计选择。
- 97.5% 尾部观测稀少，EWMA 只更新边际波动率，过往联合情景可能漏掉结构变化和新危机。对非正或小贡献设下限并与等权混合会改变倾斜。固定参考组合的预测贡献无法衡量调仓后组合的实际尾部贡献。模型以次日收盘到收盘尾部为目标，配置从开盘成交后持续到下一次月度调仓。
- 简化模型用历史模拟与 EWMA 替代论文的 AR-GARCH／copula 估计，以两系数和经验基准替代递归的完整成分回归。论文的股票样本、其它比较模型、联合校准、比较统计检验和 Murphy 图均未复现。结果衡量配置表现，暂未检验行业 ESC 预测的统计校准。[论文](https://arxiv.org/html/2401.11701v2)
- Yahoo 历史行情与公司行动可事后回填或纠错，当前快照可能有供应方修订和缺漏。拆股与分配的单位依赖供应方记录，缺少历史版本和实际派息到账数据。
- 开盘成交以日线开盘价和固定摩擦模拟，忽略成交量、冲击、税费和排队。除息再投资早于实际到账，且以开盘成交的合成总收益单位近似。碎股、即时结算、零现金利率与 BIL 作为比较代理均属简化。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。
