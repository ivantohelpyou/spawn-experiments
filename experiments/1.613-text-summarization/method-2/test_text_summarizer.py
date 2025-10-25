"""
Comprehensive tests for TextSummarizer.

Tests cover:
1. Input validation (13 tests)
2. Connection validation (3 tests)
3. Functional summarization (9 tests)
4. Error handling (7 tests)
5. Edge cases (5 tests)

Total: 37 comprehensive tests
"""

import pytest
from unittest.mock import patch, MagicMock
from text_summarizer import TextSummarizer


# ============================================================================
# Test Fixtures
# ============================================================================

@pytest.fixture
def sample_text():
    """Sample text for testing."""
    return """
    Artificial intelligence has made remarkable progress in recent years.
    Machine learning algorithms can now perform tasks that were once thought
    to require human intelligence, such as image recognition, natural language
    processing, and game playing. Deep learning, a subset of machine learning,
    has been particularly successful, achieving state-of-the-art results in
    many domains. However, significant challenges remain, including the need
    for large amounts of training data, substantial computational resources,
    and concerns about algorithmic bias and model interpretability.
    """


@pytest.fixture
def short_text():
    """Very short text for edge case testing."""
    return "AI is advancing rapidly."


@pytest.fixture
def long_text():
    """Very long text for edge case testing."""
    # Generate a long text (>5000 words)
    base = "This is a long text about artificial intelligence and machine learning. " * 100
    return base * 10  # ~7000 words


@pytest.fixture
def mock_ollama_list():
    """Mock ollama.list() response."""
    return {
        'models': [
            {'name': 'llama3.2:latest'},
            {'name': 'llama3.1:latest'},
        ]
    }


@pytest.fixture
def mock_ollama_response():
    """Mock ollama.chat() response."""
    return {
        'message': {
            'content': 'AI has advanced significantly through machine learning and deep learning.'
        }
    }


# ============================================================================
# Test Class 1: Input Validation Tests (13 tests)
# ============================================================================

