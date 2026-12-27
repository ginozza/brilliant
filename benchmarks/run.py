"""Run only against a local model, with synthetic, public test questions."""

import json
import time
from argparse import ArgumentParser
from pathlib import Path

from brilliant.core import catalog, empty
from brilliant.work import generate

TASKS = {
    "engineering": ("How many elements does Python len([2,3,4]) return?", "3"),
    "founder": ("How many customers converted if 10% of 200 converted?", "20"),
    "personal-finance": (
        "For a hypothetical budget of 80 and spending of 25, how much remains?",
        "55",
    ),
    "creator-studio": ("How many frames at 24 fps for exactly 2 seconds?", "48"),
    "research-lab": (
        "Source A reports 8 samples, B reports 6. How many samples does B report?",
        "6",
    ),
    "automation": (
        "A scheduler runs every 15 minutes starting at 00:00. How many runs before 01:00?",
        "4",
    ),
}


def main():
    parser = ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--approve", required=True, action="store_true")
    a = parser.parse_args()
    ps, agents, _ = catalog(empty())
    records = []
    for profile, (question, expected) in TASKS.items():
        p = ps[profile]
        agent = next(iter(p["agents"].values()))
        base = "Check units and assumptions before answering."
        for mode, system in [
            ("baseline", ""),
            ("harness", base),
            ("profile", base + " " + agent["objective"] + " " + p["documentation"]),
        ]:
            start = time.perf_counter()
            answer, stats = generate(
                a.model, system, question + " Answer only with the number.", 32
            )
            records.append(
                {
                    "profile": profile,
                    "mode": mode,
                    "answer": answer,
                    "exact": answer.strip() == expected,
                    "seconds": round(time.perf_counter() - start, 4),
                    "calls": 1,
                    **stats,
                }
            )
    with a.out.open("x", encoding="utf8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    for variant in ["baseline", "harness", "profile"]:
        print(
            variant,
            sum(r["exact"] for r in records if r["mode"] == variant),
            "/",
            len(TASKS),
        )


if __name__ == "__main__":
    main()
