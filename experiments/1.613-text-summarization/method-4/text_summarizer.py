"""
TextSummarizer - LLM-powered text summarization with robust error handling

METHOD 4: Adaptive TDD - Strategic Risk-Based Testing
- Focus on high-risk LLM failure modes
- Excellent user-friendly error messages
- Clean, minimal code (no over-engineering)
"""

import ollama
from typing import Dict


class TextSummarizer:
    """Text summarization using local LLM via Ollama"""

    VALID_STYLES = ["concise", "detailed", "bullet_points"]

    def __init__(self, model: str = "llama3.2"):
        """
        Initialize text summarizer.

        Args:
            model: LLM model to use (default: llama3.2)
        """
        self.model = model

    def summarize(
        self,
        text: str,
        max_words: int = 100,
        style: str = "concise",
        temperature: float = 0.3
    ) -> Dict:
        """
        Summarize the given text using LLM.

        Args:
            text: Text to summarize
            max_words: Maximum summary length in words (10-1000)
            style: Summary style - "concise", "detailed", or "bullet_points"
            temperature: LLM creativity (0.0-1.0, lower = more factual)

        Returns:
            Dictionary with summary, word_count, compression_ratio, model, style

        Raises:
            ValueError: Invalid input parameters
            RuntimeError: LLM service errors
            TimeoutError: LLM generation timeout
        """
        # Validate inputs
        self._validate_inputs(text, max_words, style, temperature)

        # Build prompt based on style
        prompt = self._build_prompt(text, max_words, style)

        # Call LLM with error handling
        summary_text = self._call_llm(prompt, temperature)

        # Process and return result
        return self._build_result(text, summary_text, style)

    def _validate_inputs(
        self,
        text: str,
        max_words: int,
        style: str,
        temperature: float
    ) -> None:
        """Validate all input parameters"""

        # Validate text
        if text is None:
            raise ValueError("Text cannot be None")

        if not isinstance(text, str):
            raise ValueError("Text must be a string")

        if not text.strip():
            raise ValueError("Text cannot be empty or whitespace-only")

        # Validate max_words
        if not isinstance(max_words, int):
            raise ValueError("max_words must be an integer")

        if max_words < 10:
            raise ValueError("max_words must be at least 10 (got {})".format(max_words))

        if max_words > 1000:
            raise ValueError("max_words must be at most 1000 (got {})".format(max_words))

        # Validate style
        if style not in self.VALID_STYLES:
            raise ValueError(
                f"Invalid style '{style}'. Must be one of: {', '.join(self.VALID_STYLES)}"
            )

        # Validate temperature
        if not isinstance(temperature, (int, float)):
            raise ValueError("temperature must be a number")

        if temperature < 0.0 or temperature > 1.0:
            raise ValueError(
                f"temperature must be between 0.0 and 1.0 (got {temperature})"
            )

    def _build_prompt(self, text: str, max_words: int, style: str) -> str:
        """Build LLM prompt based on style"""

        if style == "concise":
            return f"""Summarize the following text in {max_words} words or less.
Be concise and focus on the most important points. Return only the summary, no preamble.

Text:
{text}

Summary:"""

        elif style == "detailed":
            return f"""Provide a detailed summary of the following text in {max_words} words or less.
Include key details and main arguments. Return only the summary, no preamble.

Text:
{text}

Summary:"""

        elif style == "bullet_points":
            return f"""Summarize the following text as bullet points. Use {max_words} words or less total.
Format as clear, concise bullet points. Return only the bullet points, no preamble.

Text:
{text}

Summary:"""

    def _call_llm(self, prompt: str, temperature: float) -> str:
        """
        Call LLM with comprehensive error handling.

        This is the HIGH-RISK area that needs robust error handling.
        """
        try:
            response = ollama.chat(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                options={"temperature": temperature}
            )

            # Validate response structure
            if not response:
                raise RuntimeError("LLM returned empty response")

            if 'message' not in response:
                raise RuntimeError("LLM returned invalid response structure")

            if 'content' not in response['message']:
                raise RuntimeError("LLM returned invalid response structure")

            summary_text = response['message']['content'].strip()

            # Validate content
            if not summary_text:
                raise RuntimeError("LLM returned empty summary")

            return summary_text

        except TimeoutError as e:
            # Re-raise timeout as-is
            raise TimeoutError(f"LLM generation timed out after 30 seconds: {e}")

        except ConnectionError as e:
            # Ollama service not running
            raise RuntimeError(
                f"Failed to connect to Ollama service. "
                f"Make sure Ollama is running with: ollama serve\n"
                f"Error: {e}"
            )

        except Exception as e:
            error_msg = str(e).lower()

            # Model not found
            if "not found" in error_msg or "model" in error_msg:
                raise RuntimeError(
                    f"Model '{self.model}' not found. "
                    f"Pull the model with: ollama pull {self.model}\n"
                    f"Error: {e}"
                )

            # Connection/network issues
            if "connection" in error_msg or "refused" in error_msg:
                raise RuntimeError(
                    f"Failed to connect to Ollama service. "
                    f"Make sure Ollama is running with: ollama serve\n"
                    f"Error: {e}"
                )

            # Generic LLM error
            raise RuntimeError(f"LLM generation failed: {e}")

    def _build_result(self, original_text: str, summary_text: str, style: str) -> Dict:
        """Build result dictionary with metrics"""

        # Count words
        original_words = len(original_text.split())
        summary_words = len(summary_text.split())

        # Calculate compression ratio
        compression_ratio = summary_words / original_words if original_words > 0 else 0.0

        return {
            "summary": summary_text,
            "word_count": summary_words,
            "compression_ratio": round(compression_ratio, 2),
            "model": self.model,
            "style": style
        }
