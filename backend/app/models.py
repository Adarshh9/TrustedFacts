"""
Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class InputType(str, Enum):
    """Type of claim input."""
    TEXT = "text"
    URL = "url"
    IMAGE = "image"


class VerdictType(str, Enum):
    """Possible fact-check verdicts."""
    TRUE = "True"
    FALSE = "False"
    UNCERTAIN = "Uncertain"
    UNVERIFIABLE = "Unverifiable"


class ClaimRequest(BaseModel):
    """Request model for claim verification."""
    claim: Optional[str] = Field(None, max_length=5000, description="Text claim to verify")
    url: Optional[str] = Field(None, max_length=2000, description="URL containing claim")
    
    @field_validator('claim')
    @classmethod
    def validate_claim(cls, v):
        if v and len(v.strip()) < 10:
            raise ValueError("Claim must be at least 10 characters long")
        return v.strip() if v else v
    
    @field_validator('url')
    @classmethod
    def validate_url(cls, v):
        if v and not (v.startswith('http://') or v.startswith('https://')):
            raise ValueError("URL must start with http:// or https://")
        return v


class Source(BaseModel):
    """Evidence source metadata."""
    title: str = Field(..., description="Source title or headline")
    url: str = Field(..., description="Source URL")
    domain: str = Field(..., description="Source domain")
    reliability_score: float = Field(..., ge=0.0, le=1.0, description="Source credibility score (0-1)")
    snippet: Optional[str] = Field(None, max_length=500, description="Evidence snippet from source")
    publisher: Optional[str] = Field(None, description="Publisher name")


class VerificationResponse(BaseModel):
    """Response model for claim verification."""
    claim: str = Field(..., description="Original or extracted claim")
    verdict: VerdictType = Field(..., description="Fact-check verdict")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    sources: List[Source] = Field(default_factory=list, description="Evidence sources")
    methodology: str = Field(..., description="Verification method used")
    timestamp: datetime = Field(default_factory=datetime.now, description="Verification timestamp")
    input_type: InputType = Field(..., description="Type of input provided")
    api_used: bool = Field(default=False, description="Whether Fact Check API was used")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class EvidenceSnippet(BaseModel):
    """Extracted evidence snippet from web scraping."""
    text: str = Field(..., max_length=1000, description="Snippet text")
    url: str = Field(..., description="Source URL")
    title: Optional[str] = Field(None, description="Article title")
    
    
class FactCheckResult(BaseModel):
    """Result from Google Fact Check API."""
    verdict: Optional[VerdictType] = None
    sources: List[Source] = Field(default_factory=list)
    confidence: float = 0.0
    api_used: bool = False


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    app_name: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
