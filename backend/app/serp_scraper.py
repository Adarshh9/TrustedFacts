"""Utility helpers to fetch SERP results and evidence snippets."""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from . import source_filter

logger = logging.getLogger(__name__)

DUCKDUCKGO_HTML = "https://duckduckgo.com/html/"


@dataclass
class Evidence:
    title: str
    url: str
    snippet: str
    reliability: float


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _fetch_article_preview(url: str) -> str:
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "TrustedFactBot/1.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        paragraphs = [p.get_text(separator=" ") for p in soup.find_all("p")]
        return _clean_text(" ".join(paragraphs[:5]))
    except Exception as exc:
        logger.debug("Failed to fetch article preview %s: %s", url, exc)
        return ""


def _extract_snippet(content: str, query: str) -> str:
    if not content:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", content)
    keywords = {w.lower() for w in query.split() if len(w) > 4}
    best_sentence = max(
        sentences,
        key=lambda s: sum(1 for w in keywords if w in s.lower()),
        default="",
    )
    return best_sentence or sentences[0] if sentences else content[:280]


def search_claim(query: str, max_results: int = 3) -> List[Evidence]:
    params = {"q": query, "kl": "us-en"}
    try:
        resp = requests.get(
            DUCKDUCKGO_HTML,
            params=params,
            timeout=10,
            headers={"User-Agent": "TrustedFactBot/1.0"},
        )
        resp.raise_for_status()
    except Exception as exc:
        logger.warning("SERP lookup failed: %s", exc)
        return []
    soup = BeautifulSoup(resp.text, "html.parser")

    evidences: List[Evidence] = []
    for result in soup.select("div.result"):
        link = result.select_one("a.result__a")
        snippet_tag = result.select_one("a.result__snippet") or result.select_one(
            "div.result__snippet"
        )
        if not link:
            continue
        url = link.get("href")
        title = _clean_text(link.get_text())
        snippet_preview = _clean_text(snippet_tag.get_text()) if snippet_tag else ""
        reliability = source_filter.score_source(url)
        if not source_filter.is_source_allowed(url):
            continue
        article_preview = _fetch_article_preview(url)
        snippet = _extract_snippet(article_preview or snippet_preview, query)
        evidences.append(
            Evidence(title=title, url=url, snippet=snippet or snippet_preview, reliability=reliability)
        )
        if len(evidences) >= max_results:
            break

    return evidences


def summarize_url(url: str) -> str:
    """Fetch minimal text from a provided URL to aid claim context."""

    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.title.string.strip() if soup.title else ""
        first_paragraph = soup.find("p")
        body = first_paragraph.get_text(strip=True) if first_paragraph else ""
        return _clean_text(f"{title}. {body}")
    except Exception as exc:
        logger.debug("Failed to summarize URL %s: %s", url, exc)
        return ""
