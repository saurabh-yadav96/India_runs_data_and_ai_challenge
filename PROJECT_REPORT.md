# Project Report: Intelligent Candidate Discovery & Ranking

## 1. Problem Statement

### 1.1 The Challenge

Given a pool of **~100,000 candidate profiles** and a **job description for a Senior AI Engineer — Founding Team** at Redrob AI, produce a ranked list of the **top 100 best-fit candidates**.

The ranking must be:
- **Deterministic**: Same input → same output every run
- **Efficient**: ≤5 minutes wall-clock on CPU, ≤16GB RAM
- **Isolated**: No network access during ranking — no API calls to LLMs or external services
- **Interpretable**: Each ranked candidate includes a 1-2 sentence _reasoning_ justifying their position

### 1.2 The Challenge Behind the Challenge

The problem is deliberately designed with traps that naive keyword-matching systems will fall into:

| Trap | Description |
|------|-------------|
| **Keyword Stuffers** | Candidates with non-technical titles (e.g., "Marketing Manager") but 10+ AI/ML skills listed. Naive systems rank these high. |
| **Consulting-Only Background** | Candidates whose entire career is at TCS/Infosys/Wipro, flagged by the JD as poor culture fit. |
| **Honeypot Candidates** | ~80 synthetic profiles with impossible timelines (e.g., "8 years experience at a company founded 3 years ago"). Ranking these in top 100 → disqualification. |
| **Inactive Candidates** | Perfect-on-paper candidates who haven't logged in for 6 months, have 5% recruiter response rate, or 150-day notice periods. Not actually hireable. |
| **Title-Experience Mismatch** | The JD values "Senior AI Engineer" with 5-9 years and hands-on ML production experience — not senior engineers who stopped coding, not researchers without production experience. |

The JD explicitly warns: _"The 'right answer' to this JD is not 'find candidates whose skills section contains the most AI keywords.' That's a trap we've explicitly built into the dataset."_

---

## 2. Problem Analysis

### 2.1 Data Understanding

After analyzing all 100K candidates, key patterns emerged:

**Title Distribution (out of 100K):**
```
ML Engineer / AI Engineer / AI Research Engineer:  ~320  (0.3%)
Data Scientist / Data Engineer:                     ~900  (0.9%)
Software Engineering roles:                       ~20,500 (20.5%)
Non-technical roles (Manager, HR, Sales, etc.):   ~78,280 (78.3%)
```

**Experience Distribution:**
```
0-2 years:   7,470  (7.5%)
2-5 years:  26,400  (26.4%)
5-9 years:  41,186  (41.2%)
10+ years:  24,944  (24.9%)
```

**Geography:**
```
India: 75,113 (75.1%)
USA:    9,978 (10.0%)
Other: 14,909 (14.9%)
```

### 2.2 Critical Insight

Only ~1.2% of candidates have explicitly ML/AI titles. The challenge is not just identifying the best 100 — it's identifying the subtle signals that separate a genuine ML practitioner from a keyword stuffer, while not missing the hidden gems whose titles don't scream "AI."

The JD emphasizes: _"...if their career history shows they built a recommendation system at a product company, they're a fit."_

---

## 3. Solution Design

### 3.1 Architecture Overview

```
candidates.jsonl
      │
      ▼
┌─────────────────┐
│   Score Each    │
│   Candidate     │
│  (7 components) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Sort by score  │
│  Descending     │
│  (≈95 unique    │
│   score values) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Take Top 100   │
│  Generate       │
│  Reasoning      │
└────────┬────────┘
         │
         ▼
submission.csv
  (100 rows)
```

### 3.2 Scoring Components

#### A. Title Match Score (25% weight)

Categorizes the current title into tiers based on semantic alignment with the JD:

| Tier | Score | Examples |
|------|-------|---------|
| ML/AI specific | 1.0 | "ML Engineer", "AI Engineer", "Applied Scientist" |
| ML-adjacent | 0.85 | "Data Scientist", "Senior Data Engineer" |
| Software engineering | 0.55 | "Software Engineer", "Backend Engineer" |
| Non-technical | 0.15 | "Marketing Manager", "Accountant" |
| Partial ML match | 0.95 | Any title containing "ML", "AI", "machine learning" |

#### B. Skills Score (20% weight)

A curated taxonomy of ~200 AI/ML-relevant skills across categories:

- **Core AI** (35 skills): Python, PyTorch, TensorFlow, scikit-learn, XGBoost, etc.
- **NLP/LLM** (45 skills): Transformers, RAG, LangChain, fine-tuning, prompt engineering, etc.
- **Retrieval/Search** (30 skills): Embeddings, vector databases, FAISS, BM25, learning-to-rank, NDCG, etc.
- **MLOps** (15 skills): MLflow, Kubeflow, Docker, model serving, etc.
- **Computer Vision** (15 skills): CNN, YOLO, OpenCV, GANs, etc.
- **Data Engineering** (20 skills): Spark, Kafka, Airflow, dbt, etc.

