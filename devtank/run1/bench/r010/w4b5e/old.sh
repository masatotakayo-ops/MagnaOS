#!/bin/sh
# The merged tests against the old package (E0053's aurora_contracts): the new behaviour must fail there.
cd "$(dirname "$0")"; T=$(mktemp -d); cp -r master/. $T/; rm -rf $T/aurora_contracts; cp -r ../../r009/w91da/master/aurora_contracts $T/
# the new NOCA adapter is kept so test_adapters can be imported (E0050, E0051 carry their own before and after)
cp master/aurora_contracts/adapters/noca.py $T/aurora_contracts/adapters/; cp master/aurora_contracts/job.py $T/aurora_contracts/
# modules that do not exist in E0053 are kept from the master so the other files still import
cp master/aurora_contracts/identity.py master/aurora_contracts/ask.py $T/aurora_contracts/
cd $T && python3 -B -m pytest -q -p no:cacheprovider tests/test_adapters.py tests/test_permissions.py > $T.log 2>&1; grep -E '^FAILED|^ERROR|passed|failed|Error' $T.log | cut -c1-150; rm -rf $T $T.log
