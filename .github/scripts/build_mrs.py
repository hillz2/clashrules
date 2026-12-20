#!/usr/bin/env python3
"""Build mihomo MRS rule-provider files from readable rule_provider/*.txt sources.

For each rule_provider/<name>.txt (one rule per line, optional # comments):
  - DOMAIN / DOMAIN-SUFFIX rules -> rule_provider/<name>.mrs
    (use with behavior: domain, format: mrs)
  - IP-CIDR / IP-CIDR6 rules -> rule_provider/<name>_ipcidr.mrs
    (use with behavior: ipcidr, format: mrs)
  - Remaining rules (e.g. DOMAIN-KEYWORD, DST-PORT) ->
    rule_provider_classical/<name>.txt
    (use with behavior: classical, format: text)

Stale generated files are removed. Source files are never modified.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULE_DIR = ROOT / "rule_provider"
CLASSICAL_DIR = ROOT / "rule_provider_classical"


def convert(mihomo: Path, behavior: str, lines: list[str], target: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "input.txt"
        source.write_text("\n".join(lines) + "\n", encoding="utf-8")
        subprocess.run(
            [str(mihomo), "convert-ruleset", behavior, "text", str(source), str(target)],
            check=True,
        )
    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError(f"converter produced an empty file: {target}")


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} /path/to/mihomo", file=sys.stderr)
        return 2

    mihomo = Path(sys.argv[1]).resolve()
    if not mihomo.is_file():
        print(f"mihomo binary not found: {mihomo}", file=sys.stderr)
        return 2

    RULE_DIR.mkdir(parents=True, exist_ok=True)
    CLASSICAL_DIR.mkdir(parents=True, exist_ok=True)

    expected_mrs: set[Path] = set()
    expected_classical: set[Path] = set()

    sources = sorted(RULE_DIR.glob("*.txt"))
    if not sources:
        print("No rule_provider/*.txt source files found", file=sys.stderr)
        return 1

    for source in sources:
        base = source.stem
        domains: list[str] = []
        cidrs: list[str] = []
        classical: list[str] = []

        for lineno, raw in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            if "," not in line:
                raise ValueError(f"{source}:{lineno}: expected TYPE,value rule: {raw}")
            rule_type, value = line.split(",", 1)
            rule_type = rule_type.strip().upper()
            value = value.strip()
            if not value:
                raise ValueError(f"{source}:{lineno}: empty rule value: {raw}")

            if rule_type == "DOMAIN-SUFFIX":
                domains.append("+." + value)
            elif rule_type == "DOMAIN":
                domains.append(value)
            elif rule_type in ("IP-CIDR", "IP-CIDR6"):
                cidr = value.split(",", 1)[0].strip()
                if not cidr:
                    raise ValueError(f"{source}:{lineno}: empty CIDR: {raw}")
                cidrs.append(cidr)
            else:
                classical.append(f"{rule_type},{value}")

        if domains:
            target = RULE_DIR / f"{base}.mrs"
            unique_domains = sorted(set(domains))
            convert(mihomo, "domain", unique_domains, target)
            expected_mrs.add(target)
            print(f"{target.relative_to(ROOT)}: {len(unique_domains)} domain rules")
        else:
            stale = RULE_DIR / f"{base}.mrs"
            if stale.exists():
                stale.unlink()

        if cidrs:
            target = RULE_DIR / f"{base}_ipcidr.mrs"
            unique_cidrs = sorted(set(cidrs))
            convert(mihomo, "ipcidr", unique_cidrs, target)
            expected_mrs.add(target)
            print(f"{target.relative_to(ROOT)}: {len(unique_cidrs)} CIDR rules")
        else:
            stale = RULE_DIR / f"{base}_ipcidr.mrs"
            if stale.exists():
                stale.unlink()

        if classical:
            target = CLASSICAL_DIR / f"{base}.txt"
            target.write_text(
                f"# Generated from rule_provider/{source.name}; edit the source file instead.\n"
                + "\n".join(classical)
                + "\n",
                encoding="utf-8",
            )
            expected_classical.add(target)
            print(f"{target.relative_to(ROOT)}: {len(classical)} classical rules")
        else:
            stale = CLASSICAL_DIR / f"{base}.txt"
            if stale.exists():
                stale.unlink()

    for path in sorted(RULE_DIR.glob("*.mrs")):
        if path not in expected_mrs:
            path.unlink()
            print(f"removed stale {path.relative_to(ROOT)}")
    for path in sorted(CLASSICAL_DIR.glob("*.txt")):
        if path not in expected_classical:
            path.unlink()
            print(f"removed stale {path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
