"""
TextSummarizer - Method 3: Pure TDD Implementation

A clean, well-tested text summarization wrapper using llama3.2 via ollama.
This implementation was driven entirely by tests following RED-GREEN-REFACTOR cycle.

Features:
- Multiple summary styles (concise, detailed, bullet_points)
- Configurable parameters (max_words, temperature)
- Comprehensive error handling
- LLM integration with ollama
"""

import ollama
from typing import Dict, Any


class TextSummarizer:
    """
    Text summarization using local LLM (llama3.2 via ollama).

    Example:
        summarizer = TextSummarizer()
        result = summarizer.summarize(
            text="Long article...",
            max_words=100,
            style="concise"
        )
    """

    VALID_STYLES = ["concise", "detailed", "bullet_points"]
    MIN_MAX_WORDS = 10
    MAX_MAX_WORDS = 1000
    MIN_TEMPERATURE = 0.0
    MAX_TEMPERATURE = 1.0

    # Prompt templates for different styles
    PROMPT_TEMPLATES = {
        "concise": """Summarize the following text in {max_words} words or less.
Be concise and focus on the most important points.

Text:
{text}

Summary:""",
        "detailed": """Provide a detailed summary of the following text in {max_words} words or less.
Include key details and main arguments.

Text:
{text}

Summary:""",
        "bullet_points": """Summarize the following text as bullet points. Use {max_words} words or less total.
Format as clear, concise bullet points.

Text:
{text}

Summary:"""
    }

    def __init__(self, model: str = "llama3.2"):
        """
        Initialize TextSummarizer.

        Args:
            model: LLM model to use (default: "llama3.2")

        Raises:
            RuntimeError: If ollama is not running or model not available
        """
        self.model = model
        self._verify_ollama_available()
        self._verify_model_available()

    def _verify_ollama_available(self) -> None:
        """Verify that ollama service is running."""
        try:
            ollama.list()
        except Exception as e:
            raise RuntimeError(
                f"Ollama service not running. Start with: ollama serve\n"
                f"Error: {str(e)}"
            )

    def _verify_model_available(self) -> None:
        """Verify that the specified model is available."""
        try:
            models_response = ollama.list()
            available_models = [
                model.get("name", "").split(":")[0]
                for model in models_response.get("models", [])
            ]

            # Check if our model (without tag) is in available models
            model_base = self.model.split(":")[0]
            if model_base not in available_models:
                raise RuntimeError(
                    f"Model '{self.model}' not found. "
                    f"Pull with: ollama pull {self.model}\n"
                    f"Available models: {', '.join(available_models)}"
                )
        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"Failed to verify model availability: {str(e)}")

    def summarize(
        self,
        text: str,
        max_words: int = 100,
        style: str = "concise",
        temperature: float = 0.3
    ) -> Dict[str, Any]:
        """
        Summarize the given text.

        Args:
            text: Text to summarize (required)
            max_words: Maximum summary length in words (10-1000, default: 100)
            style: Summary style - "concise", "detailed", or "bullet_points" (default: "concise")
            temperature: LLM creativity (0.0-1.0, default: 0.3)

        Returns:
            Dictionary with:
                - summary: The generated summary
                - word_count: Actual words in summary
                - compression_ratio: summary_words / original_words
                - model: Model used
                - style: Style used

        Raises:
            ValueError: If text is None/empty or parameters are invalid
            RuntimeError: If LLM fails to generate summary
            TimeoutError: If LLM takes too long
        """
        # Validate inputs
        self._validate_text(text)
        self._validate_max_words(max_words)
        self._validate_style(style)
        self._validate_temperature(temperature)

        # Build prompt based on style
        prompt = self._build_prompt(text, max_words, style)

        # Call LLM
        try:
            response = ollama.chat(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                options={"temperature": temperature}
            )
        except TimeoutError as e:
            raise TimeoutError(f"LLM generation timed out after 30 seconds: {str(e)}")
        except ConnectionError as e:
            raise RuntimeError(f"Failed to connect to ollama: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"Failed to connect to ollama: {str(e)}")

        # Extract and validate summary
        summary = self._extract_summary(response)

        # Truncate if needed
        summary = self._truncate_to_max_words(summary, max_words)

        # Calculate metrics
        word_count = self._count_words(summary)
        original_word_count = self._count_words(text)
        compression_ratio = word_count / original_word_count if original_word_count > 0 else 0.0

        return {
            "summary": summary,
            "word_count": word_count,
            "compression_ratio": compression_ratio,
            "model": self.model,
            "style": style
        }

    def _validate_text(self, text: any) -> None:
        """Validate text input."""
        if text is None:
            raise ValueError("Text cannot be None")
        if not isinstance(text, str):
            raise ValueError("Text must be a string")
        if not text.strip():
            raise ValueError("Text cannot be empty or whitespace only")

    def _validate_max_words(self, max_words: int) -> None:
        """Validate max_words parameter."""
        if max_words < self.MIN_MAX_WORDS:
            raise ValueError(
                f"max_words must be at least {self.MIN_MAX_WORDS}, got {max_words}"
            )
        if max_words > self.MAX_MAX_WORDS:
            raise ValueError(
                f"max_words must be at most {self.MAX_MAX_WORDS}, got {max_words}"
            )

    def _validate_style(self, style: str) -> None:
        """Validate style parameter."""
        if style not in self.VALID_STYLES:
            raise ValueError(
                f"style must be one of {self.VALID_STYLES}, got '{style}'"
            )

    def _validate_temperature(self, temperature: float) -> None:
        """Validate temperature parameter."""
        if temperature < self.MIN_TEMPERATURE or temperature > self.MAX_TEMPERATURE:
            raise ValueError(
                f"temperature must be between {self.MIN_TEMPERATURE} and "
                f"{self.MAX_TEMPERATURE}, got {temperature}"
            )

    def _build_prompt(self, text: str, max_words: int, style: str) -> str:
        """
        Build prompt based on style.

        Args:
            text: Text to summarize
            max_words: Maximum words for summary
            style: Summary style

        Returns:
            Formatted prompt string
        """
        template = self.PROMPT_TEMPLATES.get(style)
        if not template:
            # Should never reach here due to validation
            raise ValueError(f"Invalid style: {style}")

        return template.format(text=text, max_words=max_words)

    def _extract_summary(self, response: Dict) -> str:
        """
        Extract summary from ollama response.

        Args:
            response: Ollama API response

        Returns:
            Extracted summary text

        Raises:
            RuntimeError: If response is malformed or empty
        """
        try:
            summary = response["message"]["content"]
        except (KeyError, TypeError) as e:
            raise RuntimeError(f"Malformed LLM response: {str(e)}")

        if not summary or not summary.strip():
            raise RuntimeError("LLM returned empty summary")

        return summary.strip()

    def _count_words(self, text: str) -> int:
        """
        Count words in text.

        Args:
            text: Text to count words in

        Returns:
            Number of words
        """
        return len(text.split())

    def _truncate_to_max_words(self, text: str, max_words: int) -> str:
        """
        Truncate text to maximum word count if needed.

        Args:
            text: Text to potentially truncate
            max_words: Maximum number of words

        Returns:
            Truncated text
        """
        words = text.split()
        if len(words) <= max_words:
            return text

        return " ".join(words[:max_words])
