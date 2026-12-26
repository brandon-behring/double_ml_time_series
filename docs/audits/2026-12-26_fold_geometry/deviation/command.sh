F=/home/brandon_behring/Claude/.backups/double_ml_time_series/follow-ups/fold_study; T=$F/tmp/trial_merge; O=$F/tmp/rehearsal_trial; A=$T/docs/audits/2026-12-26_fold_geometry
mkdir -p $A; cp $O/{draws_every_50th.csv.gz,summary.csv,pairs.csv,predictions.csv,report.md,provenance.json} $A/; cp $F/drafts/test_fold_geometry_archive.py $T/test/validation/
WT=/home/brandon_behring/Claude/.worktrees/double_ml_time_series-feat-fold-study
cat > $F/own_26dec/archive_tests.sh <<'EOF'
#!/bin/bash
# The archive's tests on a tree, in both environments. usage: archive_tests.sh <tree> [pytest arguments]
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 DML_N_JOBS=1 NUMPY_MADVISE_HUGEPAGE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$1
cd "$1" || exit 1
F=/home/brandon_behring/Claude/.backups/double_ml_time_series/follow-ups/fold_study
for py in /home/brandon_behring/Claude/.worktrees/double_ml_time_series-feat-fold-study/venv/bin/python $F/env/venv/bin/python; do
  ( out=$($py -m pytest test/validation/test_fold_geometry_archive.py --no-cov -q -p no:cacheprovider --tb=line -rs "${@:2}" 2>&1 | grep -v "Warning\|^$\|warnings.warn"); echo "== $py"; echo "$out" | tail -25 ) & done; wait
EOF
chmod +x $F/own_26dec/archive_tests.sh; time $F/own_26dec/archive_tests.sh $T | cut -c1-260
