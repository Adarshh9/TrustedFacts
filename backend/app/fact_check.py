"""
Google Fact Check API integration.
"""

import logging
import requests
from typing import Optional, List

from app.config import settings
from app.models import FactCheckResult, Source, VerdictType
from app.source_filter import extract_domain, get_source_score

logger = logging.getLogger(__name__)


def query_fact_check_api(claim: str) -> FactCheckResult:
    """
    Query Google Fact Check Tools API for claim verification.
    
    Args:
        claim: Claim text to verify
        
    Returns:
        FactCheckResult: Structured fact-check result
    """
    if not settings.google_fact_check_api_key:
        logger.warning("Google Fact Check API key not configured")
        return FactCheckResult(api_used=False)
    
    try:
        url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
        
        params = {
            'query': claim,
            'key': settings.google_fact_check_api_key,
            'languageCode': 'en'
        }
        
        logger.info(f"Querying Fact Check API for: {claim[:100]}...")
        
        response = requests.get(
            url,
            params=params,
            timeout=settings.fact_check_api_timeout
        )
        
        if response.status_code == 200:
            data = response.json()
            return _parse_fact_check_response(data)
        elif response.status_code == 403:
            logger.error("Fact Check API authentication failed - check API key")
            return FactCheckResult(api_used=False)
        elif response.status_code == 429:
            logger.warning("Fact Check API rate limit exceeded")
            return FactCheckResult(api_used=False)
        else:
            logger.warning(f"Fact Check API returned status {response.status_code}")
            return FactCheckResult(api_used=False)
            
    except requests.exceptions.Timeout:
        logger.warning("Fact Check API request timed out")
        return FactCheckResult(api_used=False)
    except Exception as e:
        logger.error(f"Fact Check API error: {e}")
        return FactCheckResult(api_used=False)


def _parse_fact_check_response(data: dict) -> FactCheckResult:
    """
    Parse Google Fact Check API response.
    
    Args:
        data: API response JSON
        
    Returns:
        FactCheckResult: Parsed result
    """
    if 'claims' not in data or not data['claims']:
        logger.info("No fact-check results found in API response")
        return FactCheckResult(api_used=False)
    
    # Get the first (most relevant) claim
    claim_data = data['claims'][0]
    
    if 'claimReview' not in claim_data or not claim_data['claimReview']:
        logger.info("No claim reviews found")
        return FactCheckResult(api_used=False)
    
    sources = []
    verdict_texts = []
    
    # Parse all claim reviews
    for review in claim_data['claimReview']:
        # Extract verdict text
        rating = review.get('textualRating', '').lower()
        verdict_texts.append(rating)
        
        # Extract source information
        publisher = review.get('publisher', {})
        url = review.get('url', '')
        title = review.get('title', 'Fact Check')
        
        if url:
            domain = extract_domain(url)
            source = Source(
                title=title,
                url=url,
                domain=domain,
                reliability_score=get_source_score(url),
                snippet=None,
                publisher=publisher.get('name', domain)
            )
            sources.append(source)
    
    # Determine overall verdict from ratings
    verdict = _determine_verdict_from_ratings(verdict_texts)
    
    # Calculate confidence based on number of reviews and consensus
    confidence = _calculate_confidence(verdict_texts, len(sources))
    
    logger.info(f"Fact Check API found {len(sources)} sources, verdict: {verdict}")
    
    return FactCheckResult(
        verdict=verdict,
        sources=sources,
        confidence=confidence,
        api_used=True
    )


def _determine_verdict_from_ratings(ratings: List[str]) -> Optional[VerdictType]:
    """
    Determine overall verdict from multiple ratings.
    
    Args:
        ratings: List of textual ratings from fact-checkers
        
    Returns:
        VerdictType or None
    """
    if not ratings:
        return None
    
    # Count verdict types
    true_count = 0
    false_count = 0
    mixed_count = 0
    
    for rating in ratings:
        rating_lower = rating.lower()
        
        # True/Correct indicators
        if any(word in rating_lower for word in ['true', 'correct', 'accurate', 'confirmed']):
            true_count += 1
        # False/Incorrect indicators
        elif any(word in rating_lower for word in ['false', 'incorrect', 'fake', 'debunked', 'pants on fire']):
            false_count += 1
        # Mixed/Uncertain indicators
        elif any(word in rating_lower for word in ['mixed', 'mostly', 'partially', 'half', 'unclear', 'unproven']):
            mixed_count += 1
    
    # Determine verdict based on majority
    if false_count > true_count and false_count > mixed_count:
        return VerdictType.FALSE
    elif true_count > false_count and true_count > mixed_count:
        return VerdictType.TRUE
    elif mixed_count > 0 or (true_count > 0 and false_count > 0):
        return VerdictType.UNCERTAIN
    else:
        return VerdictType.UNVERIFIABLE


def _calculate_confidence(ratings: List[str], num_sources: int) -> float:
    """
    Calculate confidence score based on ratings consensus.
    
    Args:
        ratings: List of ratings
        num_sources: Number of sources
        
    Returns:
        float: Confidence score (0.0-1.0)
    """
    if not ratings:
        return 0.0
    
    # Base confidence on number of sources
    base_confidence = min(0.5 + (num_sources * 0.1), 0.9)
    
    # Check for consensus
    unique_verdicts = set(ratings)
    if len(unique_verdicts) == 1:
        # Perfect consensus
        return min(base_confidence + 0.1, 0.95)
    elif len(unique_verdicts) == 2:
        # Some disagreement
        return base_confidence * 0.9
    else:
        # High disagreement
        return base_confidence * 0.7


if __name__ == "__main__":
    # Test with a sample claim
    test_claim = "The Earth orbits the Sun"
    result = query_fact_check_api(test_claim)
    
    print(f"Claim: {test_claim}")
    print(f"API Used: {result.api_used}")
    print(f"Verdict: {result.verdict}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Sources: {len(result.sources)}")
