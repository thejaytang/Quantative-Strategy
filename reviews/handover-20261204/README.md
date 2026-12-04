# 量化同步包（目标：thejaytang/Quantative-Strategy 的新分支；整包只放在 `reviews/handover-20261204/` 下；仅准备，未推送）

> **暂缓说明：** prereg 文件因署名问题暂缓，tracker/相关测试需放回后运行；文中引用的 prereg 文件暂未随包。文中所列哈希原样保留、未改动。

内容只含我方代码与文档，全部**研究用途，非投资建议**。

| 目录 | 内容 | 审查性质 |
|---|---|---|
| `quant_review/` … `quant_review5/` | 对仓库已有策略的独立回测偏差审阅（R1–R5）、机械筛查、复现脚本、30 个策略的逐个审阅 | 对 Codex 策略的**非作者审查**；这些审阅本身没有再被独立复核 |
| `quant_redo/` | `qredo` 评估包（事前登记、试验台账、DSR/多重检验、bootstrap）与测试 | **作者自审**（写作者自己检查） |
| `quant_forward/` | `qfwd` 前向纸面跟踪、`tracking/`（`prereg_587_1016.md`、`trials.csv` 暂缓，见下） | **作者自审** |

## 标签规则（本包版）
- 策略状态只用 **PENDING / INVALID**。原仓库表中标为已收录的条目，在本包文档里写作 `PENDING†`（† = 旧版已收录、按 PENDING 处理，仅作者自审）。
- `qredo` 的评估输出里有它自己的状态词（`NO_EVIDENCE`、`INTERIM` 等，见 `quant_redo/qredo/evaluate.py` 开头）和闸门 PASS/FAIL。它们是评估工具的内部输出，**不是仓库策略状态标签**；（`quant_redo/README.md` 开头已明写；`SUMMARY.md` 与 README §7 表格里原来叫 status 的列已改名为“评估工具输出（非策略状态）”。）
- 三个脚本（`quant_review2/repro/multi_test.py`、`parse_catalog.py`，`quant_review5/scripts/notes_manual5.py`）按旧版 README 的状态字段解析，代码里仍有字面量 `ACCEPTED`，没有改（改了会让脚本失效）。

## 暂缓的 prereg（重要）
**prereg 文件因署名问题暂缓，tracker/相关测试需放回后运行；文中引用的 prereg 文件暂未随包。** 暂缓文件：`prereg_587_1016.md`、`prereg_RETRO-{924,1016,1130}.md`、`trials.csv`、`trials_retro.csv`、6 个 json 报告、`author587_monthly.csv`。凡提到这些文件哈希的 md / 说明处（`quant_forward/README.md`、各 `report_*.md`、`H-2026-587-1016-*-hist.md`、`tracking/replay_last60.NOTE.md`、`COMMANDS.txt`）都已加同一句说明，哈希原样不动。

## 没有放进来的
- 行情快照 `quant_forward/data/snapshots/panel_2026-12-03.csv.gz`：只放 `.sha256` 与 `SNAPSHOT_SOURCE_AND_LICENSE.md`（来源与许可：**不确定**）。
- 所有 `data/`、`data_cache/`、`snapshot/`（Yahoo、Ken French 原始文件）、`.pkl`、`.gz`、`.venv`、`__pycache__`、`.pytest_cache`。
- 所有 `repo_copy/`（含 `quant_review5/repo_copy`）。
- 大于 400 KB 的 json（`pending_parsed.json`、`parsed_197.json`、`all_197_metrics.json`）。
- **暂缓（Gatekeeper 终验决定，放在 `sync_stage/quant_held/`，不在包里）**：4 个 prereg 文件、`trials.csv`、`trials_retro.csv`、6 个引用其哈希的 json 报告、`tests/fixtures/author587_monthly.csv`。因此包内的 `qfwd/track.py`（读取 `prereg_587_1016.md` 算哈希）和依赖该 fixture 的测试在这些文件放回之前不能完整运行；`test_port_reproduces_author_587_targets` 已改成“夹具缺失则 skip 并提示重建方法”。
- README 首页改动：见 `sync_stage/diffs/README_first_page_latest.diff`，**不在本包里**。
- 本包不触碰仓库里已有的 `strategies/`、`pending/`、`README.md`、`requirements.txt`、`STAGE_HOLD`/`HOLD_WRITERS`/冻结清单等任何文件；新文件全部在 `reviews/handover-20261204/` 下。

## 路径
文档里残留的 `/workspace/...` 是写作时的本机路径，仅作出处；本包版已把 `/workspace/investment-system/...` 换成 `<LOCAL_DIR>` / `python3`。
