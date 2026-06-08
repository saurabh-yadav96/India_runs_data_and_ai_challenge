# Redrob Intelligent Candidate Discovery & Ranking Challenge

Rank the top 100 candidates from a pool of ~100K for a **Senior AI Engineer — Founding Team** role at Redrob AI. Runs entirely on CPU within ~10 seconds with zero external dependencies.

---

## Quick Start

```bash
# Rank all candidates
python rank.py --candidates candidates.jsonl --out output/submission.csv

# Validate the output
python validate_submission.py output/submission.csv
```

**Or use the convenience script:**

```bash
# Windows
run.bat

# Linux/Mac
bash run.sh
```

---

## Project Structure

```
.
├── rank.py                         # Entry point (thin CLI wrapper)
├── requirements.txt                # No external dependencies needed
├── submission_metadata.yaml        # Hackathon submission metadata
├── run.bat                         # Windows convenience runner
├── run.sh                          # Linux/Mac convenience runner
│
├── src/
│   ├── __init__.py
│   ├── taxonomy.py                 # Skill lists, title tiers, company taxonomies
│   ├── features.py                 # Title, skills, career, experience, location, education scoring
│   ├── signals.py                  # Redrob behavioral signals scoring
│   ├── honeypot.py                 # Honeypot candidate detection
│   ├── scorer.py                   # Weighted score aggregation
│   └── reasoning.py                # Human-readable reasoning generation
│
├── tests/
│   ├── __init__.py
│   └── test_scorer.py              # Unit tests for all scoring components
│
├── output/                         # Generated submission CSV goes here
│   └── .gitkeep
│
├── data/                           # Reference pointers to candidate data
├── validate_submission.py          # Official hackathon validator
├── candidate_schema.json           # Candidate data schema
├── candidates.jsonl                # Candidate pool (~100K records)
├── sample_candidates.json          # Inspectable sample candidates
├── sample_submission.csv           # Format reference only
├── submission_metadata_template.yaml
├── job_description.docx            # Target job description
├── submission_spec.docx            # Competition rules
├── redrob_signals_doc.docx         # Behavioral signals reference
├── README.docx                     # Original hackathon README
│
├── README.md                       # This file
└── PROJECT_REPORT.md               # Full problem/solution documentation
```

---

## Scoring Architecture

| Component | Weight | Description |
|-----------|--------|-------------|
| **Title Match** | 25% | Aligns current title with "Senior AI Engineer" profile |
| **Skills** | 20% | ~200 curated AI/ML skills with anti-keyword-stuffer detection |
| **Career History** | 20% | Product company bonus, consulting-only penalty, relevant roles |
| **Behavioral** | 12% | Open-to-work, response rate, interview rate, engagement signals |
| **Experience** | 8% | Gaussian scoring centered at 5–9 years |
| **Education** | 5% | CS/AI fields, institution tier, degree level |
| **Location** | 5% | India/Pune/Noida preference, relocation willingness |

### Anti-Gaming Measures

| Trap | Mitigation |
|------|-----------|
| **Keyword stuffers** | Non-ML titles with 6+ AI skills → 70% skill score reduction |
| **Consulting-only** | Entire career at TCS/Infosys/Wipro → 50% total score penalty |
| **Honeypots** | Impossible timelines, expert-0-duration skills detected and penalized |
| **Inactive candidates** | Behavioral signals weighted at 12% — low engagement reduces score |

---

## Performance

| Metric | Value |
|--------|-------|
| **Runtime** | ~10 seconds (100K candidates) |
| **Memory** | ~800 MB peak |
| **Dependencies** | Zero — pure Python stdlib |
| **Network** | None — fully offline |
| **GPU** | Not required |

---

## Validation

```bash
python validate_submission.py output/submission.csv
# → "Submission is valid."
```

The validator checks: exact 100 rows, ranks 1–100, non-increasing scores, valid `CAND_XXXXXXX` IDs, no duplicates, tie-break rules, and UTF-8 encoding.

---

## Testing

```bash
python -m pytest tests/ -v
# or
python tests/test_scorer.py
```

---

## Constraints Reference

| Constraint | Limit |
|-----------|-------|
| Total runtime | ≤ 5 minutes |
| Memory | ≤ 16 GB RAM |
| Compute | CPU only (no GPU) |
| Network | Offline during ranking |
| Rows | Exactly 100 + header |
| Submission cap | 3 total |

---

## Documentation

See [`PROJECT_REPORT.md`](./PROJECT_REPORT.md) for the full problem analysis, solution design, trade-offs, and results.
