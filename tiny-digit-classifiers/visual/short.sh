export OPENBLAS_NUM_THREADS=1
for set in "3 2 55" "4 2 55" "2 3 55" "3 3 91" "4 3 91" "4 3 145"; do
 python additive.py $set 52 >experiments/b${set// /-} &
 if (( $(jobs -pr|wc -l)>=3 )); then wait; fi
done
wait
