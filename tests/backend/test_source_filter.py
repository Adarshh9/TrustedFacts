"""Unit tests for source filtering logic."""
from app import source_filter


def test_score_source_whitelisted_domain():
    score = source_filter.score_source("https://www.reuters.com/world")
    assert score == source_filter.CREDIBLE_SOURCES["reuters.com"]


def test_score_source_unknown_domain_defaults():
    score = source_filter.score_source("https://unknown-example.org/article")
    assert score == source_filter.DEFAULT_DOMAIN_SCORE


def test_assess_sources_marks_allowed_and_denied():
    urls = [
        "https://www.reuters.com/world",
        "https://lowcred.example.com/story",
    ]
    assessments = source_filter.assess_sources(urls)
    assert assessments[urls[0]].allowed is True
    assert assessments[urls[1]].allowed is False
