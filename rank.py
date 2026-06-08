#!/usr/bin/env python3
"""
Redrob Hackathon — Intelligent Candidate Discovery & Ranking Challenge.
Entry point: ranks candidates from JSONL against the Senior AI Engineer JD.
Outputs top 100 as CSV.

Usage:
    python rank.py --candidates ./candidates.jsonl --out ./submission.csv
"""

import argparse
import csv
import json
import time
import sys

from src.scorer import compute_score
from src.reasoning import generate_reasoning


def load_candidates(path):
    candidates = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                candidates.append(json.loads(line))
    return candidates


def main():
    parser = argparse.ArgumentParser(description="Redrob Candidate Ranker")
    parser.add_argument("--candidates", required=True, help="Path to candidates.jsonl")
    parser.add_argument("--out", default="submission.csv", help="Output CSV path")
    args = parser.parse_args()

    t0 = time.time()

    sys.stderr.write(f"Loading candidates from {args.candidates}...\n")
    candidates = load_candidates(args.candidates)
    sys.stderr.write(f"Loaded {len(candidates)} candidates in {time.time() - t0:.1f}s\n")

    sys.stderr.write("Scoring candidates...\n")
    scored = []
    for i, c in enumerate(candidates):
        score = compute_score(c)
        scored.append((round(score, 4), c))
        if (i + 1) % 20000 == 0:
            sys.stderr.write(f"  Scored {i + 1}/{len(candidates)} in {time.time() - t0:.1f}s\n")

    scored.sort(key=lambda x: (-x[0], x[1]["candidate_id"]))
    sys.stderr.write(f"Scored {len(candidates)} candidates in {time.time() - t0:.1f}s\n")

    top100 = scored[:100]

    sys.stderr.write("Generating output...\n")
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])

        for rank, (score, candidate) in enumerate(top100, 1):
            reasoning = generate_reasoning(candidate, rank, score)
            writer.writerow([
                candidate["candidate_id"],
                rank,
                f"{score:.4f}",
                reasoning,
            ])

    elapsed = time.time() - t0
    sys.stderr.write(f"Done in {elapsed:.1f}s\n")
    sys.stderr.write(f"Output: {args.out}\n")

    for rank, (score, c) in enumerate(top100[:5], 1):
        sys.stderr.write(f"  {rank}. {c['candidate_id']} ({c['profile']['current_title']} @ "
                         f"{c['profile']['current_company']}) - {score:.4f}\n")


if __name__ == "__main__":
    main()
