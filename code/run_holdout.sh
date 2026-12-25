#!/bin/sh
# The single holdout run. Needs raw_disc/ and raw_sealed/ in place (see README) and a python with requirements.txt installed: PY=python sh code/run_holdout.sh
set -e
PY=${PY:-python}
$PY code/build_heat.py hold
echo "=== FROZEN TEST v2 (decides pass or fail)"; $PY code/confirm.py hold --unseal
echo "=== ORIGINAL v1 SPECIFICATION (descriptive, cannot rescue a failure)"; $PY code/confirm_v1_original.py hold --unseal
