set -e
cd "$(dirname "$0")"; M=../../r001/w961d/matrix.md
python3 -I ifcheck.py gen
python3 -I ifcheck.py check $M | tee check.out
python3 -I ifcheck.py master $M | tee master.out
python3 -I selftest.py | tee selftest.out
