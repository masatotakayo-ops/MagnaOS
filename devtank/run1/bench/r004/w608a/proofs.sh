#!/bin/sh
# sh proofs.sh  (about 1 minute). Reruns the proof behind every covered row and saves output in ev/proof/.
cd "$(dirname "$0")"; B=/tmp/claude-0/s/810509977660/bench; export PYTHONDONTWRITEBYTECODE=1
mkdir -p ev/proof
python3 prove.py > ev/proof/chains.txt; echo "chains exit=$?"; tail -1 ev/proof/chains.txt
python3 prove.py --selftest > ev/proof/selftest.txt; cat ev/proof/selftest.txt
sh ev/gate_spike.sh > ev/proof/gate.txt 2>&1; echo "gate exit=$?"; tail -1 ev/proof/gate.txt
sh ev/noca_approval.sh > ev/proof/workers.txt 2>&1; tail -1 ev/proof/workers.txt
W=$PWD; (cd $B/freefall && PYTHONPATH=$W/ev/deps:src timeout 250 python3 -B -m pytest -p no:cacheprovider -q tests/test_protocol_spec.py 2>&1 | tail -4) > ev/proof/deskagent.txt; tail -1 ev/proof/deskagent.txt
echo "store manifests: $(ls $B/AgentVerse-OS/store/*/manifest.yaml | wc -l)" | tee ev/proof/store.txt
