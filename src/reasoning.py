"""Generates human-readable reasoning for why a candidate was ranked."""

from src.features import normalize_text
from src.taxonomy import ALL_AI_SKILLS, PRODUCT_COMPANIES, CONSULTING_FIRMS


def generate_reasoning(candidate, rank, score):
    p = candidate["profile"]
    sig = candidate.get("redrob_signals", {})
    skills = candidate.get("skills", [])

    title = p["current_title"]
    yrs = p["years_of_experience"]
    country = p["country"]
    loc = p.get("location", "")
    notice = sig.get("notice_period_days", "?")
    open_flag = sig.get("open_to_work_flag", False)
    resp_rate = sig.get("recruiter_response_rate", 0.0)

    ai_skill_names = [s["name"] for s in skills if normalize_text(s["name"]) in ALL_AI_SKILLS]
    ai_count = len(ai_skill_names)

    has_product = any(
        any(pc in normalize_text(h.get("company", "")) for pc in PRODUCT_COMPANIES)
        for h in candidate.get("career_history", [])
    )

    all_consulting = False
    history = candidate.get("career_history", [])
    if history:
        all_consulting = all(
            any(cf in normalize_text(h.get("company", "")) for cf in CONSULTING_FIRMS)
            for h in history
        )

    parts = []

    parts.append(f"{title} with {yrs}yrs")

    if ai_count > 0:
        if ai_count >= 8:
            parts.append(f"{ai_count} AI/ML skills")
        elif ai_count >= 4:
            parts.append(f"{ai_count} AI skills")
        else:
            parts.append(f"{ai_count} relevant AI skills")

        top_skills = ai_skill_names[:2]
        if top_skills:
            parts.append(f"incl. {top_skills[0]}" + (f", {top_skills[1]}" if len(top_skills) > 1 else ""))

    if has_product:
        parts.append("product co exp")

    if all_consulting:
        parts.append("consulting-only bg - risk")

    if country.lower() == "india":
        if "pune" in loc.lower() or "noida" in loc.lower():
            parts.append("Pune/Noida-based")
        elif any(c in loc.lower() for c in ["hyderabad", "mumbai", "delhi", "bangalore", "bengaluru", "gurgaon", "chennai"]):
            parts.append("India metro")
        else:
            parts.append("India-based")
    else:
        parts.append(f"{country}-based")
        if sig.get("willing_to_relocate", False):
            parts.append("willing relo")

    if open_flag:
        parts.append("open")
    parts.append(f"resp_rate {resp_rate:.0%}")

    if notice != "?" and isinstance(notice, (int, float)):
        if notice <= 30:
            parts.append("quick join")
        elif notice > 90:
            parts.append(f"{notice}d notice")

    if sig.get("saved_by_recruiters_30d", 0) > 5:
        parts.append("recruiter-saved")
    if sig.get("interview_completion_rate", 0) > 0.7:
        parts.append("high intv rate")

    reasoning = "; ".join(parts)
    return reasoning[:200]
