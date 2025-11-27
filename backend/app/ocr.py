"""
OCR module for extracting text from images.
Supports PaddleOCR (primary) and Tesseract (fallback).
"""

import logging
from typing import Optional
from io import BytesIO
from PIL import Image
import sys

from app.config import settings

logger = logging.getLogger(__name__)

# Global OCR engine instance (lazy loaded)
_ocr_engine = None
_ocr_type = None


def _initialize_paddleocr():
    """Initialize PaddleOCR engine."""
    try:
        from paddleocr import PaddleOCR
        
        logger.info("Initializing PaddleOCR...")
        ocr = PaddleOCR(
            use_angle_cls=True,
            lang='en',
            use_gpu=settings.use_gpu,
            show_log=False
        )
        logger.info("PaddleOCR initialized successfully")
        return ocr, "paddleocr"
    except Exception as e:
        logger.warning(f"Failed to initialize PaddleOCR: {e}")
        return None, None


def _initialize_tesseract():
    """Initialize Tesseract OCR engine."""
    try:
        import pytesseract
        
        logger.info("Initializing Tesseract...")
        # Test if tesseract is available
        pytesseract.get_tesseract_version()
        logger.info("Tesseract initialized successfully")
        return pytesseract, "tesseract"
    except Exception as e:
        logger.warning(f"Failed to initialize Tesseract: {e}")
        return None, None


def get_ocr_engine():
    """
    Get or initialize the OCR engine.
    Tries PaddleOCR first, falls back to Tesseract.
    
    Returns:
        tuple: (ocr_engine, engine_type)
    """
    global _ocr_engine, _ocr_type
    
    if _ocr_engine is not None:
        return _ocr_engine, _ocr_type
    
    # Try PaddleOCR first
    if settings.ocr_engine == "paddleocr":
        _ocr_engine, _ocr_type = _initialize_paddleocr()
        if _ocr_engine is not None:
            return _ocr_engine, _ocr_type
    
    # Fall back to Tesseract
    _ocr_engine, _ocr_type = _initialize_tesseract()
    if _ocr_engine is not None:
        return _ocr_engine, _ocr_type
    
    # If both failed
    logger.error("No OCR engine available!")
    return None, None


def extract_text_from_image(image_bytes: bytes) -> str:
    """
    Extract text from an image using OCR.
    
    Args:
        image_bytes: Image file as bytes
        
    Returns:
        str: Extracted text
        
    Raises:
        ValueError: If image is invalid or OCR fails
        RuntimeError: If no OCR engine is available
    """
    ocr_engine, engine_type = get_ocr_engine()
    
    if ocr_engine is None:
        raise RuntimeError(
            "No OCR engine available. Please install PaddleOCR or Tesseract.\n"
            "PaddleOCR: pip install paddleocr\n"
            "Tesseract: Download from https://github.com/tesseract-ocr/tesseract"
        )
    
    try:
        # Load image
        image = Image.open(BytesIO(image_bytes))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Extract text based on engine type
        if engine_type == "paddleocr":
            extracted_text = _extract_with_paddleocr(ocr_engine, image)
        elif engine_type == "tesseract":
            extracted_text = _extract_with_tesseract(ocr_engine, image)
        else:
            raise RuntimeError(f"Unknown OCR engine type: {engine_type}")
        
        # Clean and validate extracted text
        extracted_text = extracted_text.strip()
        
        if not extracted_text:
            raise ValueError("No text could be extracted from the image")
        
        logger.info(f"Successfully extracted {len(extracted_text)} characters using {engine_type}")
        return extracted_text
        
    except Exception as e:
        logger.error(f"OCR extraction failed: {e}")
        raise ValueError(f"Failed to extract text from image: {str(e)}")


def _extract_with_paddleocr(ocr_engine, image) -> str:
    """Extract text using PaddleOCR."""
    import numpy as np
    
    # Convert PIL Image to numpy array
    img_array = np.array(image)
    
    # Run OCR
    result = ocr_engine.ocr(img_array, cls=True)
    
    if not result or not result[0]:
        return ""
    
    # Extract text from results
    text_lines = []
    for line in result[0]:
        if line and len(line) >= 2:
            text = line[1][0]  # Get the text part
            text_lines.append(text)
    
    return " ".join(text_lines)


def _extract_with_tesseract(ocr_engine, image) -> str:
    """Extract text using Tesseract."""
    text = ocr_engine.image_to_string(image, lang='eng')
    return text


def test_ocr():
    """Test OCR functionality (for debugging)."""
    ocr_engine, engine_type = get_ocr_engine()
    
    if ocr_engine is None:
        print("❌ No OCR engine available")
        return False
    
    print(f"✓ OCR engine available: {engine_type}")
    return True


if __name__ == "__main__":
    # Test OCR availability
    test_ocr()
