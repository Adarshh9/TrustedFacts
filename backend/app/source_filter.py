"""
Source credibility filtering and scoring.
Uses a hardcoded whitelist of credible domains.
"""

import logging
from urllib.parse import urlparse
from typing import Optional

from app.config import settings

logger = logging.getLogger(__name__)


def extract_domain(url: str) -> str:
    """
    Extract domain from URL.
    
    Args:
        url: Full URL
        
    Returns:
        str: Domain name (e.g., 'reuters.com')
    """
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Remove 'www.' prefix if present
        if domain.startswith('www.'):
            domain = domain[4:]
        
        return domain
    except Exception as e:
        logger.warning(f"Failed to parse URL {url}: {e}")
        return ""


def is_credible_source(url: str) -> bool:
    """
    Check if a URL is from a credible source.
    
    Args:
        url: URL to check
        
    Returns:
        bool: True if source is in credible domains list
    """
    domain = extract_domain(url)
    
    if not domain:
        return False
    
    # Check exact match
    if domain in settings.credible_domains:
        return True
    
    # Check if any credible domain is a suffix
    # (e.g., 'edition.cnn.com' matches 'cnn.com')
    for credible_domain in settings.credible_domains:
        if domain.endswith('.' + credible_domain) or domain == credible_domain:
            return True
    
    return False


def get_source_score(url: str) -> float:
    """
    Get reliability score for a source.
    
    Args:
        url: Source URL
        
    Returns:
        float: Reliability score (0.0-1.0)
        
    Scoring:
        - Whitelisted credible sources: 0.8-1.0
        - Government/Academic (.gov, .edu): 0.7-0.9
        - Fact-checking orgs: 0.9-1.0
        - Other: 0.3-0.5
    """
    domain = extract_domain(url)
    
    if not domain:
        return 0.3
    
    # Fact-checking organizations get highest score
    fact_check_orgs = {
        'snopes.com': 0.95,
        'factcheck.org': 0.95,
        'politifact.com': 0.95,
        'fullfact.org': 0.95,
        'africacheck.org': 0.95,
        'checkyourfact.com': 0.90
    }
    
    if domain in fact_check_orgs:
        return fact_check_orgs[domain]
    
    # Government sources
    if domain.endswith('.gov') or domain.endswith('.gov.uk'):
        return 0.90
    
    # Academic institutions
    if domain.endswith('.edu'):
        return 0.85
    
    # Reputable news organizations
    news_orgs = {
        'reuters.com': 0.90,
        'apnews.com': 0.90,
        'bbc.com': 0.88,
        'npr.org': 0.87,
        'nytimes.com': 0.85,
        'washingtonpost.com': 0.85,
        'theguardian.com': 0.84,
        'aljazeera.com': 0.82,
        'cbsnews.com': 0.83
    }
    
    if domain in news_orgs:
        return news_orgs[domain]
    
    # Health organizations
    health_orgs = {
        'who.int': 0.95,
        'cdc.gov': 0.95,
        'nih.gov': 0.93,
        'fda.gov': 0.92
    }
    
    if domain in health_orgs:
        return health_orgs[domain]
    
    # Academic publishers
    academic_publishers = {
        'ncbi.nlm.nih.gov': 0.92,
        'pubmed.gov': 0.92,
        'nature.com': 0.90,
        'sciencedirect.com': 0.88,
        'springer.com': 0.87,
        'ieee.org': 0.88,
        'arxiv.org': 0.80
    }
    
    if domain in academic_publishers:
        return academic_publishers[domain]
    
    # If in whitelist but not scored above, give generic high score
    if is_credible_source(url):
        return 0.80
    
    # Unknown source - low score
    return 0.40


def filter_credible_sources(urls: list[str]) -> list[str]:
    """
    Filter list of URLs to only credible sources.
    
    Args:
        urls: List of URLs to filter
        
    Returns:
        list: Filtered list of credible URLs
    """
    credible_urls = [url for url in urls if is_credible_source(url)]
    
    logger.info(f"Filtered {len(urls)} URLs to {len(credible_urls)} credible sources")
    
    return credible_urls


def rank_sources_by_credibility(urls: list[str]) -> list[tuple[str, float]]:
    """
    Rank sources by credibility score.
    
    Args:
        urls: List of URLs to rank
        
    Returns:
        list: List of (url, score) tuples, sorted by score descending
    """
    scored_urls = [(url, get_source_score(url)) for url in urls]
    ranked_urls = sorted(scored_urls, key=lambda x: x[1], reverse=True)
    
    return ranked_urls


if __name__ == "__main__":
    # Test source filtering
    test_urls = [
        "https://www.reuters.com/article/test",
        "https://www.bbc.com/news/test",
        "https://example.com/test",
        "https://www.cdc.gov/test",
        "https://snopes.com/fact-check/test"
    ]
    
    print("Testing source filtering:\n")
    for url in test_urls:
        credible = is_credible_source(url)
        score = get_source_score(url)
        print(f"{url}")
        print(f"  Credible: {credible}, Score: {score:.2f}\n")
