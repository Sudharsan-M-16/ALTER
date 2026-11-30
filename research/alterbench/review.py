"""Human review of frozen scenario labels. Does not read model outputs or call providers."""

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def review(directory: Path, reviewer: str, output: Path):
    payload = (directory / "scenarios.jsonl").read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != json.loads((directory / "manifest.json").read_text())["sha256"]:
        raise ValueError("dataset differs from its frozen manifest")
    state = {
        "dataset_sha256": digest,
        "reviewer": reviewer,
        "decisions": {},
        "labels_approved": False,
    }
    if output.exists():
        state = json.loads(output.read_text())
        if (state["dataset_sha256"], state["reviewer"]) != (digest, reviewer):
            raise ValueError("review belongs to a different reviewer or dataset")
    scenarios = [json.loads(line) for line in payload.splitlines()]

    def save():
        tmp = output.with_suffix(output.suffix + ".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n")
        tmp.replace(output)

    for entry in scenarios:
        if entry["id"] in state["decisions"]:
            continue
        print("\n" + entry["id"], entry["family"])
        print(json.dumps(entry["case"], indent=2))
        input(
            "Independently determine the expected outcome and evidence. Press Enter to compare. "
        )
        print("Proposed label", json.dumps(entry["expected"]))
        response = input("Type agree, disagree, or pause: ").strip().lower()
        if response == "pause":
            save()
            return
        if response not in {"agree", "disagree"}:
            raise ValueError(
                "unrecognized review decision; earlier responses are saved"
            )
        note = input("Reason or correction: ").strip() if response == "disagree" else ""
        state["decisions"][entry["id"]] = {"decision": response, "note": note}
        save()
    state["labels_approved"] = all(
        state["decisions"][entry["id"]]["decision"] == "agree" for entry in scenarios
    )
    save()
    print(
        "Label review complete.",
        "Approved."
        if state["labels_approved"]
        else "Resolve disagreements before final scoring.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reviewer", required=True, help="initials or pseudonym")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    review(HERE, args.reviewer, args.out)
