"""Behavioral signals scoring — Redrob platform engagement and availability."""


def behavioral_score(candidate):
    sig = candidate.get("redrob_signals", {})
    if not sig:
        return 0.3

    score = 0.0

    if sig.get("open_to_work_flag", False):
        score += 0.25
    else:
        score += 0.05

    resp_rate = sig.get("recruiter_response_rate", 0.0)
    score += resp_rate * 0.15

    score += min(sig.get("profile_views_received_30d", 0) / 100.0, 1.0) * 0.08
    score += min(sig.get("saved_by_recruiters_30d", 0) / 20.0, 1.0) * 0.07
    score += min(sig.get("search_appearance_30d", 0) / 200.0, 1.0) * 0.05

    interview_rate = sig.get("interview_completion_rate", 0.5)
    score += interview_rate * 0.08

    offer_rate = sig.get("offer_acceptance_rate", -1)
    if offer_rate >= 0:
        score += offer_rate * 0.05

    completeness = sig.get("profile_completeness_score", 50) / 100.0
    score += completeness * 0.05

    notice = sig.get("notice_period_days", 90)
    if notice <= 30:
        score += 0.12
    elif notice <= 60:
        score += 0.08
    elif notice <= 90:
        score += 0.04

    if sig.get("verified_email", False):
        score += 0.03
    if sig.get("verified_phone", False):
        score += 0.02

    github = sig.get("github_activity_score", -1)
    if github >= 0:
        score += min(github / 100.0, 1.0) * 0.05

    connections = sig.get("connection_count", 0)
    score += min(connections / 500.0, 1.0) * 0.02

    return min(score, 1.0)
