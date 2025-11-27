"""
TrustedFact - Main FastAPI Application
Fact-checking web application with evidence retrieval and ML-based verification.
"""

import logging
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
from typing import Optional
import traceback

from app.config import settings
from app.models import (
    ClaimRequest,
    VerificationResponse,
    HealthResponse,
    Source,
    VerdictType,
    InputType
)
from app.ocr import extract_text_from_image
from app.fact_check import query_fact_check_api
from app.serp_scraper import gather_evidence_for_claim
from app.model_inference import (
    verify_claim_with_evidence,
    verify_claim_standalone,
    combine_evidence_verdicts
)
from app.source_filter import get_source_score, extract_domain

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Automated fact-checking service with evidence retrieval"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information."""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "description": "Automated fact-checking API",
        "endpoints": {
            "health": "/health",
            "verify": "/verify (POST)"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        version=settings.app_version
    )


@app.post("/verify", response_model=VerificationResponse)
async def verify_claim(
    claim: Optional[str] = Form(None),
    url: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
):
    """
    Verify a claim from text, URL, or image.
    
    Args:
        claim: Text claim to verify
        url: URL containing claim
        image: Image file with text claim
        
    Returns:
        VerificationResponse: Verification result with verdict, confidence, and sources
    """
    try:
        logger.info("=" * 80)
        logger.info("NEW VERIFICATION REQUEST")
        logger.info("=" * 80)
        
        # Determine input type and extract claim
        extracted_claim, input_type = await _extract_claim(claim, url, image)
        
        if not extracted_claim:
            raise HTTPException(
                status_code=400,
                detail="No valid claim provided. Please submit text, URL, or image."
            )
        
        logger.info(f"Input Type: {input_type}")
        logger.info(f"Extracted Claim: {extracted_claim[:200]}")
        
        # Step 1: Try Google Fact Check API
        fact_check_result = query_fact_check_api(extracted_claim)
        
        if fact_check_result.api_used and fact_check_result.verdict:
            logger.info("✓ Using Fact Check API result")
            return VerificationResponse(
                claim=extracted_claim,
                verdict=fact_check_result.verdict,
                confidence=fact_check_result.confidence,
                sources=fact_check_result.sources,
                methodology="Google Fact Check API",
                input_type=input_type,
                api_used=True
            )
        
        # Step 2: Web scraping + Local ML model
        logger.info("Fact Check API unavailable, using web scraping + ML model")
        
        evidence_snippets = gather_evidence_for_claim(extracted_claim)
        
        if not evidence_snippets:
            logger.warning("No evidence found, using standalone model verification")
            verdict, confidence = verify_claim_standalone(extracted_claim)
            
            return VerificationResponse(
                claim=extracted_claim,
                verdict=verdict,
                confidence=confidence,
                sources=[],
                methodology="Local ML Model (No Evidence)",
                input_type=input_type,
                api_used=False
            )
        
        # Step 3: Verify claim against each evidence snippet
        evidence_verdicts = []
        sources = []
        
        for evidence in evidence_snippets:
            verdict, confidence = verify_claim_with_evidence(
                extracted_claim,
                evidence.text
            )
            evidence_verdicts.append((verdict, confidence))
            
            # Create source object
            domain = extract_domain(evidence.url)
            source = Source(
                title=evidence.title or domain,
                url=evidence.url,
                domain=domain,
                reliability_score=get_source_score(evidence.url),
                snippet=evidence.text[:300],
                publisher=domain
            )
            sources.append(source)
        
        # Step 4: Combine verdicts
        final_verdict, final_confidence = combine_evidence_verdicts(evidence_verdicts)
        
        # Adjust confidence based on source reliability
        avg_reliability = sum(s.reliability_score for s in sources) / len(sources)
        final_confidence = final_confidence * (0.5 + 0.5 * avg_reliability)
        
        logger.info(f"✓ Final Verdict: {final_verdict} (confidence: {final_confidence:.3f})")
        logger.info(f"✓ Sources: {len(sources)}")
        
        return VerificationResponse(
            claim=extracted_claim,
            verdict=final_verdict,
            confidence=min(final_confidence, 0.95),
            sources=sources,
            methodology="Web Scraping + Local ML Model",
            input_type=input_type,
            api_used=False
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Verification failed: {str(e)}"
        )


async def _extract_claim(
    claim: Optional[str],
    url: Optional[str],
    image: Optional[UploadFile]
) -> tuple[Optional[str], InputType]:
    """
    Extract claim from various input types.
    
    Returns:
        tuple: (extracted_claim, input_type)
    """
    # Priority: text > image > url
    
    if claim and claim.strip():
        return claim.strip(), InputType.TEXT
    
    if image:
        try:
            logger.info(f"Processing image: {image.filename}")
            image_bytes = await image.read()
            
            if not image_bytes:
                raise ValueError("Empty image file")
            
            extracted_text = extract_text_from_image(image_bytes)
            logger.info(f"Extracted {len(extracted_text)} chars from image")
            
            return extracted_text, InputType.IMAGE
            
        except Exception as e:
            logger.error(f"Image OCR failed: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to extract text from image: {str(e)}"
            )
    
    if url:
        try:
            logger.info(f"Processing URL: {url}")
            import requests
            from bs4 import BeautifulSoup
            
            response = requests.get(
                url,
                headers={'User-Agent': settings.user_agent},
                timeout=10
            )
            
            if response.status_code != 200:
                raise ValueError(f"HTTP {response.status_code}")
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to extract main claim/title
            # Priority: <h1>, <title>, first <p>
            claim_text = None
            
            h1 = soup.find('h1')
            if h1:
                claim_text = h1.get_text().strip()
            
            if not claim_text:
                title = soup.find('title')
                if title:
                    claim_text = title.get_text().strip()
            
            if not claim_text:
                p = soup.find('p')
                if p:
                    claim_text = p.get_text().strip()
            
            if claim_text and len(claim_text) > 10:
                return claim_text, InputType.URL
            else:
                raise ValueError("Could not extract meaningful claim from URL")
                
        except Exception as e:
            logger.error(f"URL processing failed: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Failed to extract claim from URL: {str(e)}"
            )
    
    return None, InputType.TEXT


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    logger.error(traceback.format_exc())
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.debug else "An unexpected error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Debug mode: {settings.debug}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
