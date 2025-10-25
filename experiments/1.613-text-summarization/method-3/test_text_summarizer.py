"""
Test suite for TextSummarizer - Method 3: Pure TDD

Following RED-GREEN-REFACTOR cycle:
1. Write failing tests FIRST (this file)
2. Implement minimal code to pass tests
3. Refactor for quality

Test coverage:
- Basic summarization functionality
- Different summary styles (concise, detailed, bullet_points)
- Parameter validation (max_words, style, temperature)
- Error handling (empty text, LLM failures, timeout)
- Edge cases (short text, long text, special characters)
- Return value structure and calculations
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from text_summarizer import TextSummarizer


# ==============================================================================
# FIXTURE: Sample Texts for Testing
# ==============================================================================

@pytest.fixture
def sample_text():
    """Standard length text for most tests."""
    return """
    Artificial intelligence has made remarkable progress in recent years.
    Machine learning algorithms can now perform tasks that were once thought
    to require human intelligence, such as image recognition, natural language
    processing, and game playing. Deep learning, a subset of machine learning,
    has been particularly successful. However, challenges remain, including
    the need for large amounts of training data, computational resources,
    and concerns about bias and interpretability.
    """


@pytest.fixture
def short_text():
    """Text shorter than typical max_words."""
    return "AI is advancing rapidly."


@pytest.fixture
def long_text():
    """Very long text to test performance."""
    return " ".join(["This is sentence number {}.".format(i) for i in range(1000)])


@pytest.fixture
def mock_ollama_response():
    """Mock successful ollama response."""
    return {
        "message": {
            "content": "AI has advanced through machine learning and deep learning, achieving image recognition and language processing. Challenges include data requirements and bias concerns."
        }
    }


# ==============================================================================
# TEST GROUP 1: Initialization Tests
# ==============================================================================

class TestTextSummarizerInit:
    """Test TextSummarizer initialization."""

    @patch('text_summarizer.ollama')
    def test_init_default_model(self, mock_ollama):
        """Test initialization with default model."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()
        assert summarizer.model == "llama3.2"

    @patch('text_summarizer.ollama')
    def test_init_custom_model(self, mock_ollama):
        """Test initialization with custom model."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.1:latest"}]}
        summarizer = TextSummarizer(model="llama3.1")
        assert summarizer.model == "llama3.1"

    @patch('text_summarizer.ollama')
    def test_init_verifies_ollama_running(self, mock_ollama):
        """Test that initialization checks if ollama is running."""
        # Simulate ollama not running
        mock_ollama.list.side_effect = Exception("Connection refused")

        with pytest.raises(RuntimeError) as exc_info:
            TextSummarizer()

        assert "ollama service not running" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_init_verifies_model_available(self, mock_ollama):
        """Test that initialization checks if model is available."""
        # Mock ollama is running but model not found
        mock_ollama.list.return_value = {"models": [{"name": "other-model:latest"}]}

        with pytest.raises(RuntimeError) as exc_info:
            TextSummarizer(model="llama3.2")

        assert "model" in str(exc_info.value).lower()
        assert "not found" in str(exc_info.value).lower()


# ==============================================================================
# TEST GROUP 2: Basic Summarization Tests
# ==============================================================================

class TestBasicSummarization:
    """Test basic summarization functionality."""

    @patch('text_summarizer.ollama')
    def test_summarize_returns_dict(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that summarize returns a dictionary."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text)

        assert isinstance(result, dict)

    @patch('text_summarizer.ollama')
    def test_summarize_has_required_keys(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that result contains all required keys."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text)

        assert "summary" in result
        assert "word_count" in result
        assert "compression_ratio" in result
        assert "model" in result
        assert "style" in result

    @patch('text_summarizer.ollama')
    def test_summarize_word_count_accurate(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that word_count accurately reflects summary words."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text)

        actual_word_count = len(result["summary"].split())
        assert result["word_count"] == actual_word_count

    @patch('text_summarizer.ollama')
    def test_summarize_compression_ratio_calculated(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that compression_ratio is correctly calculated."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text)

        original_words = len(sample_text.split())
        summary_words = len(result["summary"].split())
        expected_ratio = summary_words / original_words

        assert abs(result["compression_ratio"] - expected_ratio) < 0.01

    @patch('text_summarizer.ollama')
    def test_summarize_default_parameters(self, mock_ollama, sample_text, mock_ollama_response):
        """Test summarization with default parameters."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text)

        assert result["model"] == "llama3.2"
        assert result["style"] == "concise"

    @patch('text_summarizer.ollama')
    def test_summarize_respects_max_words(self, mock_ollama, sample_text):
        """Test that summary doesn't exceed max_words."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        # Return a longer summary that needs truncation
        long_summary = " ".join(["word"] * 150)
        mock_ollama.chat.return_value = {"message": {"content": long_summary}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=50)

        assert result["word_count"] <= 50


# ==============================================================================
# TEST GROUP 3: Style Tests
# ==============================================================================

class TestSummaryStyles:
    """Test different summary styles."""

    @patch('text_summarizer.ollama')
    def test_concise_style(self, mock_ollama, sample_text, mock_ollama_response):
        """Test concise style summarization."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, style="concise")

        assert result["style"] == "concise"
        # Verify the prompt contains style-specific instructions
        call_args = mock_ollama.chat.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "concise" in prompt.lower()

    @patch('text_summarizer.ollama')
    def test_detailed_style(self, mock_ollama, sample_text, mock_ollama_response):
        """Test detailed style summarization."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, style="detailed")

        assert result["style"] == "detailed"
        call_args = mock_ollama.chat.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "detailed" in prompt.lower()

    @patch('text_summarizer.ollama')
    def test_bullet_points_style(self, mock_ollama, sample_text, mock_ollama_response):
        """Test bullet points style summarization."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {
            "message": {"content": "• Point one\n• Point two\n• Point three"}
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, style="bullet_points")

        assert result["style"] == "bullet_points"
        call_args = mock_ollama.chat.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "bullet" in prompt.lower()


