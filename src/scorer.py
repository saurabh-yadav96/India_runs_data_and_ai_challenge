"""Aggregates all scoring components into a final candidate score."""

from src.features import (
    normalize_text, title_score, skills_score, career_score,
    experience_score, location_score, education_score,
)
from src.signals import behavioral_score
from src.honeypot import honeypot_penalty
from src.taxonomy import CONSULTING_FIRMS


def compute_score(candidate):
    title = title_score(candidate)
    skills = skills_score(candidate)
    career = career_score(candidate)
    exp = experience_score(candidate)
    loc = location_score(candidate)
    behav = behavioral_score(candidate)
    edu = education_score(candidate)
    hp = honeypot_penalty(candidate)

    score = (
        0.25 * title +
        0.20 * skills +
        0.20 * career +
        0.08 * exp +
        0.05 * loc +
        0.12 * behav +
        0.05 * edu
    )

    score *= (1.0 - hp)

    history = candidate.get("career_history", [])
    if history:
        all_consulting = all(
            any(cf in normalize_text(h.get("company", "")) for cf in CONSULTING_FIRMS)
            for h in history
        )
        if all_consulting:
            score *= 0.50

    return max(min(score, 1.0), 0.0)
