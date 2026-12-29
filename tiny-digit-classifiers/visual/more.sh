export OPENBLAS_NUM_THREADS=1
for n in 127 240 360; do
 for hw in '13 3' '14 4' '15 5'; do python search.py $hw $n 44 >experiments/r$n-${hw:0:2} & done
 wait
done
