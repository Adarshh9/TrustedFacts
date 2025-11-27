"""
Local ML model inference using HuggingFace Transformers.
Uses small NLI models for claim verification.
"""

import logging
from typing import Optional, Tuple
import torch

from app.config import settings
from app.models import VerdictType

logger = logging.getLogger(__name__)

# Global model instance (lazy loaded)
_nli_pipeline = None


def load_model():
    """
    Load NLI model for zero-shot classification.
    Uses DistilBERT-MNLI by default.
    
    Returns:
        transformers.Pipeline: NLI pipeline
    """
    global _nli_pipeline
    
    if _nli_pipeline is not None:
        return _nli_pipeline
    
    try:
        from transformers import pipeline
        
        logger.info(f"Loading NLI model: {settings.nli_model_name}")
        
        # Determine device
        device = 0 if settings.use_gpu and torch.cuda.is_available() else -1
        
        if device == 0:
            logger.info("Using GPU for inference")
        else:
            logger.info("Using CPU for inference")
        
        # Load zero-shot classification pipeline
        _nli_pipeline = pipeline(
            "zero-shot-classification",
            model=settings.nli_model_name,
            device=device
        )
        
        logger.info("Model loaded successfully")
        return _nli_pipeline
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise RuntimeError(f"Could not load NLI model: {e}")


def verify_claim_with_evidence(claim: str, evidence: str) -> Tuple[VerdictType, float]:
    """
    Verify a claim against evidence using NLI model.
    
    Args:
        claim: Claim statement to verify
        evidence: Evidence text to compare against
        
    Returns:
        tuple: (verdict, confidence)
    """
    try:
        pipeline = load_model()
        
        # Define candidate labels for zero-shot classification
        candidate_labels = ["true", "false", "uncertain"]
        
        # Combine claim and evidence
        text = f"Claim: {claim}\nEvidence: {evidence}"
        
        logger.info(f"Running NLI inference on claim: {claim[:100]}...")
        
        # Run inference
        result = pipeline(
            text,
            candidate_labels=candidate_labels,
            multi_label=False
        )
        
        # Extract top prediction
        top_label = result['labels'][0]
        top_score = result['scores'][0]
        
        # Map to VerdictType
        verdict_map = {
            'true': VerdictType.TRUE,
            'false': VerdictType.FALSE,
            'uncertain': VerdictType.UNCERTAIN
        }
        
        verdict = verdict_map.get(top_label, VerdictType.UNVERIFIABLE)
        
        # Adjust confidence based on score
        # If score is low, reduce confidence in the verdict
        if top_score < 0.5:
            verdict = VerdictType.UNCERTAIN
            confidence = top_score
        else:
            confidence = top_score
        
        logger.info(f"Model verdict: {verdict}, confidence: {confidence:.3f}")
        
        return verdict, confidence
        
    except Exception as e:
        logger.error(f"Model inference failed: {e}")
        return VerdictType.UNVERIFIABLE, 0.0


def verify_claim_standalone(claim: str) -> Tuple[VerdictType, float]:
    """
    Verify a claim without specific evidence.
    Uses common knowledge and pattern recognition.
    
    Args:
        claim: Claim statement to verify
        
    Returns:
        tuple: (verdict, confidence)
    """
    try:
        pipeline = load_model()
        
        # Define more nuanced labels
        candidate_labels = [
            "factual and verified statement",
            "false or misleading information",
            "opinion or unverifiable claim"
        ]
        
        logger.info(f"Running standalone verification: {claim[:100]}...")
        
        result = pipeline(
            claim,
            candidate_labels=candidate_labels,
            multi_label=False
        )
        
        top_label = result['labels'][0]
        top_score = result['scores'][0]
        
        # Map to verdict
        if "factual" in top_label:
            verdict = VerdictType.TRUE
        elif "false" in top_label:
            verdict = VerdictType.FALSE
        else:
            verdict = VerdictType.UNCERTAIN
        
        # Lower confidence for standalone verification
        confidence = top_score * 0.7
        
        logger.info(f"Standalone verdict: {verdict}, confidence: {confidence:.3f}")
        
        return verdict, confidence
        
    except Exception as e:
        logger.error(f"Standalone verification failed: {e}")
        return VerdictType.UNVERIFIABLE, 0.0


def combine_evidence_verdicts(
    evidence_verdicts: list[Tuple[VerdictType, float]]
) -> Tuple[VerdictType, float]:
    """
    Combine multiple evidence-based verdicts into one.
    
    Args:
        evidence_verdicts: List of (verdict, confidence) tuples
        
    Returns:
        tuple: Combined (verdict, confidence)
    """
    if not evidence_verdicts:
        return VerdictType.UNVERIFIABLE, 0.0
    
    # Count verdicts with weighted voting
    verdict_scores = {
        VerdictType.TRUE: 0.0,
        VerdictType.FALSE: 0.0,
        VerdictType.UNCERTAIN: 0.0,
        VerdictType.UNVERIFIABLE: 0.0
    }
    
    total_weight = 0.0
    
    for verdict, confidence in evidence_verdicts:
        verdict_scores[verdict] += confidence
        total_weight += confidence
    
    # Find verdict with highest score
    if total_weight == 0:
        return VerdictType.UNVERIFIABLE, 0.0
    
    max_verdict = max(verdict_scores.items(), key=lambda x: x[1])
    final_verdict = max_verdict[0]
    
    # Calculate final confidence
    final_confidence = max_verdict[1] / total_weight
    
    # Adjust confidence based on consensus
    num_supporting = sum(1 for v, _ in evidence_verdicts if v == final_verdict)
    consensus_factor = num_supporting / len(evidence_verdicts)
    final_confidence = final_confidence * (0.5 + 0.5 * consensus_factor)
    
    logger.info(
        f"Combined {len(evidence_verdicts)} verdicts: "
        f"{final_verdict} with {final_confidence:.3f} confidence"
    )
    
    return final_verdict, min(final_confidence, 0.95)


if __name__ == "__main__":
    # Test model loading and inference
    print("Testing NLI model...\n")
    
    test_claim = "The Earth orbits the Sun"
    test_evidence = "Astronomical observations confirm that Earth revolves around the Sun in an elliptical orbit."
    
    verdict, confidence = verify_claim_with_evidence(test_claim, test_evidence)
    
    print(f"Claim: {test_claim}")
    print(f"Evidence: {test_evidence}")
    print(f"Verdict: {verdict}")
    print(f"Confidence: {confidence:.3f}")
