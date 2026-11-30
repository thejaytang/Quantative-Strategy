# REVIEW（Codex 自审）— 782_the_mean_variance_portfolio_selection_ba
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话进行，本会话未编写该策略。
- 审查时间：2026-11-27 19:54:36 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式复跑（已回测）。命令 `cd /workspace/codex_runs/quant_burn/review_runs/782_the_mean_variance_portfolio_selection_ba_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 19:49:48 CET（Europe/Oslo），耗时 3 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/782_the_mean_variance_portfolio_selection_ba_self/codex_rerun_logs/rerun_20261127_195040.log`，本会话计算的 SHA-256 为 `ce8f243a51b20bd5ca530194313c6f709fe1d269266be297c4ac680dcba65537`，与 `backtest_results.md:8` 一致。本会话未再次运行策略。

## 数字核对

`backtest_results.md:15` 起的完整日志块与复跑日志逐字节一致，`backtest_results.md:9` 的全样本成交笔数也与日志一致。`backtest_results.md:5`、`backtest_results.md:7` 列的是原目录的命令和日志路径，本次正式复跑的命令及路径见上。审查副本中的 `logs/run_20261127_194948.log` 和 `logs/official_run.log` 均与所给复跑日志逐字节一致。

下列指标逐字摘自复跑日志第 4 至 15 行。

