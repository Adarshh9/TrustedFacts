"""Lightweight claim verification using a small HuggingFace model."""
from __future__ import annotations

import logging
from functools import lru_cache
from statistics import mean
from typing import Dict, List, Optional

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from .config import get_settings

logger = logging.getLogger(__name__)

LABEL_MAPPING = {0: "contradiction", 1: "entailment", 2: "neutral"}


class ClaimVerifier:
    """Wrap a compact NLI model to score claim veracity."""

    def __init__(self, model_name: Optional[str] = None) -> None:
        settings = get_settings()
        model_to_use = model_name or settings.huggingface_model_name
        logger.info("Loading HuggingFace model: %s", model_to_use)
        self.tokenizer = AutoTokenizer.from_pretrained(model_to_use)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_to_use)
        self.device = 0 if torch.cuda.is_available() else -1
        if self.device >= 0:
            self.model.to(self.device)

    def score_pair(self, evidence: str, claim: str) -> Dict[str, float]:
        """Return entailment/contradiction probabilities for one pair."""

        inputs = self.tokenizer(
            evidence,
            claim,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors="pt",
        )
        if self.device >= 0:
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = self.model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1).cpu().tolist()[0]
        return {LABEL_MAPPING[i]: probs[i] for i in range(len(probs))}

    def verify(self, claim: str, evidences: List[str]) -> Dict[str, float | str]:
        """Aggregate entailment scores to produce a verdict."""

        if not evidences:
            return {"verdict": "Uncertain", "confidence": 0.5}

        entailment_scores = []
        contradiction_scores = []
        detailed = []
        for snippet in evidences:
            probs = self.score_pair(snippet, claim)
            entailment_scores.append(probs.get("entailment", 0.0))
            contradiction_scores.append(probs.get("contradiction", 0.0))
            detailed.append({"snippet": snippet, **probs})

        entail = mean(entailment_scores)
        contra = mean(contradiction_scores)
        score = entail - contra
        if score > 0.25:
            verdict = "True"
        elif score < -0.25:
            verdict = "False"
        else:
            verdict = "Uncertain"

        confidence = max(entail, 1 - contra)
        return {
            "verdict": verdict,
            "confidence": round(float(confidence), 3),
            "average_entailment": round(float(entail), 3),
            "average_contradiction": round(float(contra), 3),
            "details": detailed,
        }


@lru_cache(maxsize=1)
def get_verifier() -> ClaimVerifier:
    """Return singleton verifier instance."""

    return ClaimVerifier()
