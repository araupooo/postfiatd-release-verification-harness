# Upstream remediation proposals

Ordered by cost/benefit; each tied to a finding in `findings.md`.

1. **Publish SHA256SUMS + image digests in release notes** (finding
   3, 2). CI already knows the version and tags; emit
   `docker buildx imagetools inspect` digests and a checksum file as
   release assets. No new key management.
2. **Enable build provenance + SBOM** (finding 5). Add
   `provenance: true` and `sbom: true` to the existing
   `docker/build-push-action@v5` step — two lines in build.yml.
3. **Sign the checksum manifest** (finding 1). Start with Sigstore
   keyless signing in CI (no long-lived key), publish the bundle as
   a release asset, and document the expected identity in the repo.
   A hybrid classical + ML-DSA manifest signature is the
   post-quantum step assessed in the baseline pack.
4. **Document digest-pinned upgrade** (finding 2). Replace the
   rolling-tag pull instructions with `image: agtipft/postfiatd@sha256:<digest>`
   per release, keeping `-latest` only as a convenience pointer.
5. **Signed minimum-version floor** (finding 4). Include
   `min_version` and `prev_manifest_sha256` in the signed manifest
   (hash-chained, as modelled by the reference verifier) so
   rollback below the floor is detectable by consumers.
6. **Consumer verification doc** (finding 1, 6). One page: fetch
   manifest + signature, verify, compare digest, then pull by
   digest. The verifier in this repository is a working reference
   for that flow with test keys.
