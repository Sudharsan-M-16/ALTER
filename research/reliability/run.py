"""Run the 100 offline engineering cases and retain per-case observations."""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
DATASET = Path(__file__).with_name("scenarios-v1.jsonl")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("choose a new output path")
    dataset = DATASET.read_bytes()
    cases = [json.loads(line) for line in dataset.splitlines()]
    with TemporaryDirectory() as tmp:
        junit = Path(tmp) / "results.xml"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "tests/test_reliability_benchmark.py",
                "-o",
                "junit_family=xunit1",
                "--junitxml",
                str(junit),
            ],
            cwd=ROOT,
            check=False,
        )
        observations = {}
        if junit.exists():
            for node in ElementTree.parse(junit).iter("testcase"):
                case_id = node.attrib["name"].split("[", 1)[-1].rstrip("]")
                prop = node.find("./properties/property[@name='measurements']")
                metrics = json.loads(prop.attrib["value"]) if prop is not None else {}
                observations[case_id] = {
                    **metrics,
                    "passed": all(
                        node.find(tag) is None
                        for tag in ("failure", "error", "skipped")
                    ),
                    "test_seconds": float(node.attrib["time"]),
                    "failure_category": next(
                        (
                            tag
                            for tag in ("failure", "error", "skipped")
                            if node.find(tag) is not None
                        ),
                        None,
                    ),
                }
    rows = [
        {
            "id": case["id"],
            "family": case["family"],
            **observations.get(
                case["id"], {"passed": False, "failure_category": "missing"}
            ),
        }
        for case in cases
    ]
    code = hashlib.sha256()
    for path in sorted(
        [
            *(ROOT / "src/alter").rglob("*.py"),
            ROOT / "tests/test_reliability_benchmark.py",
        ]
    ):
        code.update(
            path.relative_to(ROOT).as_posix().encode() + b"\0" + path.read_bytes()
        )
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(
            {
                "dataset_sha256": hashlib.sha256(dataset).hexdigest(),
                "implementation_sha256": code.hexdigest(),
                "python": platform.python_version(),
                "platform": platform.system(),
                "scope": "offline engineering development; model and source responses simulated",
                "human_time": None,
                "case_counts": Counter(row["family"] for row in rows),
                "runs": rows,
            },
            output,
            indent=2,
        )
        output.write("\n")
    passed = sum(row["passed"] for row in rows)
    print(f"{passed}/{len(rows)} engineering scenarios passed")
    return result.returncode or (0 if passed == len(rows) else 1)


if __name__ == "__main__":
    raise SystemExit(main())
