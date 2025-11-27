"""
Web scraping for evidence retrieval.
Searches for claims and extracts evidence snippets from credible sources.
"""

import logging
import requests
from typing import List, Optional
from bs4 import BeautifulSoup
from urllib.parse import quote_plus, urlparse
import time
import re

from app.config import settings
from app.models import EvidenceSnippet
from app.source_filter import filter_credible_sources, is_credible_source

logger = logging.getLogger(__name__)


def search_claim(claim: str, max_results: int = None) -> List[str]:
    """
    Search for a claim using DuckDuckGo HTML search.
    
    Args:
        claim: Claim text to search
        max_results: Maximum number of results (default from settings)
        
    Returns:
        list: List of URLs
    """
    if max_results is None:
        max_results = settings.max_search_results
    
    try:
        # Use DuckDuckGo HTML (no API key required)
        query = quote_plus(f"{claim} fact check")
        url = f"https://html.duckduckgo.com/html/?q={query}"
        
        headers = {
            'User-Agent': settings.user_agent
        }
        
        logger.info(f"Searching for: {claim[:100]}...")
        
        response = requests.get(
            url,
            headers=headers,
            timeout=settings.scraping_timeout
        )
        
        if response.status_code != 200:
            logger.warning(f"Search returned status {response.status_code}")
            return []
        
        urls = _parse_duckduckgo_results(response.text, max_results)
        
        logger.info(f"Found {len(urls)} search results")
        return urls
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return []


def _parse_duckduckgo_results(html: str, max_results: int) -> List[str]:
    """Parse DuckDuckGo HTML results."""
    soup = BeautifulSoup(html, 'html.parser')
    urls = []
    
    # Find result links
    for result in soup.find_all('a', class_='result__a', limit=max_results * 2):
        href = result.get('href')
        if href and href.startswith('http'):
            # Clean URL
            if '?' in href:
                href = href.split('?')[0]
            urls.append(href)
            
            if len(urls) >= max_results * 2:
                break
    
    # Filter to credible sources
    credible_urls = filter_credible_sources(urls)
    
    # If not enough credible sources, take some non-credible ones
    if len(credible_urls) < max_results:
        remaining = [u for u in urls if u not in credible_urls]
        credible_urls.extend(remaining[:max_results - len(credible_urls)])
    
    return credible_urls[:max_results]


def scrape_evidence(url: str) -> Optional[EvidenceSnippet]:
    """
    Scrape evidence snippet from a URL.
    
    Args:
        url: URL to scrape
        
    Returns:
        EvidenceSnippet or None if scraping fails
    """
    try:
        logger.info(f"Scraping: {url}")
        
        headers = {
            'User-Agent': settings.user_agent
        }
        
        response = requests.get(
            url,
            headers=headers,
            timeout=settings.scraping_timeout,
            allow_redirects=True
        )
        
        if response.status_code != 200:
            logger.warning(f"Scraping returned status {response.status_code}")
            return None
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = _extract_title(soup)
        
        # Extract main content
        content = _extract_main_content(soup)
        
        # Create snippet (first 500 chars of relevant content)
        snippet = _create_snippet(content, max_length=500)
        
        if not snippet:
            logger.warning(f"No content extracted from {url}")
            return None
        
        return EvidenceSnippet(
            text=snippet,
            url=url,
            title=title
        )
        
    except requests.exceptions.Timeout:
        logger.warning(f"Timeout scraping {url}")
        return None
    except Exception as e:
        logger.error(f"Failed to scrape {url}: {e}")
        return None


def _extract_title(soup: BeautifulSoup) -> Optional[str]:
    """Extract page title."""
    # Try <title> tag
    title_tag = soup.find('title')
    if title_tag:
        return title_tag.get_text().strip()
    
    # Try <h1>
    h1_tag = soup.find('h1')
    if h1_tag:
        return h1_tag.get_text().strip()
    
    return None


def _extract_main_content(soup: BeautifulSoup) -> str:
    """Extract main text content from page."""
    # Remove script and style elements
    for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
        element.decompose()
    
    # Try to find main content area
    main_content = None
    
    # Try common content containers
    for selector in ['article', 'main', '[role="main"]', '.content', '#content', '.article-body']:
        main_content = soup.select_one(selector)
        if main_content:
            break
    
    # Fall back to body
    if not main_content:
        main_content = soup.find('body')
    
    if not main_content:
        return ""
    
    # Extract text from paragraphs
    paragraphs = main_content.find_all('p')
    text_parts = []
    
    for p in paragraphs:
        text = p.get_text().strip()
        if len(text) > 50:  # Only substantial paragraphs
            text_parts.append(text)
    
    return " ".join(text_parts)


def _create_snippet(text: str, max_length: int = 500) -> str:
    """
    Create a snippet from text content.
    
    Args:
        text: Full text content
        max_length: Maximum snippet length
        
    Returns:
        str: Snippet text
    """
    if not text:
        return ""
    
    # Clean whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    if len(text) <= max_length:
        return text
    
    # Try to cut at sentence boundary
    snippet = text[:max_length]
    last_period = snippet.rfind('. ')
    
    if last_period > max_length * 0.5:
        snippet = snippet[:last_period + 1]
    else:
        snippet = snippet[:max_length - 3] + "..."
    
    return snippet


def gather_evidence_for_claim(claim: str) -> List[EvidenceSnippet]:
    """
    Gather evidence snippets for a claim from web search.
    
    Args:
        claim: Claim to search for
        
    Returns:
        list: List of EvidenceSnippet objects
    """
    # Search for URLs
    urls = search_claim(claim)
    
    if not urls:
        logger.warning("No search results found")
        return []
    
    # Scrape evidence from each URL
    evidence_list = []
    
    for url in urls:
        # Rate limiting - be respectful
        time.sleep(1)
        
        evidence = scrape_evidence(url)
        if evidence:
            evidence_list.append(evidence)
        
        # Stop if we have enough evidence
        if len(evidence_list) >= settings.max_search_results:
            break
    
    logger.info(f"Gathered {len(evidence_list)} evidence snippets")
    return evidence_list


if __name__ == "__main__":
    # Test web scraping
    test_claim = "COVID-19 vaccines are effective"
    
    print(f"Testing web scraping for: {test_claim}\n")
    
    # Test search
    urls = search_claim(test_claim, max_results=3)
    print(f"Found {len(urls)} URLs:")
    for url in urls:
        print(f"  - {url}")
    
    print("\nScraping evidence...")
    evidence = gather_evidence_for_claim(test_claim)
    
    for i, ev in enumerate(evidence, 1):
        print(f"\n{i}. {ev.title}")
        print(f"   URL: {ev.url}")
        print(f"   Snippet: {ev.text[:200]}...")
