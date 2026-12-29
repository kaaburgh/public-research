set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p experiments
python data.py
python inspect_digits.py
python fit.py
python maps.py
python edge.py
python variants.py
for k in 0 1 2 3 4; do python search.py $k 5 128 42 >experiments/run$k; done
for k in 5 6 7; do for w in 3 4; do python search.py $k $w 125 42 >experiments/v$k-$w; done; done
for f in sweep more stability add short; do bash "$f.sh"; done
cat experiments/* >reruns.txt
python holdout.py
python control.py
# The frozen runs.txt is used for exact source replay.
python replay.py
python panel.py
python geometry.py
