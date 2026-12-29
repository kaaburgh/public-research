set -eu
export OPENBLAS_NUM_THREADS=1
for seed in 61 62 63; do
 python allocate.py "$seed" 4 3 227 base,axis0,axis1,axis2,axis3 >trial$seed
 python allocate.py "$seed" 4 4 340 base,axis0,axis1,axis2,axis3 >wide$seed
 python oracle.py "$seed" >extra$seed
done
for w in 4 3; do
 for seed in 71 72 73; do python confirm.py "$seed" "$w" >confirm$w-$seed; done
done
python freeze.py
python paired.py
python check_best.py
