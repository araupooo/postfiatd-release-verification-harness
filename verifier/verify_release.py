#!/usr/bin/env python3
"""Consumer-side release verifier (reference policy implementation).

Verifies a release directory containing:
  artifact.bin        the release artifact bytes
  manifest.json       {artifact, version, sha256, prev_manifest_sha256}
  manifest.sig        Ed25519 signature over the canonical manifest bytes
                      (absent in the missing-signature case)
against a pinned public key and a minimum-version floor.

Checks, in order (first failure wins, exit code 2):
  1. signature present           -> REJECT missing-signature
  2. signature valid (Ed25519,   -> REJECT bad-signature
     via `openssl pkeyutl`)
  3. artifact SHA-256 matches    -> REJECT digest-mismatch
     manifest
  4. version >= floor            -> REJECT rollback
All pass: ACCEPT, exit code 0. Usage errors: exit code 64.

This is a policy reference harness with test keys only. It does not
claim any upstream project signs releases this way; see inventory.md
for what the pinned upstream tree actually publishes.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def parse_version(v):
    return tuple(int(p) for p in v.split("."))


def canonical_manifest(m):
    return json.dumps(m, sort_keys=True, separators=(",", ":")).encode()


def verify(release_dir, pubkey_pem, floor):
    d = Path(release_dir)
    manifest = json.loads((d / "manifest.json").read_text())
    print(f"artifact={manifest['artifact']}")
    print(f"version={manifest['version']}")
    print(f"floor={floor}")
    print(f"manifest_sha256={hashlib.sha256(canonical_manifest(manifest)).hexdigest()}")

    sig = d / "manifest.sig"
    if not sig.exists() or sig.stat().st_size == 0:
        print("REJECT missing-signature")
        return 2
    print(f"signature_bytes={sig.stat().st_size}")

    with tempfile.NamedTemporaryFile(delete=False) as tf:
        tf.write(canonical_manifest(manifest))
        msg = tf.name
    r = subprocess.run(
        ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pubkey_pem),
         "-rawin", "-in", msg, "-sigfile", str(sig)],
        capture_output=True, text=True)
    print(f"openssl_verify_exit={r.returncode}")
    if r.returncode != 0:
        print("REJECT bad-signature")
        return 2

    digest = hashlib.sha256((d / "artifact.bin").read_bytes()).hexdigest()
    print(f"artifact_sha256={digest}")
    print(f"manifest_digest={manifest['sha256']}")
    if digest != manifest["sha256"]:
        print("REJECT digest-mismatch")
        return 2

    if parse_version(manifest["version"]) < parse_version(floor):
        print("REJECT rollback")
        return 2

    print("ACCEPT")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(64)
    sys.exit(verify(sys.argv[1], sys.argv[2], sys.argv[3]))
