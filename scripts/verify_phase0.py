"""Run the Phase 0 gate and preserve the resulting evidence."""

import hashlib
import json
import platform
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = Path("verification/phase_0")
MANIFEST = Path("verification/phase_0.json")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*argv: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *argv], cwd=ROOT, capture_output=True, text=True, check=False)


def source_snapshot() -> dict[str, str]:
    files = git("ls-files", "--cached", "--others", "--exclude-standard", "-z")
    files.check_returncode()
    return {
        name: sha256(ROOT / name)
        for name in sorted(set(files.stdout.rstrip("\0").split("\0")))
        if name and not Path(name).is_relative_to(EVIDENCE) and (ROOT / name).is_file()
    }


def test_counts(path: Path, required: set[str]) -> tuple[dict[str, int], bool]:
    counts = dict(passed=0, failed=0, errors=0, skipped=0)
    if not path.is_file():
        return counts, False
    tree = ET.parse(path)
    suites = tree.findall("./testsuite")
    cases = tree.findall(".//testcase")
    passing = set()
    for case in cases:
        if case.find("error") is not None:
            counts["errors"] += 1
        elif case.find("failure") is not None:
            counts["failed"] += 1
        elif case.find("skipped") is not None:
            counts["skipped"] += 1
        else:
            counts["passed"] += 1
            passing.add(case.attrib["name"])
    if len(suites) != 1:
        return counts, False
    expected_totals = {
        "tests": len(cases),
        "errors": counts["errors"],
        "failures": counts["failed"],
        "skipped": counts["skipped"],
    }
    totals_match = all(
        suites[0].attrib.get(key) == str(value) for key, value in expected_totals.items()
    )
    success = (
        totals_match and len(cases) == len(required) == counts["passed"] and passing == required
    )
    return counts, success


def audit_counts(report: Path, inventory: Path) -> tuple[dict[str, int], bool]:
    dependencies = json.loads(report.read_text())["dependencies"]
    installed = json.loads(inventory.read_text())
    counts = {
        "installed": len(installed),
        "checked": sum("skip_reason" not in item for item in dependencies),
        "skipped": sum("skip_reason" in item for item in dependencies),
        "findings": sum(len(item["vulns"]) for item in dependencies if "skip_reason" not in item),
    }
    installed_versions = {
        (re.sub(r"[-_.]+", "-", item["name"]).lower(), item["version"]) for item in installed
    }
    reported_versions = {
        (re.sub(r"[-_.]+", "-", item["name"]).lower(), item["version"])
        for item in dependencies
        if "skip_reason" not in item
    }
    complete = (
        len(installed) == len(installed_versions) == counts["checked"] == len(reported_versions)
        and reported_versions == installed_versions
    )
    return counts, complete and counts["checked"] > 0 and not (
        counts["skipped"] or counts["findings"]
    )


def main() -> int:
    manifest = json.loads((ROOT / MANIFEST).read_text())
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")
    artifact_dir = EVIDENCE / stamp
    output = ROOT / artifact_dir
    output.mkdir(parents=True)
    before = source_snapshot()
    checks = []
    for check in manifest["commands"]:
        argv = [arg.replace("{artifact_dir}", artifact_dir.as_posix()) for arg in check["argv"]]
        log = output / f"{check['id']}.log"
        try:
            with log.open("w") as stream:
                code = subprocess.run(
                    argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, check=False
                ).returncode
        except OSError as exc:
            log.write_text(f"{exc}\n")
            code = 127
        checks.append({"id": check["id"], "argv": argv, "exit_code": code, "log": log.name})
        print(f"{check['id']}: {code}", flush=True)

    issues = []
    try:
        counts, tests_ok = test_counts(output / "junit.xml", set(manifest["required_tests"]))
    except (ET.ParseError, KeyError) as exc:
        counts, tests_ok = {}, False
        issues.append(f"Invalid JUnit: {exc}")
    try:
        advisory_counts, audit_ok = audit_counts(
            output / "dependency-audit.json", output / "installed-inventory.log"
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        advisory_counts, audit_ok = {}, False
        issues.append(f"Missing or invalid advisory report: {exc}")
    if not tests_ok:
        issues.append("Required named planning cases did not all pass")
    if not audit_ok:
        issues.append("Advisory evidence is incomplete or has unresolved findings")
    if before != source_snapshot():
        issues.append("Source snapshot changed during verification")
    passed = all(check["exit_code"] == 0 for check in checks) and not issues
    result = {
        "schema_version": manifest["schema_version"],
        "phase": 0,
        "run_id": stamp,
        "status": "PHASE_0_VERIFIED" if passed else "PHASE_0_FAILED",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "git_branch": git("branch", "--show-current").stdout.strip(),
        "git_head": git("rev-parse", "--verify", "HEAD").stdout.strip() or None,
        "git_worktree_status": git(
            "status", "--short", "--untracked-files=all"
        ).stdout.splitlines(),
        "lock_sha256": sha256(ROOT / "uv.lock"),
        "snapshot_sha256": hashlib.sha256(json.dumps(before, sort_keys=True).encode()).hexdigest(),
        "inputs": before,
        "checks": checks,
        "issues": issues,
        "tests": counts,
        "audit": advisory_counts,
        "services": [],
        "migration_revision": None,
        "artifacts": {path.name: sha256(path) for path in sorted(output.iterdir())},
    }
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"{result['status']} {artifact_dir / 'result.json'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