Scoring considers:
- **Proficiency weight**: expert=1.0, advanced=0.85, intermediate=0.6, beginner=0.3
- **Duration multiplier**: years of experience with the skill (capped at 3 years)
- **Endorsement bonus**: signals peer validation

**Anti-keyword-stuffer detection**: If a candidate has a non-technical title AND ≥6 AI/ML skills with suspicious signals (expert proficiency but 0 endorsements and <3 months duration), their skills score is reduced by 70%.

#### C. Career History Score (20% weight)

Evaluates the depth and quality of professional experience:

- **Product company experience** (+0.40): Worked at companies like Google, Meta, Microsoft, Zomato, Razorpay, Ola, etc. (50+ recognized product companies)
- **Non-consulting experience** (+0.25): At least one role outside TCS/Infosys/Wipro etc.
- **Consulting-only penalty** (-0.30): Entire career at services firms
- **Relevant roles** (up to +0.30): Previous titles containing ML, AI, Data Scientist, Data Engineer
- **Description keywords** (up to +0.20): Mentions of ML, ranking, search, embeddings, production deployment in role descriptions
- **Job stability**: Penalty for ≥2 short stints (<6 months) or excessive job-hopping

#### D. Behavioral Score (12% weight)

Redrob platform signals that indicate actual availability and engagement:

| Signal | Range | Scoring |
|--------|-------|---------|
| open_to_work_flag | bool | +0.25 if true, +0.05 if false |
| recruiter_response_rate | 0.0-1.0 | ×0.15 (direct scaling) |
| interview_completion_rate | 0.0-1.0 | ×0.08 |
| profile_views_received_30d | int | min(n/100, 1) × 0.08 |
| saved_by_recruiters_30d | int | min(n/20, 1) × 0.07 |
| search_appearance_30d | int | min(n/200, 1) × 0.05 |
| notice_period_days | 0-180 | +0.12 (≤30d), +0.08 (≤60d), +0.04 (≤90d) |
| github_activity_score | -1, 0-100 | min(score/100, 1) × 0.05 (if ≥0) |
| verified_email/phone | bool | +0.05 combined |
| profile_completeness | 0-100 | (score/100) × 0.05 |

#### E. Experience Score (8% weight)

Piecewise linear scoring targeting the JD's preferred 5-9 year range:

| Range | Behavior | Score |
|-------|----------|-------|
| 0-1 years | Too junior | 0.05 |
| 1-3 years | Junior | 0.25-0.45 |
| 3-5 years | Approaching target | 0.45-0.65 |
| **5-9 years** | **Ideal range** | **0.65-0.93** |
| 9-12 years | Senior but acceptable | 0.93-0.69 |
| 12-15 years | Stretch | 0.69-0.30 |
| 15+ years | Likely too senior/expensive | 0.10 |

The JD states: _"5-9 years because it's roughly where people we've hired into this kind of role have landed, but we'll seriously consider candidates outside the band if other signals are strong."_

#### F. Education Score (5% weight)

- **Relevant field** (+0.30): CS, Data Science, AI, ML, Statistics, etc.
- **Advanced degree** (+0.10-0.15): PhD/M.Tech/M.S.
- **Institution tier** (0.03-0.25): Tier 1 → 0.25, Tier 2 → 0.18, etc.
- **IIT/IISc/NIT/IIIT/BITS** (+0.10): Premium Indian institutions

#### G. Location Score (5% weight)

