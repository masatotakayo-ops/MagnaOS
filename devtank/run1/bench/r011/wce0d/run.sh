# one command, under 90 s: probe on the G2 master (copy), on the repaired copy, then the plants
cd "$(dirname "$0")"; python3 l1probe.py /home/user/MagnaOS/devtank/run1/bench/r010/w4b5e/master; python3 l1probe.py repaired; python3 mutate.py
