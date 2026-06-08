"""Basic tests for the ranking system."""

import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.features import (
    normalize_text, title_score, skills_score, career_score,
    experience_score, location_score, education_score,
)
from src.signals import behavioral_score
from src.honeypot import honeypot_penalty
from src.scorer import compute_score


def make_candidate(overrides=None):
    base = {
        "candidate_id": "CAND_0000001",
        "profile": {
            "anonymized_name": "Test User",
            "headline": "ML Engineer",
            "summary": "Test summary",
            "location": "Pune, Maharashtra",
            "country": "India",
            "years_of_experience": 6.0,
            "current_title": "ML Engineer",
            "current_company": "TechCorp",
            "current_company_size": "501-1000",
            "current_industry": "Software",
        },
        "career_history": [
            {
                "company": "TechCorp",
                "title": "ML Engineer",
                "start_date": "2020-01-01",
                "end_date": None,
                "duration_months": 48,
                "is_current": True,
                "industry": "Software",
                "company_size": "501-1000",
                "description": "Built machine learning pipelines for production recommendation systems.",
            }
        ],
        "education": [
            {
                "institution": "IIT Bombay",
                "degree": "B.Tech",
                "field_of_study": "Computer Science",
                "start_year": 2014,
                "end_year": 2018,
                "grade": "8.5 CGPA",
                "tier": "tier_1",
            }
        ],
        "skills": [
            {"name": "Python", "proficiency": "expert", "endorsements": 20, "duration_months": 48},
            {"name": "PyTorch", "proficiency": "advanced", "endorsements": 15, "duration_months": 36},
            {"name": "NLP", "proficiency": "advanced", "endorsements": 10, "duration_months": 24},
        ],
        "certifications": [],
        "languages": [],
        "redrob_signals": {
            "profile_completeness_score": 85.0,
            "signup_date": "2024-01-01",
            "last_active_date": "2026-05-01",
            "open_to_work_flag": True,
            "profile_views_received_30d": 50,
            "applications_submitted_30d": 3,
            "recruiter_response_rate": 0.75,
            "avg_response_time_hours": 24.0,
            "skill_assessment_scores": {},
            "connection_count": 300,
            "endorsements_received": 45,
            "notice_period_days": 30,
            "expected_salary_range_inr_lpa": {"min": 20, "max": 35},
            "preferred_work_mode": "hybrid",
            "willing_to_relocate": False,
            "github_activity_score": 50.0,
            "search_appearance_30d": 100,
            "saved_by_recruiters_30d": 10,
            "interview_completion_rate": 0.9,
            "offer_acceptance_rate": 0.8,
            "verified_email": True,
            "verified_phone": True,
            "linkedin_connected": True,
        },
    }
    if overrides:
        base = _deep_merge(base, overrides)
    return base


def _deep_merge(base, overrides):
    result = base.copy()
    for k, v in overrides.items():
        if k in result and isinstance(result[k], dict) and isinstance(v, dict):
            result[k] = _deep_merge(result[k], v)
        elif k in result and isinstance(result[k], list) and isinstance(v, list):
            result[k] = v
        else:
            result[k] = v
    return result


def test_title_score():
    c = make_candidate()
    assert title_score(c) == 1.0

    c["profile"]["current_title"] = "Marketing Manager"
    assert title_score(c) == 0.15


def test_skills_score():
    c = make_candidate()
    sc = skills_score(c)
    assert 0 < sc <= 1.0

    # Keyword stuffer
    stuffer = make_candidate({"profile": {"current_title": "Marketing Manager"}})
    stuffer["skills"] = [
        {"name": "PyTorch", "proficiency": "expert", "endorsements": 0, "duration_months": 0},
        {"name": "TensorFlow", "proficiency": "expert", "endorsements": 0, "duration_months": 0},
        {"name": "NLP", "proficiency": "expert", "endorsements": 0, "duration_months": 0},
        {"name": "RAG", "proficiency": "expert", "endorsements": 0, "duration_months": 0},
        {"name": "LangChain", "proficiency": "expert", "endorsements": 0, "duration_months": 0},
        {"name": "FAISS", "proficiency": "expert", "endorsements": 0, "duration_months": 0},
    ]
    assert skills_score(stuffer) < skills_score(c)


