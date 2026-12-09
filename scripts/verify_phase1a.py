"""Run Phase 1A checks and the unchanged Phase 0 regression manifest."""

import argparse
import hashlib
import json
import math
import platform
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from scripts.verify_phase0 import ROOT, audit_counts, git, sha256, source_snapshot, test_counts

EVIDENCE = Path("verification/phase_1a")
MANIFEST = ROOT / "verification/phase_1a.json"


def doctor() -> int:
    pins = json.loads((ROOT / "reference-pins.json").read_text())
    try:
        version = subprocess.check_output(["uv", "--version"], text=True).split()[1]
    except (OSError, subprocess.CalledProcessError, IndexError):
        version = "unavailable"
    python = platform.python_version()
    in_checkout = git("rev-parse", "--is-inside-work-tree").stdout.strip() == "true"
    lock_present = (ROOT / "uv.lock").is_file()
    print(f"Python {python} (required {pins['python']})")
    print(f"uv {version} (required {pins['uv']})")
    print(f"Git checkout: {in_checkout}; lockfile: {lock_present}")
    return int(
        not (python == pins["python"] and version == pins["uv"] and in_checkout and lock_present)
    )


def inputs() -> dict[str, str]:
    return {
        name: digest
        for name, digest in source_snapshot().items()
        if not Path(name).is_relative_to(EVIDENCE)
    }


def run_commands(manifest: dict[str, Any], suite: str, artifact_dir: Path) -> list[dict[str, Any]]:
    checks = []
    for check in manifest["commands"]:
        argv = [arg.replace("{artifact_dir}", artifact_dir.as_posix()) for arg in check["argv"]]
        log = artifact_dir / f"{check['id']}.log"
        try:
            with (ROOT / log).open("w") as stream:
                code = subprocess.run(
                    argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, check=False
                ).returncode
        except OSError as exc:
            (ROOT / log).write_text(f"{exc}\n")
            code = 127
        checks.append(
            {
                "suite": suite,
                "id": check["id"],
                "argv": argv,
                "exit_code": code,
                "log": log.as_posix(),
            }
        )
        print(f"{suite}/{check['id']}: {code}", flush=True)
    return checks


def inspect_junit(artifact_dir: Path, required: list[str]) -> tuple[dict[str, int], bool]:
    path = ROOT / artifact_dir / "junit.xml"
    if path.is_file():
        data = re.sub(rb'\bhostname="[^"]*"', b'hostname="[redacted]"', path.read_bytes())
        path.write_bytes(data)
    return test_counts(path, set(required))


def checked_rate(rate: float) -> float:
    if not math.isfinite(rate) or not 0 <= rate <= 1:
        raise ValueError("Coverage line rates must be finite and in [0, 1]")
    return rate


def inspect_coverage(path: Path, minimum_rates: dict[str, float]) -> tuple[dict[str, float], bool]:
    tree = ET.parse(path)
    rates = {"app": checked_rate(float(tree.getroot().attrib["line-rate"]))}
    for module in tree.findall(".//class"):
        name = Path(module.attrib["filename"]).name
        rate = checked_rate(float(module.attrib["line-rate"]))
        if name in minimum_rates:
            if name in rates:
                raise ValueError(f"Duplicate coverage entry for {name}")
            rates[name] = rate

    for name, minimum in minimum_rates.items():
        if (
            isinstance(minimum, bool)
            or not isinstance(minimum, (int, float))
            or not math.isfinite(minimum)
            or not 0 <= minimum <= 1
        ):
            raise ValueError(f"Invalid coverage threshold for {name}")
    return rates, all(
        name in rates and rates[name] >= minimum for name, minimum in minimum_rates.items()
    )


def verify() -> int:
    manifest = json.loads(MANIFEST.read_text())
    regression = json.loads((ROOT / manifest["regression_manifest"]).read_text())
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")
    artifact_dir = EVIDENCE / run_id
    phase0 = artifact_dir / "phase0"
    output = ROOT / artifact_dir
    (ROOT / phase0).mkdir(parents=True)
    before = inputs()
    checks = run_commands(regression, "phase0", phase0)
    checks += run_commands(manifest, "phase1a", artifact_dir)
    issues = []
    test_results = {}
    for suite, relative, configuration in (
        ("phase0", phase0, regression),
        ("phase1a", artifact_dir, manifest),
    ):
        try:
            test_results[suite], passed = inspect_junit(relative, configuration["required_tests"])
            if not passed:
                issues.append(f"{suite}: required named cases or JUnit totals did not match")
        except (OSError, KeyError, ET.ParseError) as exc:
            issues.append(f"{suite}: invalid JUnit: {exc}")

    audit: dict[str, int] = {}
    try:
        audit, clean = audit_counts(
            ROOT / phase0 / "dependency-audit.json", ROOT / phase0 / "installed-inventory.log"
        )
        if not clean:
            issues.append("Phase 0 regression audit is incomplete or has findings")
    except (OSError, KeyError, ValueError, TypeError) as exc:
        issues.append(f"Invalid Phase 0 regression audit evidence: {exc}")

    coverage: dict[str, float] = {}
    try:
        coverage, meets_thresholds = inspect_coverage(
            output / "coverage.xml", manifest["minimum_line_coverage"]
        )
        if not meets_thresholds:
            issues.append("Phase 1A coverage is below the required thresholds")
    except (OSError, ET.ParseError, KeyError, ValueError) as exc:
        issues.append(f"Invalid coverage evidence: {exc}")

    if before != inputs():
        issues.append("Source snapshot changed while verifying")
    passed = all(check["exit_code"] == 0 for check in checks) and not issues
    result = {
        "schema_version": manifest["schema_version"],
        "phase": manifest["phase"],
        "status": "PHASE_1A_VERIFIED" if passed else "PHASE_1A_FAILED",
        "run_id": run_id,
        "accepted_baseline": manifest["accepted_baseline"],
        "git_branch": git("branch", "--show-current").stdout.strip(),
        "git_head": git("rev-parse", "--verify", "HEAD").stdout.strip() or None,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "lock_sha256": sha256(ROOT / "uv.lock"),
        "snapshot_sha256": hashlib.sha256(json.dumps(before, sort_keys=True).encode()).hexdigest(),
        "inputs": before,
        "checks": checks,
        "tests": test_results,
        "audit": audit,
        "line_coverage": coverage,
        "issues": issues,
        "services": [],
        "migration_revision": None,
        "artifacts": {
            path.relative_to(output).as_posix(): sha256(path)
            for path in sorted(output.rglob("*"))
            if path.is_file()
        },
    }
    result_path = output / "result.json"
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"{result['status']} {result_path.relative_to(ROOT)}")
    return 0 if passed else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doctor", action="store_true")
    return doctor() if parser.parse_args().doctor else verify()


if __name__ == "__main__":
    raise SystemExit(main())