# ==============================================================================
# TEST GROUP 4: Parameter Validation Tests
# ==============================================================================

class TestParameterValidation:
    """Test input parameter validation."""

    @patch('text_summarizer.ollama')
    def test_empty_text_raises_error(self, mock_ollama):
        """Test that empty text raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("")

        assert "empty" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_none_text_raises_error(self, mock_ollama):
        """Test that None text raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(None)

        assert "text" in str(exc_info.value).lower() or "none" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_whitespace_only_text_raises_error(self, mock_ollama):
        """Test that whitespace-only text raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("   \n\t  ")

        assert "empty" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_max_words_too_small(self, mock_ollama, sample_text):
        """Test that max_words < 10 raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(sample_text, max_words=5)

        assert "max_words" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_max_words_too_large(self, mock_ollama, sample_text):
        """Test that max_words > 1000 raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(sample_text, max_words=1500)

        assert "max_words" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_invalid_style(self, mock_ollama, sample_text):
        """Test that invalid style raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(sample_text, style="invalid_style")

        assert "style" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_temperature_too_low(self, mock_ollama, sample_text):
        """Test that temperature < 0.0 raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(sample_text, temperature=-0.1)

        assert "temperature" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_temperature_too_high(self, mock_ollama, sample_text):
        """Test that temperature > 1.0 raises ValueError."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(sample_text, temperature=1.5)

        assert "temperature" in str(exc_info.value).lower()


# ==============================================================================
# TEST GROUP 5: Error Handling Tests
# ==============================================================================

