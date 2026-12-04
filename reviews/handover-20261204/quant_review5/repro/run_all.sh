#!/bin/bash
# sequential, one process at a time
S=/workspace/quant_repo_staging/Quantative-Strategy/strategies; B=/workspace/handover/quant_review5
for i in "$@"; do
  f=$(ls $S/${i}_*.py); d=$B/repo_copy/$i; mkdir -p $d; cp $f $d/; cmp $f $d/$(basename $f) || echo "COPY MISMATCH $i"
  echo "== $i $(date +%H:%M:%S)"
  ( ulimit -v 3000000; timeout 900 $B/pyenv/bin/python $B/repro/run_hooked5.py $d $(basename $f) ) 2>&1 | tail -8
done