def test_career_score():
    c = make_candidate({"profile": {"current_title": "ML Engineer"},
                         "career_history": [
        {"company": "Google", "title": "ML Engineer",
         "start_date": "2020-01-01", "end_date": None,
         "duration_months": 48, "is_current": True,
         "industry": "Software", "company_size": "10001+",
         "description": "Built ML pipelines for recommendation systems."}
    ]})
    sc = career_score(c)
    assert sc > 0.4

    consulting = make_candidate({"career_history": [
        {"company": "TCS", "title": "Developer", "duration_months": 60,
         "description": "", "start_date": "", "end_date": "",
         "is_current": True, "industry": "", "company_size": ""}
    ]})
    assert career_score(consulting) <= 0.0


def test_experience_score():
    c = make_candidate()
    c["profile"]["years_of_experience"] = 7
    sc = experience_score(c)
    assert sc > 0.7

    c["profile"]["years_of_experience"] = 1
    assert experience_score(c) < 0.3

    c["profile"]["years_of_experience"] = 20
    assert experience_score(c) < 0.3


def test_location_score():
    c = make_candidate()
    sc = location_score(c)
    assert sc > 0.8

    c["profile"]["country"] = "USA"
    c["redrob_signals"]["willing_to_relocate"] = False
    assert location_score(c) < 0.4


def test_behavioral_score():
    c = make_candidate()
    sc = behavioral_score(c)
    assert sc > 0.5

    inactive = make_candidate({"redrob_signals": {
        "open_to_work_flag": False,
        "recruiter_response_rate": 0.0,
        "profile_views_received_30d": 0,
        "saved_by_recruiters_30d": 0,
        "search_appearance_30d": 0,
        "interview_completion_rate": 0.0,
        "offer_acceptance_rate": -1,
        "profile_completeness_score": 0,
        "notice_period_days": 180,
        "verified_email": False,
        "verified_phone": False,
        "github_activity_score": -1,
        "connection_count": 0,
    }})
    assert behavioral_score(inactive) < 0.3


def test_honeypot_penalty():
    c = make_candidate()
    assert honeypot_penalty(c) == 0.0

    suspicious = make_candidate({
        "profile": {"years_of_experience": 12},
        "education": [{"end_year": 2024, "start_year": 2020,
                       "institution": "X", "degree": "B.Tech",
                       "field_of_study": "CS", "tier": "tier_3"}],
    })
    assert honeypot_penalty(suspicious) > 0


def test_compute_score():
    c = make_candidate()
    sc = compute_score(c)
    assert 0 < sc <= 1.0

    weak = make_candidate({
        "profile": {"current_title": "Accountant", "years_of_experience": 1.0},
        "career_history": [{"company": "TCS", "title": "Accountant",
                            "duration_months": 12, "description": "",
                            "start_date": "", "end_date": "",
                            "is_current": True, "industry": "", "company_size": ""}],
        "education": [{"institution": "X", "degree": "B.Com",
                       "field_of_study": "Commerce",
                       "start_year": 2019, "end_year": 2023,
                       "grade": "", "tier": "tier_4"}],
        "skills": [],
        "redrob_signals": {"open_to_work_flag": False, "recruiter_response_rate": 0.0,
                           "profile_views_received_30d": 0, "saved_by_recruiters_30d": 0,
                           "search_appearance_30d": 0, "interview_completion_rate": 0.0,
                           "offer_acceptance_rate": -1, "profile_completeness_score": 0,
                           "notice_period_days": 180, "verified_email": False,
                           "verified_phone": False, "github_activity_score": -1,
                           "connection_count": 0},
    })
    assert compute_score(weak) < sc


def test_all_scores_clipped():
    c = make_candidate()
    assert 0 <= compute_score(c) <= 1.0


if __name__ == "__main__":
    test_title_score()
    test_skills_score()
    test_career_score()
    test_experience_score()
    test_location_score()
    test_behavioral_score()
    test_honeypot_penalty()
    test_compute_score()
    test_all_scores_clipped()
    print("All tests passed.")
