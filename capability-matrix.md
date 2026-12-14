# Capability matrix

Reference verifier (`verifier/verify_release.py`) vs pinned upstream
(postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`).
Case evidence: `evidence/case-*.log`, summary `evidence/summary.log`.

| Capability | Verifier | Upstream publishes input? | Case |
|---|---|---|---|
| Accept valid signed release | yes | no signed manifest | valid → ACCEPT |
| Reject tampered artifact | yes (digest) | no checksum file | tampered → REJECT digest-mismatch |
| Reject wrong-key signature | yes | no documented key | wrong-key → REJECT bad-signature |
| Reject missing signature | yes | n/a (nothing signed) | missing-signature → REJECT missing-signature |
| Reject rollback below floor | yes (version floor) | no signed floor | rollback → REJECT rollback |
| Verify image digest vs release | not implemented | no digest published | — |
| Verify SBOM / provenance | not implemented | absent upstream | — |
| Post-quantum signature (ML-DSA) | not in this harness (see baseline pack) | absent upstream | — |
