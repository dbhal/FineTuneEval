import json
import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.llm_judge import judge_single_response


@pytest.mark.asyncio
async def test_judge_parses_valid_response():
    mock_message = MagicMock()
    mock_message.content = json.dumps({
        "helpfulness": 4, "accuracy": 5, "tone": 4,
        "reasoning": "Good response with accurate information."
    })
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    mock_client = AsyncMock()
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)

    result = await judge_single_response("test input", "test ref", "test output", mock_client)
    assert result["helpfulness"] == 4
    assert result["accuracy"] == 5
    assert result["tone"] == 4
    assert result["overall"] == 4.33


@pytest.mark.asyncio
async def test_judge_clamps_scores():
    mock_message = MagicMock()
    mock_message.content = json.dumps({
        "helpfulness": 10, "accuracy": -1, "tone": 3,
        "reasoning": "Test clamping."
    })
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    mock_client = AsyncMock()
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)

    result = await judge_single_response("input", "ref", "output", mock_client)
    assert result["helpfulness"] == 5
    assert result["accuracy"] == 1


@pytest.mark.asyncio
async def test_judge_fallback_on_bad_json():
    mock_message = MagicMock()
    mock_message.content = "This is not valid JSON"
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    mock_client = AsyncMock()
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)

    result = await judge_single_response("input", "ref", "output", mock_client)
    assert result["helpfulness"] == 3
    assert result["overall"] == 3.0
