"""Render the requirements review table from the capability inventory."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render() -> str:
    rows = json.loads((ROOT / "capabilities.json").read_text())
    lines = [
        "# Requirements traceability",
        "",
        "Generated from capabilities.json. Sections refer to the enterprise brief. Each",
        "acceptance entry identifies required future evidence unless marked VERIFIED.",
        "Phase 0 enables zero runtime capabilities and none is deployment eligible.",
        "",
        "| ID | Requirement | Tier / phase | Brief | Dependencies | Implementation | Verification | Runtime | Deployment | Acceptance evidence |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        cells = [
            row["id"],
            row["capability"],
            f"{row['tier']} / {row['phase']}",
            row["sections"],
            ", ".join(row["dependencies"]) or "—",
            row["implementation"],
            row["verification"],
            "ENABLED" if row["enabled"] else "DISABLED",
            row["deployment"],
            row["acceptance"],
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "REQUIREMENTS_TRACEABILITY.md"
    result = render()
    if args.check:
        if path.read_text() != result:
            parser.exit(1, "Traceability differs from the capability inventory. Render it again.\n")
    else:
        path.write_text(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
