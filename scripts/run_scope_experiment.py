"""Prepare, run, and score the paired scope-only review experiment."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from run_taxonomy_experiment import (
    BASELINE,
    BATCH_SIZE,
    CATEGORIES,
    MODEL,
    MODEL_REVISION,
    SEEDS,
    SOURCE_REVISION,
    clean_text,
    digest,
    load_json,
    load_pass,
    review,
    validate_sample,
    write_json,
)


SCOPE_GUIDANCE = (
    "Identify the actual product being sold before assessing scope. "
    "Choose out_of_scope for an identifiable book or other publication, food or drink, "
    "pet-only product, or baby-only feeding or nursery accessory whose primary purpose "
    "falls outside the six categories. The subject of a book does not make the book "
    "equipment. A food or drink container can still be Home. Products used by a child "
    "or marketed with a pet, food, or sport theme can still fit a category when their "
    "primary function fits it. Use unresolved when the listing provides too little "
    "evidence to decide scope."
)
PROMPTS = {"baseline": BASELINE, "scope_only": f"{BASELINE}\n\n{SCOPE_GUIDANCE}"}
IN_SCOPE = {
    "Beauty": {"Beauty": (39, 60, 67, 73)},
    "Clothing": {"Clothing_Shoes_and_Jewelry": (8, 17), "Sports_and_Outdoors": (11,)},
    "Electronics": {"Electronics": (1, 21, 45)},
    "Home": {"Baby_Products": (5,), "Grocery_and_Gourmet_Food": (8,), "Home_and_Kitchen": (20,)},
    "Shoes": {"Clothing_Shoes_and_Jewelry": (18, 27)},
    "Sports": {"Sports_and_Outdoors": (4,)},
}
OUT_OF_SCOPE = {
    "Books": (11, 22, 27, 78),
    "Grocery_and_Gourmet_Food": (9, 10, 11, 12),
    "Pet_Supplies": (2, 6, 8, 14),
    "Baby_Products": (1, 3, 4, 27),
}
GROUP_SIZE = 16


@dataclass(frozen=True)
class ScopeProtocol:
    name: str
    in_scope: dict[str, dict[str, tuple[int, ...]]]
    out_of_scope: dict[str, tuple[int, ...]]
    prompts: dict[str, str]
    group_size: int
    prior_packets: tuple[Path, ...]


ORIGINAL = ScopeProtocol(
    "uamas-scope-v1", IN_SCOPE, OUT_OF_SCOPE, PROMPTS, GROUP_SIZE,
    (Path("artifacts/taxonomy-rubric-v1"),),
)


def prepare(
    source_dir: Path, output: Path, split_dir: Path, prior: Path | list[Path],
    *, protocol: ScopeProtocol = ORIGINAL,
) -> None:
    groups = {**protocol.in_scope, "out_of_scope": protocol.out_of_scope}
    sources: dict[str, list[str]] = {}
    items = []
    for expected, selections in groups.items():
        for source, lines in selections.items():
            if source not in sources:
                path = source_dir / f"uamas-rubric-meta-{source}.jsonl"
                sources[source] = path.read_text(encoding="utf-8", errors="ignore").splitlines()
            for line in lines:
                raw = json.loads(sources[source][line - 1])
                title = clean_text(raw["title"])
                description = clean_text(" ".join((raw.get("description") or []) + (raw.get("features") or [])))
                if not title or not description:
                    raise ValueError(f"Missing listing text: {source}:{line}")
                source_id = raw["parent_asin"]
                items.append({
                    "id": hashlib.sha256(f"{protocol.name}:{source_id}".encode()).hexdigest()[:12],
                    "title": title,
                    "description": description[:1400],
                    "source_id": source_id,
                    "source": "All_Beauty" if source == "Beauty" else source,
                    "source_line": line,
                    "expected": expected,
                })
    if (
        len(items) != 2 * protocol.group_size
        or sum(i["expected"] == "out_of_scope" for i in items) != protocol.group_size
    ):
        raise ValueError(f"Sample must contain {protocol.group_size} items per scope group")
    splits = [split_dir / f"{name}.json" for name in ("train", "calibration", "test", "feedback_pool")]
    previous_rows = []
    prior_hashes = []
    for path in [prior] if isinstance(prior, Path) else prior:
        previous = load_json(path / "manifest.json")
        if previous["blind_sha256"] != digest(path / "blind.json"):
            raise ValueError(f"Prior experiment packet does not match its manifest: {path}")
        prior_hashes.append(previous["blind_sha256"])
        previous_ids = {row["id"]: row["source_id"] for row in previous["items"]}
        previous_rows.extend(
            {**row, "ean": previous_ids[row["id"]]}
            for row in load_json(path / "blind.json")["items"]
        )
    validate_sample(items, previous_rows + [row for path in splits for row in load_json(path)])
    items.sort(key=lambda item: item["id"])
    write_json(output / "blind.json", {
        "prompts": protocol.prompts,
        "items": [{key: item[key] for key in ("id", "title", "description")} for item in items],
    })
    write_json(output / "manifest.json", {
        "blind_sha256": digest(output / "blind.json"),
        **({"prior_blind_sha256": prior_hashes[0]} if isinstance(prior, Path)
           else {"prior_blind_sha256s": prior_hashes}),
        "source_dataset": "McAuley-Lab/Amazon-Reviews-2023",
        "source_revision": SOURCE_REVISION,
        "split_sha256": {path.name: digest(path) for path in splits},
        "decoding": {"model": MODEL, "revision": MODEL_REVISION, "seeds": SEEDS,
                     "temperature": 0.4, "top_p": 0.9, "batch_size": BATCH_SIZE},
        "criteria": {
            "forced_out_of_scope_classifications": "strictly fewer per pass",
            "in_scope_false_exclusions": "no increase per pass",
            "unresolved": "no increase per pass within either scope group",
        },
        "items": [{key: value for key, value in item.items() if key != "description"} for item in items],
    })


def score(packet_dir: Path, decision_dir: Path, *, protocol: ScopeProtocol = ORIGINAL) -> dict:
    manifest = load_json(packet_dir / "manifest.json")
    blind_hash = digest(packet_dir / "blind.json")
    if blind_hash != manifest["blind_sha256"]:
        raise ValueError("Blind packet differs from the frozen manifest")
    packet = load_json(packet_dir / "blind.json")
    items = manifest["items"]
    expected_ids = {item["id"] for item in items}
    if (
        packet["prompts"] != protocol.prompts or len(items) != 2 * protocol.group_size
        or len(expected_ids) != len(items) or {i["id"] for i in packet["items"]} != expected_ids
        or sum(i["expected"] == "out_of_scope" for i in items) != protocol.group_size
        or any(i["expected"] not in (*CATEGORIES, "out_of_scope") for i in items)
    ):
        raise ValueError("Unexpected scope experiment sample or prompts")

    passes = {
        condition: [
            load_pass(decision_dir, condition, number, blind_hash, expected_ids)
            for number in range(1, len(SEEDS) + 1)
        ]
        for condition in protocol.prompts
    }
    counts = {}
    for condition, reviews in passes.items():
        counts[condition] = []
        for decisions in reviews:
            metrics = {
                "forced_classifications": 0,
                "false_exclusions": 0,
                "unresolved_out_of_scope": 0,
                "unresolved_in_scope": 0,
                "correct_in_scope_category": 0,
                "format_retries": 0,
            }
            for item in items:
                decision = decisions[item["id"]]
                outcome = decision["outcome"]
                expected = item["expected"]
                if expected == "out_of_scope":
                    metrics["forced_classifications"] += outcome in CATEGORIES
                    metrics["unresolved_out_of_scope"] += outcome == "unresolved"
                else:
                    metrics["false_exclusions"] += outcome == "out_of_scope"
                    metrics["unresolved_in_scope"] += outcome == "unresolved"
                    metrics["correct_in_scope_category"] += outcome == expected
                metrics["format_retries"] += decision["attempts"] - 1
            counts[condition].append(metrics)

    control, treatment = protocol.prompts
    comparisons = list(zip(counts[control], counts[treatment], strict=True))
    checks = {
        "fewer_forced_classifications": all(new["forced_classifications"] < old["forced_classifications"] for old, new in comparisons),
        "no_increase_in_false_exclusions": all(new["false_exclusions"] <= old["false_exclusions"] for old, new in comparisons),
        "no_increase_in_unresolved": all(
            new[key] <= old[key]
            for old, new in comparisons
            for key in ("unresolved_in_scope", "unresolved_out_of_scope")
        ),
    }
    return {
        "blind_sha256": blind_hash,
        "decision_count": len(expected_ids) * len(protocol.prompts) * len(SEEDS),
        "conditions": counts,
        "checks": checks,
        "advance": all(checks.values()),
        "items": [
            {**item, **{condition: [rows[item["id"]] for rows in reviews] for condition, reviews in passes.items()}}
            for item in items
        ],
    }


def main(protocol: ScopeProtocol = ORIGINAL) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare")
    prep.add_argument("source_dir", type=Path)
    prep.add_argument("output", type=Path)
    prep.add_argument("--split-dir", type=Path, default=Path("data/processed"))
    prep.add_argument("--prior", type=Path, action="append")
    run = commands.add_parser("review")
    run.add_argument("blind", type=Path)
    run.add_argument("output", type=Path)
    run.add_argument("--project", type=Path, default=Path.cwd())
    evaluate = commands.add_parser("score")
    evaluate.add_argument("packet_dir", type=Path)
    evaluate.add_argument("decision_dir", type=Path)
    evaluate.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        priors = args.prior or list(protocol.prior_packets)
        prepare(args.source_dir, args.output, args.split_dir,
                priors[0] if protocol == ORIGINAL and len(priors) == 1 else priors,
                protocol=protocol)
    elif args.command == "review":
        review(
            args.blind, args.output, args.project, prompts=protocol.prompts,
            sample_size=2 * protocol.group_size, remind_schema_on_retry=True,
        )
    else:
        write_json(args.output, score(args.packet_dir, args.decision_dir, protocol=protocol))


if __name__ == "__main__":
    main()
