"""FastAPI backend for the TrustedFact application."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import AnyUrl, BaseModel, Field

from . import fact_check, ocr, serp_scraper, source_filter
from .config import get_settings
from .model_inference import get_verifier

logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(title="TrustedFact API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

RATING_VERDICT_MAP = {
    "true": "True",
    "mostly true": "True",
    "half true": "Uncertain",
    "partly false": "Uncertain",
    "misleading": "False",
    "false": "False",
    "pants on fire": "False",
}

RATING_CONFIDENCE_MAP = {
    "true": 0.95,
    "mostly true": 0.85,
    "half true": 0.65,
    "partly false": 0.45,
    "misleading": 0.35,
    "false": 0.15,
    "pants on fire": 0.1,
}


class EvidenceItem(BaseModel):
    title: Optional[str]
    source: Optional[str]
    url: Optional[AnyUrl]
    snippet: Optional[str]
    reliability: float = 0.6
    entailmentScore: Optional[float] = Field(default=None, description="Model entailment score")
    contradictionScore: Optional[float] = Field(default=None, description="Model contradiction score")
    fromFactCheck: bool = False


class ClaimResponse(BaseModel):
    requestId: str
    claim: str
    verdict: str
    confidence: float
    evidence: List[EvidenceItem]
    timestamp: datetime
    notes: Optional[str]


@app.on_event("startup")
async def configure_logging() -> None:
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
    logger.info("TrustedFact backend ready.")
    # Prime model early to avoid first-request latency.
    get_verifier()


@app.get("/api/health")
async def health_check() -> dict:
    return {"status": "ok", "timestamp": datetime.now(timezone.utc)}


def _normalize_claim(parts: List[str]) -> str:
    return " ".join(part.strip() for part in parts if part).strip()


@app.post("/api/claims/analyze", response_model=ClaimResponse)
async def analyze_claim(
    claim_text: Optional[str] = Form(default=None),
    claim_url: Optional[str] = Form(default=None),
    image: Optional[UploadFile] = File(default=None),
) -> ClaimResponse:
    claim_sources: List[str] = []
    if claim_text:
        claim_sources.append(claim_text)

    if claim_url:
        url_excerpt = serp_scraper.summarize_url(claim_url)
        if url_excerpt:
            claim_sources.append(url_excerpt)

    if image and settings.enable_ocr:
        ocr_text = await ocr.extract_text_from_upload(image)
        if ocr_text:
            claim_sources.append(ocr_text)

    normalized_claim = _normalize_claim(claim_sources)
    if not normalized_claim:
        raise HTTPException(status_code=400, detail="No claim content supplied.")

    request_id = str(uuid.uuid4())
    logger.info("Processing claim %s", request_id)

    factcheck_result = await fact_check.search_fact_check(
        normalized_claim,
        api_key=settings.fact_check_api_key,
        language=settings.fact_check_language,
        publisher_filter=settings.fact_check_publisher_filter,
        max_results=settings.fact_check_max_results,
    )

    serp_evidence = serp_scraper.search_claim(normalized_claim, settings.serp_max_results)
    verifier = get_verifier()
    snippets_for_model = [e.snippet for e in serp_evidence if e.snippet]
    model_result = verifier.verify(normalized_claim, snippets_for_model)

    evidence_payload: List[EvidenceItem] = []

    details_iter = iter(model_result.get("details", []))
    for evidence in serp_evidence:
        entail = None
        contradiction = None
        if evidence.snippet:
            try:
                detail = next(details_iter)
                entail = round(detail.get("entailment", 0.0), 3)
                contradiction = round(detail.get("contradiction", 0.0), 3)
            except StopIteration:
                entail = contradiction = None
        evidence_payload.append(
            EvidenceItem(
                title=evidence.title,
                source=source_filter.normalize_domain(evidence.url),
                url=evidence.url,
                snippet=evidence.snippet,
                reliability=evidence.reliability,
                entailmentScore=entail,
                contradictionScore=contradiction,
            )
        )

    verdict = model_result.get("verdict", "Uncertain")
    confidence = model_result.get("confidence", 0.5)
    notes = "Model-based assessment"

    if factcheck_result:
        rating = (factcheck_result.get("textualRating") or "").lower()
        verdict = RATING_VERDICT_MAP.get(rating, verdict)
        confidence = RATING_CONFIDENCE_MAP.get(rating, confidence)
        evidence_payload.insert(
            0,
            EvidenceItem(
                title=factcheck_result.get("title"),
                source=factcheck_result.get("publisher"),
                url=factcheck_result.get("reviewUrl"),
                snippet=factcheck_result.get("text"),
                reliability=source_filter.score_source(factcheck_result.get("reviewUrl", "")),
                entailmentScore=None,
                contradictionScore=None,
                fromFactCheck=True,
            ),
        )
        notes = "Google Fact Check verdict"

    response = ClaimResponse(
        requestId=request_id,
        claim=normalized_claim,
        verdict=verdict,
        confidence=round(float(confidence), 3),
        evidence=evidence_payload,
        timestamp=datetime.now(timezone.utc),
        notes=notes,
    )
    return response
