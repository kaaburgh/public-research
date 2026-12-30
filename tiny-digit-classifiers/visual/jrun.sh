set -eu
export OPENBLAS_NUM_THREADS=1
for seed in 81 82 83; do
 python joint.py $seed 3 227 inner base double roll1 roll6 flip dual >j$seed
 python joint.py $seed 3 227 inner matchdouble matchroll1 matchflip matchdual >jc$seed
 python joint.py $seed 4 340 inner base roll6 dual flip >jw$seed
done
for seed in 91 92 93; do
 python joint.py $seed 3 227 full base matchdual dual >jf3-$seed
 python joint.py $seed 4 340 full base matchdual dual >jf4-$seed
 python joint.py $seed 4 460 full base matchdual dual >jf5-$seed
done
cat j8? jc8? jw8? >joint-screen.jsonl
cat jf?-9? >joint-final.jsonl
python jcheck.py
python jstats.py joint-screen.jsonl
python jstats.py joint-final.jsonl
python joint_report.py >joint-pairs.txt
for size in 227 340 460 198 311 431; do python joint_literal.py $size; done
