export OPENBLAS_NUM_THREADS=1
for n in 57 129 216 384; do
 for w in 2 3 4 5 6 8; do
 if ((72*w>=n)); then python search.py 4 $w $n 43 >experiments/g$n-$w & fi
 done
 wait
done
