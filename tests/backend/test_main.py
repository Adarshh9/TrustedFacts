"""Integration-focused tests for the FastAPI pipeline."""
from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main
from app.serp_scraper import Evidence


@pytest.fixture()
def api_client(monkeypatch):
    """Provide a TestClient with external dependencies stubbed out."""

    ctx = SimpleNamespace()
    ctx.fact_response = None
    ctx.serp_results = []
    ctx.model_response = {"verdict": "Uncertain", "confidence": 0.5, "details": []}
    ctx.ocr_text = None
    ctx.received_query = None
    ctx.last_snippets = None

    async def fake_fact_check(*args, **kwargs):  # noqa: ARG001
        return ctx.fact_response

    def fake_serp(query, max_results):  # noqa: ARG001
        ctx.received_query = query
        return ctx.serp_results

    async def fake_ocr(file):  # noqa: ARG001
        return ctx.ocr_text

    class DummyVerifier:
        def verify(self, claim, snippets):
            ctx.last_snippets = snippets
            ctx.last_claim = claim
            return ctx.model_response

    def fake_get_verifier():
        return DummyVerifier()

    monkeypatch.setattr(main.fact_check, "search_fact_check", fake_fact_check)
    monkeypatch.setattr(main.serp_scraper, "search_claim", fake_serp)
    monkeypatch.setattr(main.ocr, "extract_text_from_upload", fake_ocr)
    monkeypatch.setattr(main, "get_verifier", fake_get_verifier)

    with TestClient(main.app) as client:
        yield client, ctx


def test_analyze_claim_prefers_fact_check(api_client):
    client, ctx = api_client

    ctx.fact_response = {
        "text": "The WHO declared COVID-19 no longer a pandemic",
        "title": "WHO update",
        "publisher": "who.int",
        "reviewUrl": "https://www.who.int",
        "textualRating": "True",
    }
    ctx.serp_results = [
        Evidence(
            title="WHO press release",
            url="https://www.who.int/news",
            snippet="WHO confirmed ...",
            reliability=0.94,
        )
    ]
    ctx.model_response = {
        "verdict": "False",
        "confidence": 0.22,
        "details": [{"snippet": "WHO confirmed ...", "entailment": 0.3, "contradiction": 0.4}],
    }

    response = client.post(
        "/api/claims/analyze",
        data={"claim_text": "WHO update"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["verdict"] == "True"
    assert pytest.approx(payload["confidence"], 0.01) == 0.95
    assert payload["evidence"][0]["fromFactCheck"] is True
    assert ctx.received_query == "WHO update"
    assert ctx.last_snippets == ["WHO confirmed ..."]


def test_analyze_claim_uses_model_when_fact_check_absent(api_client):
    client, ctx = api_client

    ctx.fact_response = None
    ctx.serp_results = [
        Evidence(
            title="Reuters coverage",
            url="https://www.reuters.com/...",
            snippet="Reuters reports that the claim is inaccurate.",
            reliability=0.95,
        ),
        Evidence(
            title="AP explainer",
            url="https://apnews.com/...",
            snippet="AP investigation contradicts the viral post.",
            reliability=0.92,
        ),
    ]
    ctx.model_response = {
        "verdict": "False",
        "confidence": 0.78,
        "details": [
            {
                "snippet": "Reuters reports that the claim is inaccurate.",
                "entailment": 0.1,
                "contradiction": 0.8,
            },
            {
                "snippet": "AP investigation contradicts the viral post.",
                "entailment": 0.05,
                "contradiction": 0.7,
            },
        ],
    }

    response = client.post(
        "/api/claims/analyze",
        data={"claim_text": "Breaking rumour"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["verdict"] == "False"
    assert pytest.approx(payload["confidence"], 0.01) == 0.78
    assert payload["evidence"][0]["entailmentScore"] == 0.1
    assert payload["evidence"][1]["contradictionScore"] == 0.7


def test_analyze_claim_requires_information(api_client):
    client, _ = api_client

    response = client.post(
        "/api/claims/analyze",
        data={},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "No claim content supplied."