class TestInputValidation:
    """Test all input validation logic."""

    @patch('text_summarizer.ollama.list')
    def test_empty_text_raises_error(self, mock_list):
        """Test that empty text raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="cannot be empty"):
            summarizer.summarize("")

    @patch('text_summarizer.ollama.list')
    def test_none_text_raises_error(self, mock_list):
        """Test that None text raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="cannot be None"):
            summarizer.summarize(None)

    @patch('text_summarizer.ollama.list')
    def test_whitespace_only_text_raises_error(self, mock_list):
        """Test that whitespace-only text raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="cannot be empty"):
            summarizer.summarize("   \n\t  ")

    @patch('text_summarizer.ollama.list')
    def test_non_string_text_raises_error(self, mock_list):
        """Test that non-string text raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="must be string"):
            summarizer.summarize(123)

    @patch('text_summarizer.ollama.list')
    def test_max_words_below_minimum_raises_error(self, mock_list):
        """Test that max_words < 10 raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="max_words must be in range"):
            summarizer.summarize("Some text", max_words=5)

    @patch('text_summarizer.ollama.list')
    def test_max_words_above_maximum_raises_error(self, mock_list):
        """Test that max_words > 1000 raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="max_words must be in range"):
            summarizer.summarize("Some text", max_words=1500)

    @patch('text_summarizer.ollama.list')
    def test_non_integer_max_words_raises_error(self, mock_list):
        """Test that non-integer max_words raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="max_words must be int"):
            summarizer.summarize("Some text", max_words="100")

    @patch('text_summarizer.ollama.list')
    def test_invalid_style_raises_error(self, mock_list):
        """Test that invalid style raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="style must be one of"):
            summarizer.summarize("Some text", style="invalid")

    @patch('text_summarizer.ollama.list')
    def test_temperature_below_minimum_raises_error(self, mock_list):
        """Test that temperature < 0.0 raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="temperature must be in range"):
            summarizer.summarize("Some text", temperature=-0.1)

    @patch('text_summarizer.ollama.list')
    def test_temperature_above_maximum_raises_error(self, mock_list):
        """Test that temperature > 1.0 raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="temperature must be in range"):
            summarizer.summarize("Some text", temperature=1.5)

    @patch('text_summarizer.ollama.list')
    def test_non_numeric_temperature_raises_error(self, mock_list):
        """Test that non-numeric temperature raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        with pytest.raises(ValueError, match="temperature must be numeric"):
            summarizer.summarize("Some text", temperature="0.5")

    @patch('text_summarizer.ollama.list')
    def test_timeout_below_minimum_raises_error(self, mock_list):
        """Test that timeout < 1 raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}

        with pytest.raises(ValueError, match="timeout must be in range"):
            TextSummarizer(timeout=0)

    @patch('text_summarizer.ollama.list')
    def test_timeout_above_maximum_raises_error(self, mock_list):
        """Test that timeout > 300 raises ValueError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}

        with pytest.raises(ValueError, match="timeout must be in range"):
            TextSummarizer(timeout=400)


# ============================================================================
# Test Class 2: Connection Validation Tests (3 tests)
# ============================================================================

class TestConnectionValidation:
    """Test connection and model validation."""

    @patch('text_summarizer.ollama.list')
    def test_ollama_not_running_raises_error(self, mock_list):
        """Test that connection refused raises ConnectionError."""
        mock_list.side_effect = Exception("Connection refused")

        with pytest.raises(ConnectionError, match="Ollama service not running"):
            TextSummarizer()

    @patch('text_summarizer.ollama.list')
    def test_model_not_available_raises_error(self, mock_list):
        """Test that unavailable model raises RuntimeError."""
        mock_list.return_value = {
            'models': [
                {'name': 'llama3.1:latest'},
            ]
        }

        with pytest.raises(RuntimeError, match="Model 'llama3.2' not found"):
            TextSummarizer(model="llama3.2")

    @patch('text_summarizer.ollama.list')
    def test_network_error_raises_connection_error(self, mock_list):
        """Test that network errors raise ConnectionError."""
        mock_list.side_effect = Exception("Network error")

        with pytest.raises(ConnectionError, match="Failed to connect to ollama"):
            TextSummarizer()


# ============================================================================
# Test Class 3: Functional Summarization Tests (9 tests)
# ============================================================================

class TestSummarization:
    """Test actual summarization functionality."""

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_concise_summary(self, mock_list, mock_chat, sample_text):
        """Test concise style summarization."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI has advanced through ML and deep learning, achieving tasks like image recognition. Challenges include data needs and bias concerns.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=50, style="concise")

        assert "summary" in result
        assert "word_count" in result
        assert "compression_ratio" in result
        assert "model" in result
        assert "style" in result
        assert "temperature" in result

        assert result["model"] == "llama3.2"
        assert result["style"] == "concise"
        assert result["temperature"] == 0.3
        assert result["word_count"] > 0
        assert 0 < result["compression_ratio"] < 1

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_detailed_summary(self, mock_list, mock_chat, sample_text):
        """Test detailed style summarization."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'Artificial intelligence has made significant progress through machine learning and deep learning, enabling tasks like image recognition, NLP, and game playing. However, challenges remain including data requirements, computational costs, and concerns about bias and interpretability.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=100, style="detailed")

        assert result["style"] == "detailed"
        assert result["word_count"] > 0

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_bullet_points_summary(self, mock_list, mock_chat, sample_text):
        """Test bullet points style summarization."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': '• AI progress in ML and deep learning\n• Success in image recognition and NLP\n• Challenges: data needs, computing, bias'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=50, style="bullet_points")

        assert result["style"] == "bullet_points"
        assert "•" in result["summary"]

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_very_short_text(self, mock_list, mock_chat, short_text):
        """Test summarization of very short text."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI is progressing quickly.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(short_text, max_words=50)

        assert result["summary"]
        assert result["word_count"] > 0

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_different_temperatures(self, mock_list, mock_chat, sample_text):
        """Test summarization with different temperatures."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI has advanced significantly.'
            }
        }

        summarizer = TextSummarizer()

        # Low temperature
        result_low = summarizer.summarize(sample_text, max_words=50, temperature=0.1)
        assert result_low["temperature"] == 0.1

        # Medium temperature
        result_med = summarizer.summarize(sample_text, max_words=50, temperature=0.5)
        assert result_med["temperature"] == 0.5

        # High temperature
        result_high = summarizer.summarize(sample_text, max_words=50, temperature=0.9)
        assert result_high["temperature"] == 0.9

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_word_count_accuracy(self, mock_list, mock_chat, sample_text):
        """Test that word count is calculated accurately."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI has advanced through machine learning and deep learning technologies.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=50)

        # Manual count: "AI has advanced through machine learning and deep learning technologies" = 10 words
        assert result["word_count"] == 10

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_compression_ratio_calculation(self, mock_list, mock_chat, sample_text):
        """Test that compression ratio is calculated correctly."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI has advanced significantly.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=50)

        # Compression ratio should be between 0 and 1
        assert 0 < result["compression_ratio"] < 1

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_metadata_accuracy(self, mock_list, mock_chat, sample_text):
        """Test that all metadata is accurate."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI summary here.'
            }
        }

        summarizer = TextSummarizer(model="llama3.2")
        result = summarizer.summarize(
            sample_text,
            max_words=75,
            style="detailed",
            temperature=0.7
        )

        assert result["model"] == "llama3.2"
        assert result["style"] == "detailed"
        assert result["temperature"] == 0.7

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_long_text_truncation(self, mock_list, mock_chat, long_text):
        """Test that very long text is handled properly."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'Summary of long text.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(long_text, max_words=50)

        # Should succeed without error
        assert result["summary"]
        assert result["word_count"] > 0


# ============================================================================
# Test Class 4: Error Handling Tests (7 tests)
# ============================================================================

