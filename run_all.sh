#!/usr/bin/env bash
# Clean-clone reproduction: build cases, verify, checksum evidence.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf work
python3 tests/run_cases.py
( cd evidence && sha256sum case-valid.log case-tampered.log \
    case-wrong-key.log case-missing-signature.log case-rollback.log \
    summary.log > SHA256SUMS )
cat evidence/SHA256SUMS
echo "run_all=PASS"
