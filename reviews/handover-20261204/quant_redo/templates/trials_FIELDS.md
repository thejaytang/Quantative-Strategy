# 试验账本字段说明（`trials.csv`）

**一次回测运行就记一行**，包括失败、中途放弃、调参、换股票池、换数据的。N（DSR、Bonferroni、BH 用的试验次数）= 全表 `n_trials` 之和。
不要手工编辑已有行：每行的 `prev_row_sha256` 是上一行内容的 sha256，改过或删过任何一行，`python -m qredo ledger-check` 都会报“hash chain broken”，评估结果会变成 `VOID`。只用 `python -m qredo register / log / open-lockbox`（或 `qredo.workflow`）追加。

| 字段 | 必填 | 含义 |
|---|---|---|
| trial_id | 是 | 全表唯一，例如 `H-2027-001-d007` |
| timestamp | 自动 | 带时区的 ISO 时间 |
| family_id | 是 | 假设族；锁箱按族只开一次 |
| hypothesis_id | 是 | 对应 `prereg/<id>.md` |
| prereg_sha256 | 回测必填 | 运行时 prereg 文件的 sha256；与当前文件不符则评估 `VOID` |
| kind | 是 | `registration`（n_trials=0）、`backtest`、`backfill`（历史汇总，可 n_trials>1）、`lockbox_open`、`forward` |
| segment | 回测必填 | `design`、`validation`、`lockbox`、`full`、`forward` |
| status | 是 | `registered`、`run`、`failed`、`discarded`、`selected`、`reported` — **failed/discarded 照样计入 N** |
| n_trials | 是 | 本行代表几次试验；只有 backfill 可以 >1 |
| params_json | 建议 | 本次参数（JSON） |
| universe | 建议 | 逗号分隔的代码 |
| data_snapshot_sha256 | 建议 | 行情快照哈希（`load_snapshot().snapshot_sha256`） |
| sharpe_ex_ann | 建议 | 本次的年化超额 Sharpe；≥20 个值时 DSR 用它们的方差，否则用零技能理论方差 |
| years | 建议 | 样本年数 |
| p_one_sided | 建议 | 单边 p 值；缺失的按 p=1 进入 BH/Holm（只会更保守） |
| notes | 否 | 说明 |
| prev_row_sha256 | 自动 | 哈希链 |

回填建议：现仓库的历史试验用一行 `backfill` 汇总，`n_trials=3140`（197 个 strategies + 343 个 pending 自报的 2943 组参数，见 `../quant_review3/defects_ranking.md`）；只想算已收录 + pending 目录数时用 540。宁可多算，不要少算。
