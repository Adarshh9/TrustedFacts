"""
Configuration management for TrustedFact backend.
Loads environment variables and defines application settings.
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    google_fact_check_api_key: Optional[str] = None
    
    # Model Configuration
    nli_model_name: str = "typeform/distilbert-base-uncased-mnli"
    model_cache_dir: str = "./models"
    use_gpu: bool = False
    
    # OCR Configuration
    ocr_engine: str = "paddleocr"  # Options: "paddleocr", "tesseract"
    
    # Web Scraping Configuration
    max_search_results: int = 3
    scraping_timeout: int = 10
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    # Credible Sources Whitelist
    credible_domains: List[str] = [
        # News Organizations
        "reuters.com", "apnews.com", "bbc.com", "npr.org", "cbsnews.com",
        "nytimes.com", "washingtonpost.com", "theguardian.com", "aljazeera.com",
        # Government & Health
        "who.int", "cdc.gov", "pib.gov.in", "nih.gov", "fda.gov", "gov.uk",
        # Academic & Scientific
        "ncbi.nlm.nih.gov", "nature.com", "sciencedirect.com", "springer.com",
        "ieee.org", "arxiv.org", "pubmed.gov",
        # Fact-Checking Organizations
        "snopes.com", "factcheck.org", "politifact.com", "fullfact.org",
        "africacheck.org", "checkyourfact.com"
    ]
    
    # API Rate Limits
    fact_check_api_timeout: int = 5
    max_retries: int = 3
    
    # Application Settings
    app_name: str = "TrustedFact"
    app_version: str = "1.0.0"
    debug: bool = False
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
