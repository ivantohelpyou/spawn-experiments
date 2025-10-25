"""
Strategic Risk-Based Tests for TextSummarizer

METHOD 4 APPROACH: Adaptive TDD
- HIGH RISK: LLM connection failures, timeouts, service errors, empty responses
- MEDIUM RISK: Input validation, edge cases
- LOW RISK: Word counting (trust Python)

Test coverage optimized for risk vs. value.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from text_summarizer import TextSummarizer


# ============================================================================
# HIGH RISK: LLM Service Failures (Most critical - test thoroughly)
# ============================================================================

class TestLLMServiceFailures:
    """Strategic tests for highest-risk failure modes"""

    def test_ollama_service_not_running(self):
        """CRITICAL: Ollama service unavailable - most common failure"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.side_effect = ConnectionError("Connection refused")

            with pytest.raises(RuntimeError) as exc_info:
                summarizer = TextSummarizer()
                summarizer.summarize("Test text")

            assert "ollama service" in str(exc_info.value).lower()
            assert "ollama serve" in str(exc_info.value).lower()

    def test_model_not_available(self):
        """CRITICAL: Model not found - common setup issue"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.side_effect = Exception("model 'llama3.2' not found")

            with pytest.raises(RuntimeError) as exc_info:
                summarizer = TextSummarizer()
                summarizer.summarize("Test text")

            assert "model" in str(exc_info.value).lower()
            assert "llama3.2" in str(exc_info.value).lower()

    def test_llm_timeout(self):
        """CRITICAL: LLM generation timeout - prevents hanging"""
        with patch('ollama.chat') as mock_chat:
            # Simulate timeout
            mock_chat.side_effect = TimeoutError("Request timed out")

            with pytest.raises(TimeoutError) as exc_info:
                summarizer = TextSummarizer()
                summarizer.summarize("Test text")

            assert "timed out" in str(exc_info.value).lower()

    def test_llm_returns_empty_response(self):
        """CRITICAL: LLM returns empty/invalid - breaks summary"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.return_value = {
                'message': {'content': ''}
            }

            with pytest.raises(RuntimeError) as exc_info:
                summarizer = TextSummarizer()
                summarizer.summarize("Test text")

            assert "empty" in str(exc_info.value).lower()

    def test_llm_returns_malformed_response(self):
        """HIGH RISK: LLM response missing expected fields"""
        with patch('ollama.chat') as mock_chat:
            # Missing 'message' key
            mock_chat.return_value = {}

            with pytest.raises(RuntimeError) as exc_info:
                summarizer = TextSummarizer()
                summarizer.summarize("Test text")

            assert "failed" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()

    def test_network_error(self):
        """HIGH RISK: Network connectivity issues"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.side_effect = ConnectionError("Network unreachable")

            with pytest.raises(RuntimeError) as exc_info:
                summarizer = TextSummarizer()
                summarizer.summarize("Test text")

            assert "failed to connect" in str(exc_info.value).lower() or "ollama" in str(exc_info.value).lower()


# ============================================================================
# MEDIUM RISK: Input Validation (Important but predictable)
# ============================================================================

class TestInputValidation:
    """Test parameter validation - medium risk"""

    def test_empty_text_raises_error(self):
        """Empty text should fail fast"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("")

        assert "text" in str(exc_info.value).lower()
        assert "empty" in str(exc_info.value).lower()

    def test_none_text_raises_error(self):
        """None text should fail fast"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize(None)

        assert "text" in str(exc_info.value).lower()

    def test_whitespace_only_text_raises_error(self):
        """Whitespace-only should be treated as empty"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("   \n\t  ")

        assert "empty" in str(exc_info.value).lower()

    def test_max_words_too_low(self):
        """max_words < 10 should fail"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("Test text", max_words=5)

        assert "max_words" in str(exc_info.value).lower()

    def test_max_words_too_high(self):
        """max_words > 1000 should fail"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("Test text", max_words=1500)

        assert "max_words" in str(exc_info.value).lower()

    def test_invalid_style(self):
        """Invalid style should fail"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("Test text", style="invalid_style")

        assert "style" in str(exc_info.value).lower()

    def test_temperature_too_low(self):
        """temperature < 0.0 should fail"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("Test text", temperature=-0.1)

        assert "temperature" in str(exc_info.value).lower()

    def test_temperature_too_high(self):
        """temperature > 1.0 should fail"""
        summarizer = TextSummarizer()

        with pytest.raises(ValueError) as exc_info:
            summarizer.summarize("Test text", temperature=1.5)

        assert "temperature" in str(exc_info.value).lower()


