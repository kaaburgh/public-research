export OPENBLAS_NUM_THREADS=1
for set in "4 4 127" "4 4 384" "5 5 450" "4 3 127" "3 3 55" "4 4 240" "5 5 600" "4 4 192"; do
 python additive.py $set 51 >experiments/a${set// /-} &
 if (( $(jobs -pr|wc -l)>=3 )); then wait; fi
done
wait
