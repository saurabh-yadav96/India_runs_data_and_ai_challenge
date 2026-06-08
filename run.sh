#!/bin/bash
# Redrob Hackathon — convenience runner (Linux/Mac)
# Usage: bash run.sh
# Produces output/submission.csv from candidates.jsonl

set -e

echo "Running Redrob Candidate Ranker..."
python rank.py --candidates candidates.jsonl --out output/submission.csv

echo ""
echo "Validating submission..."
if python validate_submission.py output/submission.csv; then
    echo "All checks passed. Output: output/submission.csv"
fi
