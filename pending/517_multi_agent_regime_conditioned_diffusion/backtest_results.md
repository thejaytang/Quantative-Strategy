# backtest_results — 517_multi_agent_regime_conditioned_diffusion

- 状态：已回测
- 作者：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）；来源候选 C140；审查：完成后由独立 Codex 会话自审（REVIEW_codex_self.md），不是独立第三方审查
- 运行命令：`cd /workspace/investment-system/strategies/517_multi_agent_regime_conditioned_diffusion && /workspace/investment-system/strategies/.venv/bin/python strategy.py`
- 运行开始：2026-11-27 09:14:06 CET；耗时：8s；退出码：0
- 日志路径：/workspace/investment-system/strategies/517_multi_agent_regime_conditioned_diffusion/logs/run_20261127_091406.log
- 日志 sha256：a5e7adc78edaf61aba478d6f86c4db85a792a61c4fabf7726fbc1a053dc969c0
- 全样本 n_trades：1049
- 本文件由编排器从日志逐字复制生成，未改动任何数字。

## 日志原文（最后 80 行，逐字复制）

```
DATA_FETCHED_AT: 2026-11-27T08:11:10+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=True dividend- and split-adjusted Open and Close.
RISK_FREE: BIL daily adjusted-close total return
ROBUSTNESS (IS ONLY)
  official: {"cagr": 0.0796901124255216, "ann_vol": 0.08118337970968115, "sharpe": 0.9851899440357882, "sharpe_excess": 0.9335800593437604, "max_drawdown": -0.1270975651757904, "total_return": 1.3214632279623486, "turnover": 1.8788767640529167, "n_trades": 706}
  lookback_days=231: {"cagr": 0.07477629304345923, "ann_vol": 0.0820590812621542, "sharpe": 0.9199464564604856, "sharpe_excess": 0.8689286549945345, "max_drawdown": -0.15800113855030395, "total_return": 1.2080136296074082, "turnover": 1.9817991734333211, "n_trades": 712}
  lookback_days=273: {"cagr": 0.07557670022402974, "ann_vol": 0.08114342929234276, "sharpe": 0.9385849786836419, "sharpe_excess": 0.8869621083100274, "max_drawdown": -0.1529098381067655, "total_return": 1.2261426928174082, "turnover": 1.9503713946313685, "n_trades": 710}
  cvar_alpha=0.925: {"cagr": 0.0787609076513438, "ann_vol": 0.08035609727817881, "sharpe": 0.9837837804821948, "sharpe_excess": 0.9316825255606294, "max_drawdown": -0.13563458360808645, "total_return": 1.2996120620869775, "turnover": 1.7332816527030164, "n_trades": 695}
  cvar_alpha=0.975: {"cagr": 0.08053542781686396, "ann_vol": 0.08208552955980772, "sharpe": 0.9847920150084987, "sharpe_excess": 0.933806136708824, "max_drawdown": -0.1311640965833174, "total_return": 1.3415054130141133, "turnover": 1.932623898955924, "n_trades": 704}
  crisis_tail_multiplier=2.0: {"cagr": 0.08148386711173194, "ann_vol": 0.08059125115368021, "sharpe": 1.0124367020855787, "sharpe_excess": 0.9600706509167065, "max_drawdown": -0.1307764259531935, "total_return": 1.3641797738902945, "turnover": 1.900240344226511, "n_trades": 703}
  crisis_tail_multiplier=4.0: {"cagr": 0.07985348113511459, "ann_vol": 0.08148033052565805, "sharpe": 0.983753846559403, "sharpe_excess": 0.9322119688345366, "max_drawdown": -0.1420308682325454, "total_return": 1.3253244535773994, "turnover": 1.8542746600594449, "n_trades": 710}
  cost_bps=20.0: {"cagr": 0.07766254490590763, "ann_vol": 0.0811809043548037, "sharpe": 0.9620566660824296, "sharpe_excess": 0.9105063125538085, "max_drawdown": -0.1294068017203286, "total_return": 1.2740241753857937, "turnover": 1.8788767640529167, "n_trades": 706}
Date range: 2009-01-02 to 2025-12-31
STRATEGY IS: {"cagr": 0.0796901124255216, "ann_vol": 0.08118337970968115, "sharpe": 0.9851899440357882, "sharpe_excess": 0.9335800593437604, "max_drawdown": -0.1270975651757904, "total_return": 1.3214632279623486, "turnover": 1.8788767640529167, "n_trades": 706}
STRATEGY OOS: {"cagr": 0.07942830454452032, "ann_vol": 0.1093196669912138, "sharpe": 0.7539680973292561, "sharpe_excess": 0.5145165799780259, "max_drawdown": -0.21112551721533768, "total_return": 0.5799230143709586, "turnover": 1.384253254613294, "n_trades": 343}
STRATEGY FULL: {"cagr": 0.0795977744286287, "ann_vol": 0.09207985824785617, "sharpe": 0.8779600103991687, "sharpe_excess": 0.7485504223508316, "max_drawdown": -0.21112551721533757, "total_return": 2.667733180873612, "turnover": 1.7044398481888026, "n_trades": 1049}
BENCHMARK monthly_equal_weight_same_etfs IS: {"cagr": 0.0975945404528189, "ann_vol": 0.10344658713531509, "sharpe": 0.9520840437730459, "sharpe_excess": 0.9113472939056659, "max_drawdown": -0.1642429142781734, "total_return": 1.7811177958481488, "turnover": 0.4321894454154588, "n_trades": 792}
BENCHMARK monthly_equal_weight_same_etfs OOS: {"cagr": 0.11666534016629626, "ann_vol": 0.1369924008145942, "sharpe": 0.874296685510455, "sharpe_excess": 0.6831102649721078, "max_drawdown": -0.2233810765422416, "total_return": 0.9354302979028699, "turnover": 0.3576701086433552, "n_trades": 432}
BENCHMARK monthly_equal_weight_same_etfs FULL: {"cagr": 0.1042826975240132, "ann_vol": 0.11637176782906425, "sharpe": 0.9108337963774984, "sharpe_excess": 0.8082353343294434, "max_drawdown": -0.2233810765422416, "total_return": 4.3826596441213415, "turnover": 0.4059090057867562, "n_trades": 1224}
PARAM_COMBOS_TRIED: 8
RESULTS_JSON: {"strategy": "517_multi_agent_regime_conditioned_diffusion", "data_range": "2009-01-02 to 2025-12-31", "is": {"cagr": 0.0796901124255216, "ann_vol": 0.08118337970968115, "sharpe": 0.9851899440357882, "sharpe_excess": 0.9335800593437604, "max_drawdown": -0.1270975651757904, "total_return": 1.3214632279623486, "turnover": 1.8788767640529167, "n_trades": 706}, "oos": {"cagr": 0.07942830454452032, "ann_vol": 0.1093196669912138, "sharpe": 0.7539680973292561, "sharpe_excess": 0.5145165799780259, "max_drawdown": -0.21112551721533768, "total_return": 0.5799230143709586, "turnover": 1.384253254613294, "n_trades": 343}, "full": {"cagr": 0.0795977744286287, "ann_vol": 0.09207985824785617, "sharpe": 0.8779600103991687, "sharpe_excess": 0.7485504223508316, "max_drawdown": -0.21112551721533757, "total_return": 2.667733180873612, "turnover": 1.7044398481888026, "n_trades": 1049}, "benchmark": {"name": "monthly_equal_weight_same_etfs", "is": {"cagr": 0.0975945404528189, "ann_vol": 0.10344658713531509, "sharpe": 0.9520840437730459, "sharpe_excess": 0.9113472939056659, "max_drawdown": -0.1642429142781734, "total_return": 1.7811177958481488, "turnover": 0.4321894454154588, "n_trades": 792}, "oos": {"cagr": 0.11666534016629626, "ann_vol": 0.1369924008145942, "sharpe": 0.874296685510455, "sharpe_excess": 0.6831102649721078, "max_drawdown": -0.2233810765422416, "total_return": 0.9354302979028699, "turnover": 0.3576701086433552, "n_trades": 432}, "full": {"cagr": 0.1042826975240132, "ann_vol": 0.11637176782906425, "sharpe": 0.9108337963774984, "sharpe_excess": 0.8082353343294434, "max_drawdown": -0.2233810765422416, "total_return": 4.3826596441213415, "turnover": 0.4059090057867562, "n_trades": 1224}}}
```
