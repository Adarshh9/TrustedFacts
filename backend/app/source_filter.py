"""Helpers for assessing and filtering evidence sources."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable
from urllib.parse import urlparse

# Hard-coded whitelist of trustworthy domains with baseline reliability scores.
CREDIBLE_SOURCES: Dict[str, float] = {
    "reuters.com": 0.95,
    "apnews.com": 0.92,
    "pib.gov.in": 0.9,
    "who.int": 0.94,
    "npr.org": 0.9,
    "bbc.com": 0.9,
    "cdc.gov": 0.95,
    "factcheck.org": 0.93,
    "snopes.com": 0.9,
    "washingtonpost.com": 0.88,
    "nytimes.com": 0.9,
    "thehindu.com": 0.85,
}

# Conservative defaults for domains not present in the whitelist.
DEFAULT_DOMAIN_SCORE = 0.6
MINIMUM_ACCEPTED_SCORE = 0.5


@dataclass
class SourceAssessment:
    """Structured summary about an evidence source."""

    domain: str
    reliability: float
    allowed: bool


def normalize_domain(url: str) -> str:
    """Extract and normalize the domain portion from a URL."""

    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        if host.startswith("www."):
            host = host[4:]
        return host
    except Exception:
        return ""


def score_source(url: str) -> float:
    """Return a normalized reliability score for a given URL."""

    domain = normalize_domain(url)
    if not domain:
        return MINIMUM_ACCEPTED_SCORE
    if domain in CREDIBLE_SOURCES:
        return CREDIBLE_SOURCES[domain]
    return DEFAULT_DOMAIN_SCORE


def is_source_allowed(url: str) -> bool:
    """Check whether the URL belongs to a whitelisted source or meets the floor."""

    return score_source(url) >= MINIMUM_ACCEPTED_SCORE


def assess_sources(urls: Iterable[str]) -> Dict[str, SourceAssessment]:
    """Bulk-assess multiple URLs for downstream display."""

    assessment = {}
    for url in urls:
        reliability = score_source(url)
        assessment[url] = SourceAssessment(
            domain=normalize_domain(url),
            reliability=reliability,
            allowed=reliability >= MINIMUM_ACCEPTED_SCORE,
        )
    return assessment
