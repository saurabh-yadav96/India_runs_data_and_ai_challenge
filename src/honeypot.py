"""Honeypot detection — identify candidates with impossible or suspicious profiles."""

from src.features import normalize_text


def honeypot_penalty(candidate):
    profile = candidate["profile"]
    skills = candidate.get("skills", [])
    history = candidate.get("career_history", [])
    edu = candidate.get("education", [])

    penalty = 0.0

    for e in edu:
        end_year = e.get("end_year", 0)
        years_exp = profile.get("years_of_experience", 0)
        if end_year and years_exp:
            years_since_edu = 2026 - end_year
            if years_since_edu < years_exp - 3:
                penalty += 0.15

    expert_no_duration = sum(
        1 for s in skills
        if normalize_text(s.get("proficiency", "")) == "expert"
        and s.get("endorsements", 0) == 0
        and s.get("duration_months", 0) == 0
    )
    if expert_no_duration >= 3:
        penalty += 0.20

    title = normalize_text(profile.get("current_title", ""))
    yrs = profile.get("years_of_experience", 0)
    if "senior" in title and yrs < 2:
        penalty += 0.10
    if "junior" in title and yrs > 10:
        penalty += 0.10

    for h in history:
        dur = h.get("duration_months", 0)
        if dur > 120:
            penalty += 0.10
            break

    for s in skills:
        dur = s.get("duration_months", 0)
        if dur > yrs * 12 + 12:
            penalty += 0.10
            break

    return min(penalty, 0.50)
