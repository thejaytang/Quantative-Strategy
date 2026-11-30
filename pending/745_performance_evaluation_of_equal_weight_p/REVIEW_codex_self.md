# REVIEW（Codex 自审）— 745_performance_evaluation_of_equal_weight_p

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话与编写会话分开，本会话未编写此策略副本。
- 审查时间：2026-11-27 19:40:27 CET (Europe/Oslo)
- 结论：PASS
- 复跑：复用编排器提供的官方复跑。本会话未运行策略。编排器报告的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/745_performance_evaluation_of_equal_weight_p_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 19:36:40 CET (Europe/Oslo)，耗时 1 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/745_performance_evaluation_of_equal_weight_p_self/codex_rerun_logs/rerun_20261127_193656.log`。实测 SHA-256 为 `9c00d73a4d1978786552660c57aae2215662ab2db3ef93e7e1234beced8b4cc5`，与 `backtest_results.md:8` 一致。结果文件内嵌日志与复跑日志逐字节一致，路径记载差异见下文。

## 数字核对

`backtest_results.md:14–36` 的日志块与复跑日志全部 21 行逐字节一致，覆盖三种组合的样本内、样本外、全样本、三个样本内变体及最终 JSON。`backtest_results.md:9` 单列的全样本 61 笔也与最大夏普全样本行一致。三个组合均有实际模拟买卖，每个组合有 13 次调仓，按发生有效买卖的标的累计分别为 61、88、130 笔。计数来自模拟买卖名义金额，并且入口会拒绝零成交结果（`strategy.py:189–194`、`strategy.py:290–302`）。以下为日志原文。

```text
EXECUTION max_sharpe: first_signal=2013-01-02 first_fill=2013-01-03 rebalances=13
MAX_SHARPE IS: {"cagr": 0.15598381822360197, "ann_vol": 0.15368324965579472, "sharpe": 1.0204597825225878, "sharpe_excess": 0.9807964889285228, "max_drawdown": -0.18204666238034461, "total_return": 1.7552605004188173, "turnover": 0.6622691339453063, "n_trades": 32}
MAX_SHARPE OOS: {"cagr": 0.20970932074271054, "ann_vol": 0.25205341612086074, "sharpe": 0.8815202180714485, "sharpe_excess": 0.7776380133618, "max_drawdown": -0.3108991935742419, "total_return": 2.1244513300714574, "turnover": 0.5210479771673011, "n_trades": 29}
MAX_SHARPE FULL: {"cagr": 0.1804569322345655, "ann_vol": 0.2049756793899857, "sharpe": 0.9121586119995565, "sharpe_excess": 0.8372376930360945, "max_drawdown": -0.310899193574242, "total_return": 7.6086773352269415, "turnover": 0.5971432916146543, "n_trades": 61}
EXECUTION min_variance: first_signal=2013-01-02 first_fill=2013-01-03 rebalances=13
MIN_VARIANCE IS: {"cagr": 0.12153286995291923, "ann_vol": 0.11941320264330155, "sharpe": 1.020489934543582, "sharpe_excess": 0.9692443917398013, "max_drawdown": -0.1629189688951872, "total_return": 1.2299170679431803, "turnover": 0.34294272759905364, "n_trades": 44}
MIN_VARIANCE OOS: {"cagr": 0.08542376885059988, "ann_vol": 0.17049541971425014, "sharpe": 0.5660470321882692, "sharpe_excess": 0.4126940325238743, "max_drawdown": -0.29989247275520403, "total_return": 0.6331681324016367, "turnover": 0.16180621358037134, "n_trades": 44}
MIN_VARIANCE FULL: {"cagr": 0.10473384121989038, "ann_vol": 0.1451990835252016, "sharpe": 0.7587430819465052, "sharpe_excess": 0.653040920337525, "max_drawdown": -0.2998924727552037, "total_return": 2.6418294932632818, "turnover": 0.2594094361188784, "n_trades": 88}
EXECUTION equal_weight: first_signal=2013-01-02 first_fill=2013-01-03 rebalances=13
EQUAL_WEIGHT IS: {"cagr": 0.1186040997819513, "ann_vol": 0.1297094669638803, "sharpe": 0.9292097922772932, "sharpe_excess": 0.8822401739927439, "max_drawdown": -0.21071696736200052, "total_return": 1.1895180327525101, "turnover": 0.2488548706449999, "n_trades": 70}
EQUAL_WEIGHT OOS: {"cagr": 0.187332057426002, "ann_vol": 0.1970921151169647, "sharpe": 0.9703140015228002, "sharpe_excess": 0.8376540696853259, "max_drawdown": -0.36594368452417936, "total_return": 1.7941484545074338, "turnover": 0.18510977319136485, "n_trades": 60}
EQUAL_WEIGHT FULL: {"cagr": 0.1497900914430803, "ann_vol": 0.164243232360121, "sharpe": 0.9323847844472112, "sharpe_excess": 0.839034339310316, "max_drawdown": -0.36594368452417936, "total_return": 5.1178384273315665, "turnover": 0.2194580489446691, "n_trades": 130}
ROBUSTNESS (IS only, maximum Sharpe):
lookback_1134: {"cagr": 0.15116228012098865, "ann_vol": 0.16191037889134888, "sharpe": 0.9509140258133236, "sharpe_excess": 0.9132905826112987, "max_drawdown": -0.22781785855292902, "total_return": 1.6759047125772852, "turnover": 0.8458183583911714, "n_trades": 39}
lookback_1386: {"cagr": 0.1718809167386961, "ann_vol": 0.16018095370216998, "sharpe": 1.070894069027881, "sharpe_excess": 1.0328739586149986, "max_drawdown": -0.22069912569062855, "total_return": 2.031361151744214, "turnover": 0.7353680923150746, "n_trades": 35}
friction_2x: {"cagr": 0.15521830069803833, "ann_vol": 0.1537279302126357, "sharpe": 1.0158968939309048, "sharpe_excess": 0.9762430260830117, "max_drawdown": -0.18204666238034373, "total_return": 1.7425281128186283, "turnover": 0.6620072029016819, "n_trades": 32}
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "745_performance_evaluation_of_equal_weight_p", "data_range": {"start": "2013-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.15598381822360197, "ann_vol": 0.15368324965579472, "sharpe": 1.0204597825225878, "sharpe_excess": 0.9807964889285228, "max_drawdown": -0.18204666238034461, "total_return": 1.7552605004188173, "turnover": 0.6622691339453063, "n_trades": 32}, "oos": {"cagr": 0.20970932074271054, "ann_vol": 0.25205341612086074, "sharpe": 0.8815202180714485, "sharpe_excess": 0.7776380133618, "max_drawdown": -0.3108991935742419, "total_return": 2.1244513300714574, "turnover": 0.5210479771673011, "n_trades": 29}, "full": {"cagr": 0.1804569322345655, "ann_vol": 0.2049756793899857, "sharpe": 0.9121586119995565, "sharpe_excess": 0.8372376930360945, "max_drawdown": -0.310899193574242, "total_return": 7.6086773352269415, "turnover": 0.5971432916146543, "n_trades": 61}, "benchmark": {"cagr": 0.1497900914430803, "ann_vol": 0.164243232360121, "sharpe": 0.9323847844472112, "sharpe_excess": 0.839034339310316, "max_drawdown": -0.36594368452417936, "total_return": 5.1178384273315665, "turnover": 0.2194580489446691, "n_trades": 130}}
```

## 主要问题

1. **严重度 中｜样本外属于事后时间留出。** `README.md:25` 明示切分在研究时事后定义。程序逐年使用截至信号日的滚动数据，跨切分日延续持仓与资金，之后才统计 2013–2019 样本内和 2020–2025 样本外，样本内敏感性分支另行截断行情（`config.yaml:5–11`、`strategy.py:227–235`、`strategy.py:290–313`）。官方日志第 6、14 行显示，最大夏普在样本外的 CAGR 高于等权，两种报告夏普均低于等权。现有证据支持对这段历史的比较，无法说明风险调整优势具有稳定性。
2. **严重度 中｜固定名单的覆盖有限，程序缺少退市与缺报价处理。** `config.yaml:2–4` 硬编码历史披露名单。`strategy.py:58–70`、`strategy.py:263–283` 要求该名单所有成员和 BIL 在整个区间都有完整报价，个别标的退市或报价缺失会令回测终止。此检查未在当前回测中事后删换成员。结果适用于这一历史截面，推广到动态指数或含退市股的总体会有幸存者偏差（`README.md:44`）。
3. **严重度 中｜开盘和公司行动采用简化模型。** 按开盘价定量并假定按同一开盘价完成分数股买卖，滑点作为固定现金摩擦。旧仓分派在除息日开盘无额外摩擦地再投资，提前于实际发放日，且再投资不计入调仓笔数和换手。非现金分拆依赖供应商的价格调整，程序没有单独的分拆证券和处置账（`strategy.py:120–123`、`strategy.py:172–194`、`strategy.py:213–224`、`README.md:29–31`、`README.md:44`）。这些假设限制对实际成交成本和资金可用时点的推断。
4. **严重度 低｜运行记录和审查文件名存在文档差异。** `backtest_results.md:4–7` 写的是 `REVIEW_codex_self.md` 与原策略目录，本次交付为 `REVIEW_OUT.md`，编排器提供的复跑工作目录为审查副本。日志正文不含工作目录。审查副本内的两份 `logs/` 日志及复跑日志的 SHA-256 均与结果文件所列摘要相同。

## 数据与滞后

- 行情和公司行动来自免费公开的 Yahoo Finance 日线，唯一行情请求为 `yfinance.download`，缓存含配置的十只美股和 BIL，以及开盘、收盘、分派和拆分字段。缓存 SHA-256 与官方日志第 3 行一致。查阅的代码和配置中未见付费接口、CRSP、WRDS、PERMNO、加密资产数据请求、券商接口或真实下单逻辑（`config.yaml:2–3`、`strategy.py:38`、`strategy.py:73–101`、`strategy.py:198–224`、`strategy.py:283–286`）。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 年度首个交易日收盘后形成权重，默认下一交易日开盘调仓。每一笔买入和卖出分别按名义金额扣除 5 个基点费用和 5 个基点滑点，合计单边 10 个基点，资金约束在开盘求解。README 同样披露分数股、现金零收益及未建模的冲击、盘口深度与税费（`config.yaml:9–13`、`strategy.py:172–194`、`strategy.py:213–232`、`strategy.py:269–280`、`README.md:29–31`、`README.md:44`）。
- 论文按印度 NSE 行业组成股票池，使用历史日收盘、随机权重及单年对照，正文所列股票池采用测试年末披露的排名。README 已说明本代码沿用三种配权方法，改用美国历史披露名单、年度滚动、日总收益、BIL 历史均值及 SLSQP。当前实现与这项改编说明相符（`README.md:5–19`、`strategy.py:120–169`、`strategy.py:227–232`）。[原论文第 3–5 节](https://arxiv.org/pdf/2309.13696)
- 收益输入来自已结束交易日的行情与分派，没有财报或宏观序列需要额外发布日期滞后。基金名单按公开申报日核对，除息金额假定在生效日开盘可知，Yahoo 快照仅记录下载时点，未保留逐笔发布、修订或公司行动公告时点（`strategy.py:77–94`、`strategy.py:120–123`、`strategy.py:213–232`、`README.md:23–24`、`README.md:36–37`）。

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** 单独追查了行情读取、收益构造、权重入队到成交和估值的路径。整段行情虽预先载入，单日收益仅取当日行情与分派以及前一日收盘，优化窗口在信号日收盘结束，未见未来收益标签。开盘先执行历史队列，收盘后才入队新权重，入口强制滞后至少一个交易日。缺报直接报错，代码没有向前填充或回填，缺失资本利得列置零不涉及报价。当天收盘仅参与事后估值和收盘后的新信号。该复查未发现同收盘发信号并成交、未来价格进入信号或额外发布滞后被绕过的路径。公司行动实时可见性仍受快照和模型假设约束（`strategy.py:58–70`、`strategy.py:87–101`、`strategy.py:120–123`、`strategy.py:198–235`、`strategy.py:275–280`）。
- **名单与 ETF。** SEC 所载 Fidelity VIP Index 500 Portfolio 截至 2010-12-31 的前十大持仓与 `config.yaml:2` 逐项吻合，申报日 2011-02-25 早于首个信号。程序使用这一整份名单，不读取未来指数成员、排名或存续状态。BIL 于 2007-05-25 上市，早于 2007-07-02 的预热起点，样本缓存覆盖至终点，BIL 只用作历史收益代理。未见成立前回填或样本中途退市被跳过。全区间完整报价是回测通过的条件，事后选择该历史截面仍可能影响代表性（`config.yaml:2–8`、`strategy.py:58–70`、`strategy.py:198–206`、`strategy.py:263–283`、`README.md:23–25`、`README.md:44`）。[SEC 基金报告](https://www.sec.gov/Archives/edgar/data/831016/000003534811000007/main.htm) · [SEC 申报日期](https://www.sec.gov/Archives/edgar/data/806180/000080618011000003/sym495.txt) · [BIL 发行人资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过（PASS）。** 在成交日循环中，`opening_prices = opens[row]`，旧仓在开盘按当日每股分派调整后，连同现金、开盘价和此前排定的权重传入成交函数（`strategy.py:213–221`）。函数按旧仓的开盘市值和现金计算总资产，用开盘名义金额求扣费后的目标规模与买卖差额，按可用现金约束买入，再用同一开盘价将净金额转换为持仓数量（`strategy.py:172–191`）。成交日收盘在数量确定之后才用于估值（`strategy.py:223–225`）。股数、买卖名义金额及扣费后目标规模均无成交日收盘价或更晚价格依赖。

## 参数敏感性

- 主要参数为固定十股名单、BIL 代理、仅做多且满仓的配权约束、年度调仓、滞后一交易日、1,260 交易日滚动窗口及单边 5 个基点费用加 5 个基点滑点。最大夏普对窗口均值及协方差敏感，且没有单股集中度上限，全体估计超额收益非正时会选单一资产（`config.yaml:2–16`、`strategy.py:126–169`、`strategy.py:227–232`）。
- 仅采用官方日志第 5、17–20 行。1,134／1,260／1,386 日窗口的样本内 CAGR 分别约为 15.12%／15.60%／17.19%，超额夏普约为 0.913／0.981／1.033。两个相邻窗口的样本内最大回撤约为 −22.78% 和 −22.07%，默认约为 −18.20%。窗口变动会明显改变风险表现，较长窗口的较高样本内收益伴随更深回撤。默认窗口下双倍摩擦对应样本内 CAGR 约 15.52%、超额夏普约 0.976，降幅较小，仅说明这组线性成本假设下的局部敏感性。
- `PARAM_COMBOS_TRIED: 5` 包括两种优化组合的固定规格及三个只用样本内行情的变体，等权为对照。这些变体没有联合改变参数，股票池、滞后和调仓频率也未经敏感性比较。现有结果不足以确定稳健的参数区间（`README.md:38`、`strategy.py:288–325`）。本会话未执行探针、未新增全样本运行、未选参或调整官方规格。

## 建议

- 以已回测状态归档，保留固定股票池、时间留出和开盘模型的解释，并将运行路径及审查文件名与交付记录对齐。
- 后续若要检验结论能否推广，先固定样本和评价规则，采用当时可知的公开名单及预定的退市处理，并用公开公司公告核对重大分拆与分派，记录可用时点和处理依据。
- 后续运行可记录每次调仓的信号与成交日期、成交前后现金和目标集中度，使成交时点、资金约束及持仓集中度可直接复核。
