"""Group Lychee failures by destination. Keep the raw report for source lines."""
import re
import sys
from collections import defaultdict
from pathlib import Path

if len(sys.argv) not in (2, 3):
    raise SystemExit("Usage: external_report.py LYCHEE_STATUS [link-report.md]")
report = Path(sys.argv[2] if len(sys.argv) == 3 else "link-report.md").read_text(encoding="utf-8")
failures = defaultdict(set)
groups = defaultdict(list)
for status, url in re.findall(r"^\* \[([^]]+)\] <(https?://[^>]+)>", report, re.M):
    failures[url].add(status)

access = {"401", "403"}
transient = {"408", "429", "500", "502", "503", "504", "ERROR", "TIMEOUT"}
for url, codes in sorted(failures.items()):
    if codes & {"404", "410"}:
        category = "Missing"
    elif codes <= access:
        category = "Access denied"
    elif codes <= transient:
        category = "Network, server or rate limit"
    elif codes <= (access | transient):
        category = "Access denied and intermittent failures"
    else:
        category = "Other errors"
    groups[category].append(f"- {', '.join(sorted(codes))} <{url}>")

print(f"## External links requiring review ({len(failures)})")
print("See link-report.md in the workflow artifacts for source files and line numbers.")
for category, rows in sorted(groups.items()):
    print(f"\n### {category} ({len(rows)})\n")
    print(*rows, sep="\n")

# Lychee returns 2 for link findings. Do not hide tool errors or report format changes.
if not report.strip() or sys.argv[1] not in ("0", "2") or (sys.argv[1] == "2" and not failures):
    raise SystemExit("Lychee failed or its report could not be read.")
if "Missing" in groups or "Other errors" in groups:
    raise SystemExit("Review the missing or invalid external URLs above.")
