#!/usr/bin/env python3
"""Build the five release cases deterministically and run the verifier.

Cases: valid, tampered, wrong-key, missing-signature, rollback.
Writes unedited per-case logs to evidence/case-<name>.log and a
summary to evidence/summary.log. Exits non-zero if any case outcome
differs from its expected ACCEPT/REJECT verdict.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
EVIDENCE = ROOT / "evidence"
ARTIFACT = b"postfiatd release artifact fixture v1.0.9\n" * 64
FLOOR = "1.0.9"

EXPECTED = {
    "valid": (0, "ACCEPT"),
    "tampered": (2, "REJECT digest-mismatch"),
    "wrong-key": (2, "REJECT bad-signature"),
    "missing-signature": (2, "REJECT missing-signature"),
    "rollback": (2, "REJECT rollback"),
}


def canonical(m):
    return json.dumps(m, sort_keys=True, separators=(",", ":")).encode()


def sign(manifest_bytes, key_pem, sig_path):
    msg = sig_path.parent / "manifest.canonical"
    msg.write_bytes(manifest_bytes)
    subprocess.run(
        ["openssl", "pkeyutl", "-sign", "-inkey", str(key_pem),
         "-rawin", "-in", str(msg), "-out", str(sig_path)],
        check=True, capture_output=True, text=True)
    msg.unlink()


def build_case(name, version="1.0.9", artifact=ARTIFACT,
               sign_key="test-signing-key.pem", sign_it=True):
    d = WORK / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "artifact.bin").write_bytes(artifact)
    manifest = {
        "artifact": "artifact.bin",
        "version": version,
        "sha256": hashlib.sha256(ARTIFACT).hexdigest(),
        "prev_manifest_sha256": "0" * 64,
    }
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    if sign_it:
        sign(canonical(manifest), ROOT / "fixtures" / sign_key,
             d / "manifest.sig")
    return d


def main():
    EVIDENCE.mkdir(exist_ok=True)
    cases = {
        "valid": build_case("valid"),
        "tampered": build_case("tampered",
                               artifact=ARTIFACT[:-1] + b"X"),
        "wrong-key": build_case("wrong-key", sign_key="wrong-key.pem"),
        "missing-signature": build_case("missing-signature",
                                        sign_it=False),
        "rollback": build_case("rollback", version="1.0.8"),
    }
    lines, ok = [], True
    for name, d in cases.items():
        cmd = [sys.executable, str(ROOT / "verifier" / "verify_release.py"),
               str(d), str(ROOT / "fixtures" / "test-signing-key.pub.pem"),
               FLOOR]
        r = subprocess.run(cmd, capture_output=True, text=True)
        log = (f"$ python3 verifier/verify_release.py work/{name} "
               f"fixtures/test-signing-key.pub.pem {FLOOR}\n"
               f"{r.stdout}{r.stderr}exit_code={r.returncode}\n")
        (EVIDENCE / f"case-{name}.log").write_text(log)
        exp_code, exp_verdict = EXPECTED[name]
        passed = r.returncode == exp_code and exp_verdict in r.stdout
        ok = ok and passed
        lines.append(f"case={name} exit_code={r.returncode} "
                     f"expected={exp_verdict} "
                     f"result={'PASS' if passed else 'FAIL'}")
    summary = "\n".join(lines) + f"\nall_cases={'PASS' if ok else 'FAIL'}\n"
    (EVIDENCE / "summary.log").write_text(summary)
    print(summary, end="")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