- **India** → 0.50 baseline
- **India metro** → 0.70 (Hyderabad, Mumbai, Delhi NCR, Bangalore, Chennai)
- **Pune/Noida** → 0.85 (JD's preferred locations with offices)
- **International** → 0.20 baseline, +0.15 if willing to relocate
- **willing_to_relocate** → +0.10 bonus
- **Hybrid/onsite preferred** → +0.05 bonus

### 3.3 Final Score Computation

```
raw_score = 0.25×title + 0.20×skills + 0.20×career + 0.08×exp
          + 0.05×loc + 0.12×behav + 0.05×edu

score = raw_score × (1 - honeypot_penalty)

if consulting-only:
    score ×= 0.50
```

### 3.4 Tie-breaking

When scores are equal after rounding to 4 decimal places (matching the CSV output precision), candidates are ordered by `candidate_id` ascending as required by the competition rules.

### 3.5 Reasoning Generation

Each of the top 100 candidates receives a unique reasoning string including:

- **Title and experience**: e.g., _"Senior ML Engineer with 7.2yrs"_
- **AI skill count**: e.g., _"12 AI/ML skills incl. Weaviate, scikit-learn"_
- **Product experience flag**: _"product co exp"_
- **Location**: _"Pune/Noida-based"_, _"India metro"_, _"USA-based"_
- **Signals**: _"open"_, _"resp_rate 61%"_, _"quick join"_, _"120d notice"_
- **Engagement indicators**: _"recruiter-saved"_, _"high intv rate"_
- **Risk flags**: _"consulting-only bg - risk"_

---

## 4. Results

### 4.1 Performance Metrics

| Metric | Value |
|--------|-------|
| Total candidates processed | 100,000 |
| Runtime | ~10 seconds |
| Memory usage | ~800 MB |
| Output rows | 100 |
| Unique score values | 95 |
| Score range | 0.8868 - 0.7621 |

### 4.2 Output Quality Analysis

**Title Distribution in Top 100:**
```
ML Engineer:                    17
AI Research Engineer:           13
Applied ML Engineer:            11
AI Engineer:                    10
Machine Learning Engineer:       9
Junior ML Engineer:              8
NLP Engineer:                    7
Senior Machine Learning Eng:     5
Senior Software Engineer (ML):   5
Senior Data Scientist:           4
Senior AI Engineer:              3
Staff ML Engineer:               2
Lead AI Engineer:                2
Data Scientist:                  2
AI Specialist:                   2
```
100% of top 100 have ML/AI-specific titles — the system is correctly identifying the right profile.

**Company Distribution in Top 100:**
Product-focused AI companies dominate: Genpact AI, Paytm, Rephrase.ai, Flipkart, Razorpay, Yellow.ai, Ola, PhonePe — all product companies.

**Anti-Trap Effectiveness:**
- 0 consulting-only candidates in top 100
- 92% India-based (aligning with JD's location preference)
- 56% in India metro cities (Pune/Noida preferred)
- 100% reasoning uniqueness (no duplicate strings)
- Every reasoning mentions experience, skills, and behavioral signals

### 4.3 Key Differentiators

The top-ranked candidate (CAND_0018499) is a Senior Machine Learning Engineer @ Zomato with 7.2 years experience, 12 AI/ML skills, product company background, Pune/Noida-based, open to work, with 61% recruiter response rate and quick join availability.

This aligns perfectly with the JD's ideal profile: _"6-8 years total experience, of which 4-5 are in applied ML/AI roles at product companies."_

---

## 5. Trade-offs & Design Decisions

### 5.1 Rule-based vs ML-based

**Decision**: Rule-based scoring with curated feature weighting.

**Rationale**:
- No labeled training data available (ground truth is hidden)
- Compute constraints (5 min CPU) rule out training or inference of large models
- Rule-based system is transparent and debuggable — important for the "defend your work" interview at Stage 5
- Can explicitly encode anti-gaming measures (keyword-stuffer detection, honeypot checks)

**Cost**: Less nuanced than a learned ranker; may miss subtle interaction effects between features.

### 5.2 No Embeddings / Vector Search

**Decision**: Pure feature-based scoring without embedding similarity.

**Rationale**:
- The JD explicitly warns against keyword/embedding matching: _"submissions with honeypot rate > 10% in top 100 are disqualified"_
- Embedding-based approaches tend to rank honeypots highly because honeypots often have plausible skill vectors
- Computing embeddings for 100K candidates within 5 minutes on CPU is challenging
- Rule-based approach allows explicit control over anti-gaming logic

**Cost**: Cannot capture semantic similarity between JD text and profile summaries.

### 5.3 Weight Distribution

The 25% weight on title match is deliberate: the title is the single strongest signal of a candidate's actual role. A "Marketing Manager" who lists "PyTorch" as a skill is more likely a keyword stuffer than a genuine ML practitioner.

The 12% behavioral weight ensures that available, engaged candidates are preferred over inactive perfect-on-paper profiles.

---

## 6. Reproducibility

The system is fully deterministic and requires only Python stdlib:

```bash
python rank.py --candidates ./candidates.jsonl --out ./submission.csv
python validate_submission.py ./submission.csv
```

No external dependencies, no network calls, no GPU required. Runs in ~10 seconds on any modern CPU with 16GB RAM.

---

## 7. Potential Improvements

Given more time or data, the following enhancements could be explored:

1. **Cross-encoder re-ranking**: Use a lightweight BERT cross-encoder (e.g., `ms-marco-MiniLM`) on the top 500 to refine the ordering. This would add semantic understanding between JD text and candidate profiles.

2. **Learning-to-rank**: If ground truth data were available (even a small labeled set from the competition), an XGBoost ranker could learn optimal feature weights.

3. **Summary embedding**: Compute TF-IDF or BM25 on candidate summaries vs JD text as an additional signal.

4. **Career trajectory analysis**: Model career progression patterns — a candidate who moved from "Software Engineer" → "Data Engineer" → "ML Engineer" shows clearer AI trajectory than one who jumped from "Marketing Manager" directly to "AI Engineer."

5. **Company quality scoring**: Use external data (or curated lists) to score the quality/prestige of each employer, beyond simply categorizing as "product" vs "services."

---

## 8. Conclusion

The solution successfully addresses the Redrob hackathon challenge with:

- A transparent, deterministic scoring system that avoids all documented traps (keyword stuffers, consulting-only candidates, honeypots)
- Full compliance with compute constraints (~10 seconds, ~800 MB RAM, no GPU, no network)
- Valid output passing the official format validator
- High-quality, unique, fact-based reasoning for all 100 ranked candidates

The core insight driving the design is that **genuine ML/AI practitioners have a specific career profile** — appropriate titles, relevant skills backed by meaningful duration, product-company experience, and behavioral signals indicating availability. The scoring system encodes this multi-dimensional understanding rather than relying on surface-level keyword matching.
