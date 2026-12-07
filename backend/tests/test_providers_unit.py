from unittest.mock import MagicMock, patch
from app.integrations.providers import EvidenceRetriever, LLMExplanationAdapter


def test_google_factcheck_adapter_parses_claim_reviews():
    retriever = EvidenceRetriever()
    retriever.settings = MagicMock(
        GOOGLE_FACTCHECK_API_KEY="fake-key",
        SEARCH_API_KEY="",
        SEARCH_API_ENGINE_ID="",
    )
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {
        "claims": [
            {
                "text": "Sample claim",
                "claimReview": [
                    {
                        "url": "https://factcheck.example.org/check-1",
                        "title": "Fact Check Review",
                        "textualRating": "False",
                        "reviewDate": "2024-08-01",
                        "publisher": {"name": "ExampleFactCheck"},
                    }
                ],
            }
        ]
    }
    mock_client = MagicMock()
    mock_client.__enter__.return_value.get.return_value = mock_resp

    with patch("app.integrations.providers.httpx.Client", return_value=mock_client):
        hits = retriever._query_google_factcheck("Sample claim")
    assert len(hits) == 1
    assert hits[0].stance_hint == "contradicting"
    assert hits[0].publisher == "ExampleFactCheck"


def test_llm_adapter_falls_back_gracefully_when_unconfigured():
    adapter = LLMExplanationAdapter()
    adapter.settings = MagicMock(LLM_API_KEY="")
    assert adapter.is_configured is False
    assert adapter.answer_followup("claim", "TRUE", [], "why?") is None
