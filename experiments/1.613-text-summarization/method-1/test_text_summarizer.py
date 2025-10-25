"""
Tests for TextSummarizer (Method 1).

Basic functional tests covering core functionality and error cases.
"""

import pytest
from text_summarizer import TextSummarizer


# Test data
AI_TEXT = """
Artificial intelligence has made remarkable progress in recent years.
Machine learning algorithms can now perform tasks that were once thought
to require human intelligence, such as image recognition, natural language
processing, and game playing. Deep learning, a subset of machine learning,
has been particularly successful. However, challenges remain, including
the need for large amounts of training data, computational resources,
and concerns about bias and interpretability.
"""


class TestTextSummarizer:
    """Test suite for TextSummarizer."""

    def test_init_success(self):
        """Test successful initialization."""
        summarizer = TextSummarizer(model="llama3.2")
        assert summarizer.model == "llama3.2"

    def test_init_invalid_model(self):
        """Test initialization with invalid model."""
        with pytest.raises(RuntimeError) as exc_info:
            TextSummarizer(model="nonexistent-model-xyz")
        assert "not found" in str(exc_info.value).lower()

    def test_basic_summarization(self):
        """Test basic summarization with default parameters."""
        summarizer = TextSummarizer()
        result = summarizer.summarize(AI_TEXT, max_words=50)

        # Check return structure
        assert "summary" in result
        assert "word_count" in result
        assert "compression_ratio" in result
        assert "model" in result
        assert "style" in result

        # Check values
        assert isinstance(result["summary"], str)
        assert len(result["summary"]) > 0
        assert result["word_count"] <= 50
        assert 0 < result["compression_ratio"] < 1
        assert result["model"] == "llama3.2"
        assert result["style"] == "concise"

    def test_concise_style(self):
        """Test concise style summarization."""
        summarizer = TextSummarizer()
        result = summarizer.summarize(AI_TEXT, max_words=40, style="concise")

        assert result["style"] == "concise"
        assert result["word_count"] <= 40

    def test_detailed_style(self):
        """Test detailed style summarization."""
        summarizer = TextSummarizer()
        result = summarizer.summarize(AI_TEXT, max_words=80, style="detailed")

        assert result["style"] == "detailed"
        assert result["word_count"] <= 80

    def test_bullet_points_style(self):
        """Test bullet points style summarization."""
        summarizer = TextSummarizer()
        result = summarizer.summarize(AI_TEXT, max_words=60, style="bullet_points")

        assert result["style"] == "bullet_points"
        assert result["word_count"] <= 60

    def test_temperature_variation(self):
        """Test different temperature values."""
        summarizer = TextSummarizer()

        # Low temperature (more factual)
        result1 = summarizer.summarize(AI_TEXT, max_words=50, temperature=0.1)
        assert result1["summary"]

        # High temperature (more creative)
        result2 = summarizer.summarize(AI_TEXT, max_words=50, temperature=0.9)
        assert result2["summary"]

    def test_very_short_text(self):
        """Test with very short text."""
        summarizer = TextSummarizer()
        short_text = "AI is advancing rapidly."

        result = summarizer.summarize(short_text, max_words=50)

        # Should return original or minimal summary
        assert result["summary"]
        assert result["compression_ratio"] >= 0.8  # Minimal compression

    def test_empty_text_error(self):
        """Test error on empty text."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("")
        assert "empty" in str(exc_info.value).lower()

    def test_whitespace_text_error(self):
        """Test error on whitespace-only text."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("   \n\t  ")
        assert "empty" in str(exc_info.value).lower()

    def test_invalid_max_words_too_low(self):
        """Test error when max_words is too low."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(AI_TEXT, max_words=5)
        assert "max_words" in str(exc_info.value).lower()

    def test_invalid_max_words_too_high(self):
        """Test error when max_words is too high."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(AI_TEXT, max_words=1500)
        assert "max_words" in str(exc_info.value).lower()

    def test_invalid_style(self):
        """Test error on invalid style."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(AI_TEXT, style="invalid_style")
        assert "style" in str(exc_info.value).lower()

    def test_invalid_temperature_too_low(self):
        """Test error when temperature is too low."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(AI_TEXT, temperature=-0.1)
        assert "temperature" in str(exc_info.value).lower()

    def test_invalid_temperature_too_high(self):
        """Test error when temperature is too high."""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(AI_TEXT, temperature=1.5)
        assert "temperature" in str(exc_info.value).lower()

    def test_compression_ratio_calculation(self):
        """Test compression ratio is calculated correctly."""
        summarizer = TextSummarizer()

        # Use a longer text to ensure compression
        long_text = " ".join([AI_TEXT] * 3)  # Triple the text
        result = summarizer.summarize(long_text, max_words=50)

        # Compression ratio should be reasonable
        assert result["compression_ratio"] < 0.5  # At least 50% compression

    def test_word_count_accuracy(self):
        """Test word count is accurate."""
        summarizer = TextSummarizer()
        result = summarizer.summarize(AI_TEXT, max_words=30)

        # Count words manually
        actual_count = len(result["summary"].split())
        assert result["word_count"] == actual_count
        assert result["word_count"] <= 30


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
