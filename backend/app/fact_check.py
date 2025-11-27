"""Integration helpers for Google Fact Check Claim Search API."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger(__name__)

FACT_CHECK_ENDPOINT = (
    "https://factchecktools.googleapis.com/v1alpha1/claims:search"
)


async def search_fact_check(
    query: str,
    api_key: Optional[str],
    language: str = "en",
    publisher_filter: Optional[str] = None,
    max_results: int = 3,
) -> Optional[Dict[str, Any]]:
    """Call Fact Check API and return a normalized response."""

    if not api_key:
        logger.info("FactCheck API key missing; skipping upstream call.")
        return None

    params = {
        "query": query,
        "languageCode": language,
        "pageSize": max_results,
        "key": api_key,
    }
    if publisher_filter:
        params["reviewPublisherSiteFilter"] = publisher_filter

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.get(FACT_CHECK_ENDPOINT, params=params)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.warning("FactCheck API call failed: %s", exc)
            return None

    payload = response.json()
    claims = payload.get("claims") or []
    if not claims:
        return None

    # Return the top claim for simplicity.
    top_claim = claims[0]
    claim_reviews: List[Dict[str, Any]] = top_claim.get("claimReview", [])
    top_review = claim_reviews[0] if claim_reviews else None

    normalized = {
        "text": top_claim.get("text"),
        "claimant": top_claim.get("claimant"),
        "claimDate": top_claim.get("claimDate"),
        "reviewUrl": (top_review or {}).get("url"),
        "publisher": (top_review or {}).get("publisher", {}).get("name"),
        "title": (top_review or {}).get("title"),
        "textualRating": (top_review or {}).get("textualRating"),
        "languageCode": top_claim.get("languageCode"),
    }
    return normalized