class TestErrorHandling:
    """Test LLM error handling."""

    @patch('text_summarizer.ollama')
    def test_llm_returns_empty_response(self, mock_ollama, sample_text):
        """Test handling of empty LLM response."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": ""}}

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError) as exc_info:
            summarizer.summarize(sample_text)

        assert "empty" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_llm_returns_whitespace_only(self, mock_ollama, sample_text):
        """Test handling of whitespace-only LLM response."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": "   \n\t  "}}

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError) as exc_info:
            summarizer.summarize(sample_text)

        assert "empty" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_llm_connection_error(self, mock_ollama, sample_text):
        """Test handling of LLM connection errors."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.side_effect = ConnectionError("Failed to connect")

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError) as exc_info:
            summarizer.summarize(sample_text)

        assert "connect" in str(exc_info.value).lower()

    @patch('text_summarizer.ollama')
    def test_llm_timeout(self, mock_ollama, sample_text):
        """Test handling of LLM timeout."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.side_effect = TimeoutError("Request timed out")

        summarizer = TextSummarizer()

        with pytest.raises(TimeoutError):
            summarizer.summarize(sample_text)

    @patch('text_summarizer.ollama')
    def test_llm_malformed_response(self, mock_ollama, sample_text):
        """Test handling of malformed LLM response."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        # Missing 'message' key
        mock_ollama.chat.return_value = {"content": "some text"}

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError) as exc_info:
            summarizer.summarize(sample_text)

        # Should handle KeyError gracefully
        assert isinstance(exc_info.value, RuntimeError)


# ==============================================================================
# TEST GROUP 6: Edge Cases
# ==============================================================================

class TestEdgeCases:
    """Test edge cases."""

    @patch('text_summarizer.ollama')
    def test_very_short_text(self, mock_ollama, short_text):
        """Test summarization of very short text."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": short_text}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(short_text, max_words=50)

        # Should still return valid result
        assert "summary" in result
        assert result["word_count"] > 0

    @patch('text_summarizer.ollama')
    def test_text_with_special_characters(self, mock_ollama):
        """Test text with special characters."""
        text = "AI costs $1,000/month! (50% increase). https://example.com #AI"
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": "AI costs increased."}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(text)

        assert "summary" in result

    @patch('text_summarizer.ollama')
    def test_text_with_code_blocks(self, mock_ollama):
        """Test text containing code blocks."""
        text = "Python uses `print()` function. Example:\n```python\nprint('hello')\n```"
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": "Python print function."}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(text)

        assert "summary" in result

    @patch('text_summarizer.ollama')
    def test_text_with_newlines(self, mock_ollama):
        """Test text with multiple newlines."""
        text = "Line 1\n\n\nLine 2\n\n\n\nLine 3"
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": "Three lines."}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(text)

        assert "summary" in result

    @patch('text_summarizer.ollama')
    def test_custom_temperature(self, mock_ollama, sample_text):
        """Test custom temperature parameter."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": "Summary text."}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, temperature=0.8)

        # Verify temperature was passed to ollama
        call_args = mock_ollama.chat.call_args
        assert call_args[1]["options"]["temperature"] == 0.8

    @patch('text_summarizer.ollama')
    def test_minimum_valid_max_words(self, mock_ollama, sample_text):
        """Test minimum valid max_words value (10)."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = {"message": {"content": "Very short summary."}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=10)

        assert result["word_count"] <= 10

    @patch('text_summarizer.ollama')
    def test_maximum_valid_max_words(self, mock_ollama, sample_text):
        """Test maximum valid max_words value (1000)."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        long_summary = " ".join(["word"] * 500)
        mock_ollama.chat.return_value = {"message": {"content": long_summary}}

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=1000)

        assert result["word_count"] <= 1000


# ==============================================================================
# TEST GROUP 7: LLM Integration Tests
# ==============================================================================

class TestLLMIntegration:
    """Test LLM integration specifics."""

    @patch('text_summarizer.ollama')
    def test_calls_ollama_chat(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that ollama.chat is called."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        summarizer.summarize(sample_text)

        assert mock_ollama.chat.called

    @patch('text_summarizer.ollama')
    def test_passes_correct_model(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that correct model is passed to ollama."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.1:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer(model="llama3.1")
        summarizer.summarize(sample_text)

        call_args = mock_ollama.chat.call_args
        assert call_args[1]["model"] == "llama3.1"

    @patch('text_summarizer.ollama')
    def test_passes_temperature_to_ollama(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that temperature is passed to ollama options."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        summarizer.summarize(sample_text, temperature=0.7)

        call_args = mock_ollama.chat.call_args
        assert "options" in call_args[1]
        assert call_args[1]["options"]["temperature"] == 0.7

    @patch('text_summarizer.ollama')
    def test_prompt_includes_text(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that prompt includes the input text."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        summarizer.summarize(sample_text)

        call_args = mock_ollama.chat.call_args
        prompt = call_args[1]["messages"][0]["content"]
        # Check that some words from the text appear in the prompt
        assert "artificial intelligence" in prompt.lower() or sample_text.strip() in prompt

    @patch('text_summarizer.ollama')
    def test_prompt_includes_max_words(self, mock_ollama, sample_text, mock_ollama_response):
        """Test that prompt includes max_words constraint."""
        mock_ollama.list.return_value = {"models": [{"name": "llama3.2:latest"}]}
        mock_ollama.chat.return_value = mock_ollama_response

        summarizer = TextSummarizer()
        summarizer.summarize(sample_text, max_words=75)

        call_args = mock_ollama.chat.call_args
        prompt = call_args[1]["messages"][0]["content"]
        assert "75" in prompt
