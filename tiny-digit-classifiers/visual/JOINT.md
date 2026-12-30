# Coupling two feature columns to one byte

Follow-up to ALLOCATION.md. No test data. Fixed original EMNIST split and software environment from README.md. For fresh fits run bash jrun.sh after data.py. For saved checkpoints use python jcheck.py, python joint_report.py and python joint_literal.py 431 (or any size in joint-literal.txt). Wall seconds per checkpoint are in the JSONL records. Actual training ran independent seeds concurrently.

## Hypothesis and implementation

Index i ordinarily contributes the centered ten-class codeword B[b_i] to coefficient i mod D. The new decoder also adds H[b_i] to a second coefficient. joint.py folds both contributions before scoring. The block optimizer includes a cross term in the local quadratic loss, using the product of the two feature columns and a diagonal approximation in class space. It does not account for every interaction between simultaneous byte edits. Initialization projects a ridge teacher onto paired vectors. No teacher or fitted table is used at inference.

Seed 20261231 held out 24000 from the 216000 training rows for screening. Each setting uses training seeds 81–83 and the final iteration (1399). All comparisons at 227 bytes below include the entire code.

|Scheme|Encoded bytes|Mean correct|Plain at same payload|
|---|---:|---:|---:|
|Plain cyclic|127|22624.7|22624.7|
|Double the byte string, shift by 125 mod 72|125|22026.0|22632.0|
|Next channel, half strength|107|22300.0|22561.0|
|Shift by six, half strength|107|22236.7|22561.0|
|Reverse positions and classes, half strength|106|22114.3|22536.0|
|Next position, powers 21–30, half strength|99|22339.7|22508.0|

The second power range was the strongest coupled candidate at 227. At 340 bytes it scored 22916.3 vs 22895.0 plain, 22770.3 shift-six and 22669.7 reversal. We chose the dual power decoder for confirmation. Its shift wraps over the encoded string before cycling over features. First powers are 11–20. Signed int64 overflow is intentional. Division by two occurs before adding the second contribution.

## Main validation

Fit on 216000 with seeds 91–93. Same batch schedule for all three variants. 460 bytes was added as an exploratory extension after the 340-byte screen. Mean correct out of 24000 at step 1399.

|Full bytes|Plain|Plain at dual payload (29 fewer total bytes)|Dual|Dual vs plain, pp|
|---|---:|---:|---:|---:|
|227|22816.7|22602.3|22436.0|−1.586|
|340|23042.3|23027.3|22928.3|−0.475|
|460|23129.7|23153.3|23101.3|−0.118|

Dual lost all nine comparisons against either control. At 227 bytes the mean deficit of 381 images decomposes into 214.3 from reducing the baseline payload and 166.3 from switching decoder at fixed payload. This is a path-specific comparison. At 460 even the sign of the payload effect reverses. Coupling reduces independent choices and may make optimization harder. This does not rule out other joint decoders or more powerful solvers.

[Paired counts](joint-pairs.txt) show budget, seed, then vectors for plain, payload-matched plain and dual (correct, 7→9, 9→7, 8→9), then dual gains/losses vs plain. [Screen](joint-screen.jsonl) and [main](joint-final.jsonl) contain 84 and 54 checkpoints, two per fit, including exact source. jcheck checks all counts and samples literal execution every 397th row. [Full replay](joint-literal.txt) runs every validation image with imports once per program. It covers the best final-step dual and payload-matched baseline per budget. Files dual227.py, dual340.py and dual460.py are experimental alternatives.

## Revised observed frontier within the visual branch experiments

|Bytes|Correct|Percent|
|---:|---:|---:|
|[154](model154.py)|22060|91.917|
|[190](model190.py)|22553|93.971|
|[198](tile198.py)|22636|94.317|
|[227](model227.py)|22908|95.450|
|[311](tile311.py)|23129|96.371|
|[431](tile431.py)|23196|96.650|

All three additions are ordinary cyclic controls. The 311-byte result beats the 340-byte incumbent by 19 examples and 431 beats the 700-byte incumbent by 18. These are selected maxima on reused validation data, not evidence that smaller models generalize better. The 311-byte winner varied from 22965 to 23129 across seeds. The earlier 128-feature logistic reference remains at 23621. No test claim is made.
