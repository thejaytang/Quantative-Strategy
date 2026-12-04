#!/bin/bash
P=/workspace/quant_repo_staging/Quantative-Strategy/pending/$1
echo "=== $1"; cat $P/config.yaml
echo "--- README (data/exec/run/defects)"; sed -n '/## 数据/,$p' $P/README.md
echo "--- LOG tail"; sed -n '/日志原文/,$p' $P/backtest_results.md | grep -v RESULTS_JSON | cut -c1-400
