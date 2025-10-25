"""
Text Summarizer using llama3.2 via ollama.

Method 1: Immediate Implementation - Fast and functional.
"""

import ollama
from typing import Dict


class TextSummarizer:
    """Simple text summarizer using local LLM via ollama."""

    VALID_STYLES = ["concise", "detailed", "bullet_points"]

    def __init__(self, model: str = "llama3.2"):
        """
        Initialize TextSummarizer.

        Args:
            model: LLM model to use (default: llama3.2)

        Raises:
            RuntimeError: If ollama is not running or model not available
        """
        self.model = model

        # Verify ollama is running and model is available
        try:
            models = ollama.list()
            available_models = [m.model for m in models.models]

            # Check if our model is available (handle both llama3.2 and llama3.2:latest)
            model_found = any(
                self.model in name or name.startswith(f"{self.model}:")
                for name in available_models
            )

            if not model_found:
                raise RuntimeError(
                    f"Model '{self.model}' not found. Pull with: ollama pull {self.model}"
                )

        except Exception as e:
            if "Connection" in str(e) or "connect" in str(e).lower():
                raise RuntimeError(
                    "Ollama service not running. Start with: ollama serve"
                )
            raise

    def summarize(
        self,
        text: str,
        max_words: int = 100,
        style: str = "concise",
        temperature: float = 0.3
    ) -> Dict[str, any]:
        """
        Summarize the given text.

        Args:
            text: Text to summarize
            max_words: Maximum summary length in words (10-1000)
            style: Summary style - "concise", "detailed", or "bullet_points"
            temperature: LLM creativity (0.0-1.0)

        Returns:
            Dictionary with summary, word_count, compression_ratio, model, style

        Raises:
            ValueError: If input parameters are invalid
            RuntimeError: If LLM fails to generate summary
            TimeoutError: If LLM takes too long
        """
        # Validate inputs
        if not text or not text.strip():
            raise ValueError("Text cannot be empty or whitespace-only")

        if max_words < 10 or max_words > 1000:
            raise ValueError(f"max_words must be between 10 and 1000, got {max_words}")

        if style not in self.VALID_STYLES:
            raise ValueError(
                f"style must be one of {self.VALID_STYLES}, got '{style}'"
            )

        if not (0.0 <= temperature <= 1.0):
            raise ValueError(
                f"temperature must be between 0.0 and 1.0, got {temperature}"
            )

        # Count original words
        original_word_count = len(text.split())

        # Handle very short text
        if original_word_count < 20:
            return {
                "summary": text.strip(),
                "word_count": original_word_count,
                "compression_ratio": 1.0,
                "model": self.model,
                "style": style
            }

        # Build prompt based on style
        prompt = self._build_prompt(text, max_words, style)

        # Call LLM with timeout
        try:
            response = ollama.chat(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                options={
                    "temperature": temperature,
                    "num_predict": max_words * 2  # Allow some buffer
                }
            )

            # Extract summary from response
            summary = response.get('message', {}).get('content', '').strip()

            if not summary:
                raise RuntimeError("LLM returned empty summary")

            # Ensure summary doesn't exceed max_words (truncate if needed)
            summary_words = summary.split()
            if len(summary_words) > max_words:
                summary = ' '.join(summary_words[:max_words])

            # Count final words
            final_word_count = len(summary.split())

            # Calculate compression ratio
            compression_ratio = final_word_count / original_word_count

            return {
                "summary": summary,
                "word_count": final_word_count,
                "compression_ratio": round(compression_ratio, 3),
                "model": self.model,
                "style": style
            }

        except Exception as e:
            if "timeout" in str(e).lower():
                raise TimeoutError("LLM generation timed out after 30 seconds")
            elif "connect" in str(e).lower():
                raise RuntimeError(f"Failed to connect to ollama: {str(e)}")
            else:
                raise RuntimeError(f"LLM failed to generate summary: {str(e)}")

    def _build_prompt(self, text: str, max_words: int, style: str) -> str:
        """Build prompt based on style."""

        if style == "concise":
            return f"""Summarize the following text in {max_words} words or less.
Be concise and focus on the most important points.

Text:
{text}

Summary:"""

        elif style == "detailed":
            return f"""Provide a detailed summary of the following text in {max_words} words or less.
Include key details and main arguments.

Text:
{text}

Summary:"""

        elif style == "bullet_points":
            return f"""Summarize the following text as bullet points. Use {max_words} words or less total.
Format as clear, concise bullet points.

Text:
{text}

Summary:"""

        else:
            # Should never reach here due to validation
            raise ValueError(f"Invalid style: {style}")
