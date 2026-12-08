#!/bin/bash
# Re-run the full extraction from the converted text files (run from response_covariates/)
set -e
cd "$(dirname "$0")/.."
python3 -I scripts/index.py
python3 -I scripts/t2_all.py
python3 -I scripts/build_hz.py > /dev/null
python3 -W ignore -I scripts/agg_hz.py > /dev/null
python3 -I scripts/run_contacts.py
python3 -I scripts/run_alerts.py
python3 -I scripts/run_poe.py > /dev/null
python3 -I scripts/p_ppl.py > /dev/null
python3 -I scripts/extract_narr.py > /dev/null
python3 -I scripts/extract_events.py > /dev/null
echo ALL DONE