```text
lookback_sessions=210 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
lookback_sessions=294 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
regime_volatility=0.08 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
regime_volatility=0.12 {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
A_without_N {"cagr": 0.11128799711251403, "ann_vol": 0.16533739982717235, "sharpe": 0.7213586883960744, "sharpe_excess": 0.6398750430050549, "max_drawdown": -0.33689188574624085, "total_return": 2.07673372360932, "turnover": 1.526041845558308, "n_trades": 295}
cost_multiplier=2 {"cagr": 0.12984487229780783, "ann_vol": 0.17206819577406057, "sharpe": 0.7960462278465492, "sharpe_excess": 0.7177829261858549, "max_drawdown": -0.33689188574624074, "total_return": 2.6702234032577157, "turnover": 0.11080757051101951, "n_trades": 43}
IS {"cagr": 0.12990748018239007, "ann_vol": 0.1720662799481891, "sharpe": 0.7963753697683916, "sharpe_excess": 0.7181111036975288, "max_drawdown": -0.3368918857462413, "total_return": 2.6723901133708554, "turnover": 0.11086294660822642, "n_trades": 43}
OOS {"cagr": 0.15905089374276304, "ann_vol": 0.16212193193260496, "sharpe": 0.991037758949503, "sharpe_excess": 0.7431025241006243, "max_drawdown": -0.18722200424307456, "total_return": 0.37443953315544487, "turnover": 0.010364884901422863, "n_trades": 8}
FULL {"cagr": 0.13475958929195087, "ann_vol": 0.17041007286708532, "sharpe": 0.827457723080243, "sharpe_excess": 0.7220547919539204, "max_drawdown": -0.3368918857462413, "total_return": 4.047478152986098, "turnover": 0.09395236479639055, "n_trades": 51}
BENCHMARK {"name": "SPY buy and hold with reinvestment", "is": {"cagr": 0.12991729354841053, "ann_vol": 0.1720670681338691, "sharpe": 0.7964230003931547, "sharpe_excess": 0.7181590841235476, "max_drawdown": -0.33689188574624074, "total_return": 2.6727298357015816, "turnover": 0.11087157484561357, "n_trades": 43}, "oos": {"cagr": 0.15904474082187114, "ann_vol": 0.1621224535939356, "sharpe": 0.9910023276414555, "sharpe_excess": 0.7430679317617277, "max_drawdown": -0.18722200424307445, "total_return": 0.374423811349871, "turnover": 0.010359587331992697, "n_trades": 8}, "full": {"cagr": 0.13476677278002902, "ann_vol": 0.17041081705547526, "sharpe": 0.8274920126297386, "sharpe_excess": 0.7220895228781318, "max_drawdown": -0.33689188574624074, "total_return": 4.04788733884335, "turnover": 0.0939586497697238, "n_trades": 51}}
DEFENSIVE_ASSET_FILLS: 0
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜默认组没有形成防守仓位。** IS 43 笔、OOS 8 笔、合计 51 笔，均为 SPY 模拟成交。首笔建仓和分配款再投计入成交，符合成交门槛。全期收益与 SPY 买入再投基准几乎重合，策略和基准的分配款再投时点可能不同。日志没有逐次记录 A/N 分支和目标权重，无法区分直接满配 SPY 与 A 分支触及权重上限。`README.md:43`、`strategy.py:178`、`strategy.py:208`、`strategy.py:306`、复跑日志第 10 至 14 行。
2. **中｜历史数据版本和选样限制。** 行情及公司行动来自回测期后取得的单次快照，缺少逐条公告时间及历史修订版本。固定基金名单均在期初已上市，但没有同期定档的选基规则或退市处置。结论限于这几个存续基金及该快照。`strategy.py:41`、`strategy.py:62`、`strategy.py:77`、`config.yaml:2`、`README.md:37`。
3. **低｜共同缺失的交易日无法被当前校验发现。** 代码检查区间端点、日期顺序和各已收录行是否完整。若三只基金同一天均漏报，该日不会进入联合索引，执行和现金释放会沿缓存顺延。本次静态审查未逐日比对交易所日历。`strategy.py:65`、`strategy.py:77`、`strategy.py:167`、`strategy.py:216`。
4. **低｜论文口径经改编。** 论文第 5.3 节用指数和重叠的一年期窗口，本文实现用 ETF、SHY 折现、连续持仓、非重叠规划期、周度与规划起点发信号，并将风险权重限制在 0–100%。高波动转为满配风险资产与论文 A+N 的方向一致。式 (16) 展开式比式 (14) 多乘一个时间步长，代码按式 (16) 首行的 CP = AP 采用式 (14) 的一次年化，README 已披露。`README.md:26`、`README.md:27`、`README.md:28`、`README.md:29`、`strategy.py:204`、`strategy.py:207`、`strategy.py:215`。[Li、Wu、Zhang 论文正文](https://arxiv.org/html/2408.07969v1)

## 数据与滞后

- **数据。** 唯一行情来源是公开可免费查看的 Yahoo Finance，缺缓存时调用 `yfinance.Ticker.history`。缓存的采集时间与复跑日志首行相同。SPY 和 SHY 用于持仓和信号，BIL 只用于超额夏普。执行路径没有 CRSP、WRDS、PERMNO、加密货币取数、付费 API、券商接口或下单代码。`strategy.py:20`、`strategy.py:41`、`strategy.py:54`、`strategy.py:143`、`strategy.py:276`、`strategy.py:286`、`config.yaml:2`。[Yahoo Finance 历史行情说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html)
- **行情与现金。** 采用拆股调整的开收盘价，收盘总收益用收盘价和单列的除息分配计算。缓存内 SPY 和 SHY 无拆股，BIL 的反向拆股只涉及业绩比较序列。除息日隔夜持仓获得应收，当日收盘计入组合价值。自除息日加 60 个日历日起，首个交易日开盘释放为成交现金。该设定是对到账日的近似，抽查的发行方安排显示可让现金闲置更久。输入没有宏观、财报或其他需另加发布时间滞后的序列。`strategy.py:57`、`strategy.py:91`、`strategy.py:159`、`strategy.py:170`、`strategy.py:176`、`strategy.py:190`、`README.md:34`。[State Street 分配日历](https://www.ssga.com/library-content/products/fund-data/etfs/us/distribution/SPDR_Dividend_Distribution_Schedule.pdf)、[iShares SHY 分配记录](https://www.ishares.com/us/products/239452/ishares-1-3-year-treasury-bond-etf-shy)
- **成本与基准。** 佣金 2 bps 加滑点 3 bps，对买、卖两腿各自的成交额扣费，同一开盘求解资金约束。基准适用同样费用和现金规则。开盘价一次成交、碎股、同时使用卖出所得和固定滑点均为模拟假设，README 已披露。`config.yaml:19`、`config.yaml:20`、`strategy.py:38`、`strategy.py:126`、`strategy.py:134`、`strategy.py:288`、`README.md:35`、`README.md:36`、`README.md:52`。
- **样本。** IS 为 2014-01-02 至 2024-08-30，OOS 为 2024-09-03 至 2026-10-30。稳健性变体先截断数据再模拟，默认组持仓及应收跨切点连续。代码未用变体结果反选默认参数。这里的 OOS 是回顾性时间留出，代码和日志本身无法证明配置在首次查看 OOS 前已经锁定。`config.yaml:7`、`strategy.py:253`、`strategy.py:274`、`strategy.py:281`、`strategy.py:287`、`strategy.py:293`、`README.md:41`。

## 第二遍：滞后与幸存者偏差

- **滞后和标签。** 重新沿数据、信号、队列和开盘成交追踪。滚动统计以信号日为末端，二次变差增量使用前一日系数，AP 的镜像起点最迟为信号日。当日收盘数据最早在当日收盘进入信号，没有未来收益标签。先取旧目标在开盘成交，再按当日收盘估值，将新目标写入 `i + lag`。配置滞后一日，入口拒绝小于一日的设定。因此当日收盘信号没有同日开盘或同日收盘成交。`strategy.py:94`、`strategy.py:100`、`strategy.py:106`、`strategy.py:178`、`strategy.py:193`、`strategy.py:206`、`strategy.py:216`、`strategy.py:248`、`config.yaml:18`。
- **缺失值和发布时间。** 联合索引缺行情时拒绝运行。`fillna(0.0)` 与 `fillna(1.0)` 用于累积量的初始中性值，没有对报价向前或向后填充。除息信息在信号日收盘后进入目标。发行方资料支持普通分配在除息时已公告，但缓存只存除息日及金额，无法逐条追溯初始公告与修订。资金约束使用开盘持仓市值和可用现金，分配款按延迟规则进入可用现金。`strategy.py:65`、`strategy.py:85`、`strategy.py:108`、`strategy.py:110`、`strategy.py:170`、`strategy.py:190`。[State Street 分配说明](https://www.ssga.com/us/en/individual/resources/documents/etf-dividend-distributions)、[iShares 分配日历及公告口径](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- **基金名单。** SPY、SHY 和 BIL 分别成立于 1993 年、2002 年和 2007 年，均早于 2011 年预热起点，缓存覆盖到评估期末，无成立前价格或样本内退市填补。程序直接使用基金自身的历史行情，没有取当前指数成分股回填历史，也没有按未来回报、未来上市或事后指数成员身份筛选。名单本身是事后固定的存续基金样本，代码要求这些标的有完整覆盖，未处理退市回收或替换。`config.yaml:2`、`config.yaml:7`、`strategy.py:77`、`strategy.py:144`、`strategy.py:242`、`README.md:37`。[SPY 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy)、[SHY 基金资料](https://www.ishares.com/us/products/239452/ishares-1-3-year-treasury-bond-etf-shy)、[BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 开盘数量以昨日或更早入队的目标、旧份额乘成交日开盘价、已释放现金及费率为输入。`funded_trade` 用开盘市值求能覆盖双边费用的成交后目标名义金额和现金余额，目标金额再除以同一开盘价得到新份额。成交日收盘只在成交后进入估值和后续信号。除息日新应收在开盘成交后才入账。基准也调用同一开盘定量函数。`strategy.py:116`、`strategy.py:125`、`strategy.py:131`、`strategy.py:134`、`strategy.py:170`、`strategy.py:179`、`strategy.py:183`、`strategy.py:186`、`strategy.py:190`、`strategy.py:193`。

## 参数敏感性

- **主参数。** 回看 252 个交易日、规划期 252 个交易日、风险厌恶 1.4、切换阈值 10%、年化波动下限 1%，外加再平衡频率、信号滞后、佣金、滑点和分配到账延迟。A 分支对漂移和方差估计有依赖，AP 经指数项影响目标，最终权重在边界截断。跨过波动阈值会直接转为满配 SPY，若 A 分支在阈值附近给出较低权重，配置便会跳变。`config.yaml:12`、`config.yaml:21`、`strategy.py:98`、`strategy.py:200`、`strategy.py:208`、`strategy.py:215`。
- **既有 IS 比较。** 回看 210 或 294 日、阈值 8% 或 12% 的四行与默认 IS 的全部汇总指标相同。这与满配 SPY 的观测相符，无法据此判断 A 权重对这些参数的稳健性。取消切换后，IS 成交由 43 笔增至 295 笔，换手明显提高，CAGR 和超额夏普下降。费用翻倍时仍是 43 笔且指标小幅变动，费用压力结果只覆盖默认组的低换手路径。风险厌恶、规划期、波动下限、交易频率和延迟均无单独敏感度结果。`config.yaml:23`、`strategy.py:255`、`strategy.py:274`、`strategy.py:280`、复跑日志第 4 至 10 行。
- **判断。** 默认设置在已测邻域表现相同，配置结果对是否启用切换有明显依赖，未展示稳定的主动配置增益。本会话仅复用正式日志，未另开探针或参数网格，也未按 OOS 结果调整参数。

## 建议

按研究用途保留这次结果，在摘要明确默认组的 51 笔成交均为 SPY，收益接近含成本的 SPY 再投基准。日后若继续研究该配置，可先在 IS 记录 A/N 分支次数、目标权重分布及资金释放与再投时点，再用发行方公告核对分配时点，并把交易日历完整性和选基依据写入数据说明。