# ============================================================================
# MEDIUM RISK: Edge Cases (Important for robustness)
# ============================================================================

class TestEdgeCases:
    """Edge cases that could cause issues"""

    def test_very_short_text(self):
        """Text shorter than max_words should work"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.return_value = {
                'message': {'content': 'AI is advancing.'}
            }

            summarizer = TextSummarizer()
            result = summarizer.summarize("AI is advancing rapidly.", max_words=50)

            assert result['summary']
            assert result['word_count'] > 0

    def test_text_with_special_characters(self):
        """Text with special chars, URLs, code should work"""
        text = "Check https://example.com for `code` and special chars: @#$%"

        with patch('ollama.chat') as mock_chat:
            mock_chat.return_value = {
                'message': {'content': 'Summary of special text.'}
            }

            summarizer = TextSummarizer()
            result = summarizer.summarize(text)

            assert result['summary']


# ============================================================================
# LOW RISK: Happy Path & Basic Functionality (Test minimally - trust Python)
# ============================================================================

class TestBasicFunctionality:
    """Basic functionality - low risk, minimal testing"""

    def test_successful_summarization(self):
        """Basic successful summarization"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.return_value = {
                'message': {
                    'content': 'AI has advanced through machine learning and deep learning.'
                }
            }

            summarizer = TextSummarizer()
            result = summarizer.summarize(
                "Artificial intelligence has made remarkable progress. Machine learning is everywhere.",
                max_words=50
            )

            # Verify structure
            assert 'summary' in result
            assert 'word_count' in result
            assert 'compression_ratio' in result
            assert 'model' in result
            assert 'style' in result

            # Verify content
            assert result['summary']
            assert result['word_count'] > 0
            assert 0 < result['compression_ratio'] <= 1.0
            assert result['model'] == 'llama3.2'
            assert result['style'] == 'concise'

    def test_different_styles(self):
        """Test different summarization styles"""
        styles = ["concise", "detailed", "bullet_points"]

        for style in styles:
            with patch('ollama.chat') as mock_chat:
                mock_chat.return_value = {
                    'message': {'content': f'Summary in {style} style.'}
                }

                summarizer = TextSummarizer()
                result = summarizer.summarize("Test text", style=style)

                assert result['style'] == style

    def test_custom_temperature(self):
        """Test custom temperature parameter"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.return_value = {
                'message': {'content': 'Creative summary.'}
            }

            summarizer = TextSummarizer()
            result = summarizer.summarize("Test text", temperature=0.8)

            # Verify ollama.chat was called with temperature
            call_args = mock_chat.call_args
            assert call_args[1]['options']['temperature'] == 0.8

    def test_custom_model(self):
        """Test custom model initialization"""
        with patch('ollama.chat') as mock_chat:
            mock_chat.return_value = {
                'message': {'content': 'Summary from custom model.'}
            }

            summarizer = TextSummarizer(model="llama3.1")
            result = summarizer.summarize("Test text")

            assert result['model'] == 'llama3.1'


# ============================================================================
# STRATEGIC: Compression Ratio Calculation (Quick sanity check)
# ============================================================================

class TestCompressionRatio:
    """Verify compression ratio calculation - trust Python for word counting"""

    def test_compression_ratio_calculated_correctly(self):
        """Spot check compression ratio calculation"""
        with patch('ollama.chat') as mock_chat:
            # Original: 10 words, Summary: 5 words -> ratio = 0.5
            mock_chat.return_value = {
                'message': {'content': 'One two three four five'}
            }

            summarizer = TextSummarizer()
            result = summarizer.summarize(
                "One two three four five six seven eight nine ten",
                max_words=50
            )

            assert result['word_count'] == 5
            assert result['compression_ratio'] == 0.5
