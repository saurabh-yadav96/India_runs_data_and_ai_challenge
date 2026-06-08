"""Individual scoring components for candidate ranking."""

from src.taxonomy import (
    ML_TITLES, ENG_ML_TITLES, SOFTWARE_TITLES, NON_TECH_TITLES,
    CONSULTING_FIRMS, PRODUCT_COMPANIES, ALL_AI_SKILLS, HIGH_VALUE_SKILLS,
    INDIA_PREFERRED_CITIES, RELEVANT_FIELDS, TOP_INSTITUTIONS,
    DESCRIPTION_KEYWORDS,
)


def normalize_text(s):
    return s.lower().strip()


def title_score(candidate):
    title = normalize_text(candidate["profile"]["current_title"])

    if title in ML_TITLES:
        return 1.0
    if title in ENG_ML_TITLES:
        return 0.85
    if title in SOFTWARE_TITLES:
        return 0.55
    if title in NON_TECH_TITLES:
        return 0.15

    if "ml" in title or "machine learning" in title or "ai" in title or "artificial intelligence" in title:
        return 0.95
    if "data" in title:
        return 0.80
    if "software" in title or "engineer" in title or "developer" in title:
        return 0.50
    if "analyst" in title:
        return 0.40
    if "manager" in title or "executive" in title:
        return 0.20

    return 0.10


def skills_score(candidate):
    skills = candidate.get("skills", [])
    if not skills:
        return 0.0

    relevant_score = 0.0
    keyword_stuffer_flag = False
    high_value_count = 0
    ai_skill_count = 0

    for skill in skills:
        name = normalize_text(skill["name"])
        prof = normalize_text(skill.get("proficiency", ""))
        duration = skill.get("duration_months", 0)
        endorsements = skill.get("endorsements", 0)

        if name in HIGH_VALUE_SKILLS:
            high_value_count += 1
            prof_weight = {"expert": 1.0, "advanced": 0.85, "intermediate": 0.6, "beginner": 0.3}.get(prof, 0.4)
            dur_weight = min(duration / 36.0, 1.0)
            relevant_score += prof_weight * (0.5 + 0.5 * dur_weight)

        if name in ALL_AI_SKILLS:
            ai_skill_count += 1

        if prof in ("expert", "advanced") and duration < 3 and endorsements == 0:
            keyword_stuffer_flag = True

    title = normalize_text(candidate["profile"]["current_title"])
    is_non_tech = title in NON_TECH_TITLES or "manager" in title or "executive" in title
    if is_non_tech and (ai_skill_count >= 6 or high_value_count >= 4):
        keyword_stuffer_flag = True

    base_score = min(relevant_score / 8.0, 1.0)
    if keyword_stuffer_flag:
        base_score *= 0.3

    if high_value_count >= 5:
        base_score = min(base_score + 0.2, 1.0)
    elif high_value_count >= 3:
        base_score = min(base_score + 0.1, 1.0)

    return base_score


def career_score(candidate):
    history = candidate.get("career_history", [])
    if not history:
        return 0.2

    product_exp = False
    consulting_only = True
    relevant_roles = 0
    total_months = 0
    company_changes = len(history) - 1
    short_stints = 0
    description_hits = 0

    for entry in history:
        company = normalize_text(entry.get("company", ""))
        title = normalize_text(entry.get("title", ""))
        duration = entry.get("duration_months", 0)
        desc = normalize_text(entry.get("description", ""))

        total_months += duration

        if any(pc in company for pc in PRODUCT_COMPANIES):
            product_exp = True

        if not any(cf in company for cf in CONSULTING_FIRMS):
            consulting_only = False

        if any(ml in title for ml in ["ml", "machine learning", "ai", "data scientist", "data engineer"]):
            relevant_roles += 1

        if duration < 6:
            short_stints += 1

        for word in DESCRIPTION_KEYWORDS:
            if word in desc:
                description_hits += 1
                break

    score = 0.0

    if product_exp:
        score += 0.40
    elif not consulting_only:
        score += 0.25
    else:
        score -= 0.30

    if relevant_roles > 0:
        score += min(relevant_roles * 0.15, 0.30)

    score += min(description_hits * 0.08, 0.20)

    if short_stints >= 2:
        score -= 0.10
    if company_changes > 4 and total_months < 60:
        score -= 0.10

    return max(min(score, 1.0), 0.0)


def experience_score(candidate):
    yrs = candidate["profile"]["years_of_experience"]

    if yrs < 1:
        return 0.05
    elif yrs < 3:
        return 0.15 + yrs * 0.10
    elif yrs < 5:
        return 0.45 + (yrs - 3) * 0.10
    elif yrs <= 9:
        return 0.65 + (yrs - 5) * 0.07
    elif yrs <= 12:
        return 0.93 - (yrs - 9) * 0.08
    elif yrs <= 15:
        return 0.69 - (yrs - 12) * 0.13
    else:
        return max(0.10, 0.30 - (yrs - 15) * 0.05)


def location_score(candidate):
    profile = candidate["profile"]
    loc = normalize_text(profile.get("location", ""))
    country = normalize_text(profile.get("country", ""))
    signals = candidate.get("redrob_signals", {})
    willing = signals.get("willing_to_relocate", False)
    work_mode = normalize_text(signals.get("preferred_work_mode", ""))

    score = 0.0

    if country == "india":
        score = 0.50
        if any(city in loc for city in INDIA_PREFERRED_CITIES):
            score = 0.70
        if "pune" in loc or "noida" in loc:
            score = 0.85
    else:
        score = 0.20
        if willing:
            score = 0.35

    if willing:
        score = min(score + 0.10, 1.0)

    if work_mode in ("hybrid", "onsite", "flexible"):
        score = min(score + 0.05, 1.0)

    return score


def education_score(candidate):
    edu = candidate.get("education", [])
    if not edu:
        return 0.2

    max_score = 0.0

    for entry in edu:
        field = normalize_text(entry.get("field_of_study", ""))
        degree = normalize_text(entry.get("degree", ""))
        tier = normalize_text(entry.get("tier", "unknown"))
        institution = normalize_text(entry.get("institution", ""))

        entry_score = 0.0

        if any(f in field for f in RELEVANT_FIELDS):
            entry_score += 0.30

        if degree in ("ph.d", "phd", "ph.d."):
            entry_score += 0.15
        elif degree in ("m.tech", "m.e.", "m.s.", "ms", "m.sc", "masters", "mba"):
            entry_score += 0.10

        tier_scores = {"tier_1": 0.25, "tier_2": 0.18, "tier_3": 0.10, "tier_4": 0.05, "unknown": 0.03}
        entry_score += tier_scores.get(tier, 0.05)

        if any(ti in institution for ti in TOP_INSTITUTIONS):
            entry_score += 0.10

        if entry_score > max_score:
            max_score = entry_score

    return min(max_score, 1.0)