class TestErrorHandling:
    """Test all error handling paths."""

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_llm_timeout(self, mock_list, mock_chat, sample_text):
        """Test that LLM timeout raises TimeoutError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.side_effect = Exception("Request timed out")

        summarizer = TextSummarizer()

        with pytest.raises(TimeoutError, match="timed out"):
            summarizer.summarize(sample_text, max_words=50)

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_empty_llm_response(self, mock_list, mock_chat, sample_text):
        """Test that empty LLM response raises RuntimeError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': ''
            }
        }

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError, match="empty summary"):
            summarizer.summarize(sample_text, max_words=50)

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_malformed_response(self, mock_list, mock_chat, sample_text):
        """Test that malformed response raises RuntimeError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'invalid_key': 'invalid_value'
        }

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError, match="Failed to extract content"):
            summarizer.summarize(sample_text, max_words=50)

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_context_length_exceeded(self, mock_list, mock_chat, sample_text):
        """Test that context length error is handled."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.side_effect = Exception("context length exceeded")

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError, match="context length"):
            summarizer.summarize(sample_text, max_words=50)

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_connection_error_during_generation(self, mock_list, mock_chat, sample_text):
        """Test that connection errors during generation are handled."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.side_effect = Exception("connection failed")

        summarizer = TextSummarizer()

        with pytest.raises(ConnectionError, match="Failed to connect"):
            summarizer.summarize(sample_text, max_words=50)

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_missing_message_key(self, mock_list, mock_chat, sample_text):
        """Test that missing message key raises RuntimeError."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {}

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError, match="Failed to extract content"):
            summarizer.summarize(sample_text, max_words=50)

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_generic_llm_error(self, mock_list, mock_chat, sample_text):
        """Test that generic LLM errors are handled."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.side_effect = Exception("Unknown error")

        summarizer = TextSummarizer()

        with pytest.raises(RuntimeError, match="LLM generation failed"):
            summarizer.summarize(sample_text, max_words=50)


# ============================================================================
# Test Class 5: Edge Case Tests (5 tests)
# ============================================================================

class TestEdgeCases:
    """Test edge cases and special scenarios."""

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_text_with_special_characters(self, mock_list, mock_chat):
        """Test text with special characters."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'Summary of special text.'
            }
        }

        text_with_special = "AI & ML, deep-learning: 'transformers' are (very) powerful! 50% improvement."
        summarizer = TextSummarizer()
        result = summarizer.summarize(text_with_special, max_words=50)

        assert result["summary"]

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_text_with_urls(self, mock_list, mock_chat):
        """Test text with URLs."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'Summary of text with URLs.'
            }
        }

        text_with_urls = "Check out https://example.com for more info. Also see http://test.org/page."
        summarizer = TextSummarizer()
        result = summarizer.summarize(text_with_urls, max_words=50)

        assert result["summary"]

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_text_with_code_blocks(self, mock_list, mock_chat):
        """Test text with code blocks."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'Summary of code example.'
            }
        }

        text_with_code = """
        The following code demonstrates AI:
        ```python
        model = AIModel()
        result = model.predict(data)
        ```
        This shows how to use the model.
        """
        summarizer = TextSummarizer()
        result = summarizer.summarize(text_with_code, max_words=50)

        assert result["summary"]

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_minimum_max_words(self, mock_list, mock_chat, sample_text):
        """Test with minimum max_words (10)."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'AI has advanced significantly through ML.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=10)

        assert result["word_count"] > 0

    @patch('text_summarizer.ollama.chat')
    @patch('text_summarizer.ollama.list')
    def test_preamble_removal(self, mock_list, mock_chat, sample_text):
        """Test that common preambles are removed."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        mock_chat.return_value = {
            'message': {
                'content': 'Here is a summary: AI has advanced significantly.'
            }
        }

        summarizer = TextSummarizer()
        result = summarizer.summarize(sample_text, max_words=50)

        # Preamble should be removed
        assert not result["summary"].lower().startswith("here is a summary")
        assert result["summary"].startswith("AI")


# ============================================================================
# Test Class 6: Word Counting Tests
# ============================================================================

class TestWordCounting:
    """Test word counting accuracy."""

    @patch('text_summarizer.ollama.list')
    def test_count_words_basic(self, mock_list):
        """Test basic word counting."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        assert summarizer._count_words("one two three") == 3
        assert summarizer._count_words("one") == 1
        assert summarizer._count_words("") == 0

    @patch('text_summarizer.ollama.list')
    def test_count_words_with_bullet_points(self, mock_list):
        """Test word counting filters bullet points."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        text = "• Point one\n• Point two"
        count = summarizer._count_words(text)
        # Should count "Point one Point two" = 4 words, not include bullets
        assert count == 4

    @patch('text_summarizer.ollama.list')
    def test_count_words_multiple_spaces(self, mock_list):
        """Test word counting handles multiple spaces."""
        mock_list.return_value = {'models': [{'name': 'llama3.2:latest'}]}
        summarizer = TextSummarizer()

        assert summarizer._count_words("one    two     three") == 3


# ============================================================================
# Run tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
