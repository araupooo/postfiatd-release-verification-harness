# Postfiatd release-verification harness

Consumer-side verification for postfiatd release artifacts: what
artifact-integrity controls the pinned upstream tree publishes, which
malformed releases a policy verifier rejects, and which capabilities
remain unsupported upstream.

Baseline (excluded, already covered elsewhere): the ML-DSA / SLH-DSA /
hybrid release-signing comparison pack
(https://github.com/araupooo/postfiatd-release-signing-assessment,
commit d468e0f428f2bddb9cd1ae01f696dcba514ecfdb). Algorithm benchmarks
are not repeated here.

Pinned upstream: postfiatorg/postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55` (versionString 1.0.9).

## Contents

- `inventory.md` — upstream controls inventory with immutable
  file:line permalinks; absent controls marked explicitly.
- `verifier/verify_release.py` — reference policy verifier
  (Ed25519 manifest signature, SHA-256 digest, version floor).
  Test keys in `fixtures/` are test-only, never production keys.
- `tests/run_cases.py` — builds and runs five cases: valid, tampered,
  wrong-key, missing-signature, rollback.
- `evidence/` — unedited per-case logs, summary, SHA256SUMS.
- `capability-matrix.md`, `findings.md`, `remediation.md`.

## Reproduce (clean clone)

```bash
bash run_all.sh
```

Requires python3 (stdlib only) and openssl. Expected: five cases
PASS, `run_all=PASS`, evidence checksums printed. CI runs the same
command on a clean runner (`.github/workflows/ci.yml`).

Honest scope: the verifier is a reference policy implementation. The
pinned upstream tree publishes no signed manifest, checksum file,
SBOM, or provenance for its releases (see inventory.md), so no
upstream artifact can pass this verifier today. That gap is the
finding, not a pass claim.
