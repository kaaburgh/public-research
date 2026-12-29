export OPENBLAS_NUM_THREADS=1
for seed in 45 46 47; do
 for spec in "13 3 55" "4 3 57" "14 4 127" "4 4 129"; do
 python search.py $spec $seed >experiments/s$seed-${spec// /-} &
 done
 wait
done
