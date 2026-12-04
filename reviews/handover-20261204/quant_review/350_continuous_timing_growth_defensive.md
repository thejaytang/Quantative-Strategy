# 350 — 350_continuous_timing_growth_defensive.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/350_continuous_timing_growth_defensive.py`（只读审阅，未运行）
- 风险等级：**中**
- 结论：**可信度低：IS 只有 9 个月，超额只有 0.02**
- 作者公布的数字：全样本 Sharpe 0.916（基准 0.893）；IS 2017-10 到 2018-06。

## 逐项检查（行号对应上述文件）

- **IS 窗口异常短**：第 8–9 行：IS 只有约 9 个月，OOS 约 8 年。作者自认 OOS 与作者研究期重叠，属于回顾性切分。
- **超额不显著**：第 18–19 行。
- **事后选 ETF**：第 6、13 行：COWZ（2016 年上市）、FDVV 等新 ETF 决定了样本起点；成长篮子 QQQ/XLK/VGT 高度重叠。
- **前视**：第 11 行：DGS10 和 VIX 额外滞后 1 天，处理稳健。
- **成本**：第 10 行：12bp，偏保守，好。

## 建议修复（只是建议，未改仓库）

1. 用更长历史的代理 ETF（例如 IVW/IVE）把样本延长到 2005 年以后重跑。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。
