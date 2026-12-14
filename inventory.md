# Upstream release-verification controls inventory

Pinned upstream: `postfiatorg/postfiatd` commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. All permalinks are to that
immutable commit. Line numbers verified with `grep -n` on a local
checkout of the pinned commit. Search scope for absent controls:
`.github/`, `Dockerfile`, `scripts/` (case-insensitive grep for
cosign, sigstore, sbom, syft, slsa, provenance, attest, sha256sum:
0 hits each in the pinned tree).

## Present controls

| Control | Evidence |
|---|---|
| Version source of truth in source | `versionString = "1.0.9"` — https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/libxrpl/protocol/BuildInfo.cpp#L39 |
| CI extracts version from source, fails if empty | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/.github/workflows/build.yml#L49 |
| Existing versioned Docker tag is not overwritten (build fails if tag exists) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/.github/workflows/build.yml#L61-L73 |
| Images pushed to Docker Hub `agtipft/postfiatd` with versioned + rolling `-latest` tags | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/.github/workflows/build.yml#L75-L93 |
| GitHub release created per version tag, targeted at the build commit | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/.github/workflows/testnet-build.yml#L70-L71 |
| Operator upgrade path documented as pull + restart, confirm via `server_info` build_version | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/.github/workflows/testnet-build.yml#L60-L68 |

## Absent controls (explicit)

| Control | Status in pinned tree |
|---|---|
| Release artifact signature (GPG/cosign/Sigstore/ML-DSA) | ABSENT — no signing step in any workflow; the only `gpg` use is importing Caddy's apt key in deploy.yml |
| Published checksum file (SHA256SUMS) | ABSENT — no `sha256sum` in `.github/`, `Dockerfile`, `scripts/` |
| SBOM | ABSENT — no syft/SBOM step |
| Build provenance / SLSA attestation | ABSENT — `docker/build-push-action@v5` invoked without `provenance:`/`sbom:` inputs (build.yml#L87-L93) |
| Image digest pinning for operators | ABSENT — upgrade docs use rolling `-light-latest` tag + `docker compose pull` (testnet-build.yml#L60-L64); no digest is published in release notes |
| Reproducible-build controls | ABSENT — no SOURCE_DATE_EPOCH or reproducibility check in Dockerfile/workflows |
| Signed update metadata / rollback floor | ABSENT — no manifest, no minimum-version policy published |
| Documented release-signing key / policy | ABSENT — no public key or verification instructions in the pinned tree |

## Consequence for a consumer

A consumer can check that a pulled image reports the expected
`build_version`, but cannot cryptographically verify that the image
or binary came from the pinned commit, cannot detect a tampered or
substituted artifact from published data, and has no signed floor
against rollback to an older vulnerable release. The reference
verifier in this repository shows the consumer-side checks that
would close that gap once upstream publishes a signed manifest.
