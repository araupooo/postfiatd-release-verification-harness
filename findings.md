# Findings (severity-rated, tied to observed evidence)

Pinned upstream: postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`. Evidence: `inventory.md`
permalinks and `evidence/case-*.log`.

1. **HIGH — No release signature or documented verification key.**
   A substituted Docker image or binary is indistinguishable from a
   genuine release using published data. The reference verifier's
   wrong-key and missing-signature cases show the check that cannot
   be performed upstream today.
2. **HIGH — Rolling `-latest` tag is the documented upgrade path.**
   Operators pull a mutable tag with no digest pinning
   (testnet-build.yml#L60-L64), so the artifact can change under the
   same name between pulls.
3. **MEDIUM — No published checksums.** Tampering in transit or at
   rest cannot be detected from published data; the tampered case
   (digest-mismatch) has no upstream counterpart input.
4. **MEDIUM — No rollback floor.** Nothing signed prevents serving
   an older vulnerable version as current; the rollback case shows
   the missing policy check.
5. **MEDIUM — No SBOM or build provenance.** `build-push-action` is
   used without provenance/SBOM inputs, so consumers cannot audit
   what went into an image or tie it to the source commit beyond
   the tag name.
6. **LOW — Version integrity rests on a source string.** The only
   version anchor is `versionString` in BuildInfo.cpp#L39, reported
   back by the binary itself via `server_info`; a modified binary
   can report any version.
7. **POSITIVE — Versioned tags are not overwritten.** CI fails if
   the versioned Docker tag already exists (build.yml#L61-L73), and
   GitHub releases target the build commit
   (testnet-build.yml#L70-L71). These are real controls to build on.
