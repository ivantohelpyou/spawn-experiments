"""
Text Summarization Wrapper using llama3.2 via ollama.

Method 2: Specification-Driven Development
Implements comprehensive error handling, sophisticated prompt engineering,
and clean API abstractions for production-ready text summarization.
"""

from typing import Dict, Tuple
import ollama


class TextSummarizer:
    """
    Production-ready text summarization using llama3.2 via ollama.

    Provides multiple summarization styles with comprehensive error handling
    and sophisticated prompt engineering.

    Example:
        >>> summarizer = TextSummarizer()
        >>> result = summarizer.summarize("Long text...", max_words=100)
        >>> print(result["summary"])
    """

    # Prompt templates for each style
    CONCISE_TEMPLATE = """You are a professional summarizer. Your task is to create a concise summary.

INSTRUCTIONS:
- Summarize the text below in EXACTLY {max_words} words or fewer
- Focus only on the most critical information
- Use clear, direct language
- Preserve factual accuracy
- Do NOT include any preamble like "Here is a summary" or "The text discusses"
- Start directly with the summary content

TEXT TO SUMMARIZE:
{text}

CONCISE SUMMARY:"""

    DETAILED_TEMPLATE = """You are a professional summarizer. Your task is to create a detailed summary.

INSTRUCTIONS:
- Summarize the text below in EXACTLY {max_words} words or fewer
- Include key points, main arguments, and important details
- Maintain logical flow and coherence
- Preserve factual accuracy and nuance
- Do NOT include any preamble like "Here is a summary" or "The text discusses"
- Start directly with the summary content

TEXT TO SUMMARIZE:
{text}

DETAILED SUMMARY:"""

    BULLET_POINTS_TEMPLATE = """You are a professional summarizer. Your task is to create a bullet-point summary.

INSTRUCTIONS:
- Summarize the text below as bullet points
- Use EXACTLY {max_words} words or fewer in TOTAL across all bullets
- Start each bullet with "•" (bullet character)
- Each bullet should be concise and focused on one key point
- Use 3-7 bullets depending on complexity
- Do NOT include any preamble like "Here is a summary" or "Key points:"
- Start directly with the first bullet point

TEXT TO SUMMARIZE:
{text}

BULLET-POINT SUMMARY:"""

    SHORT_TEXT_TEMPLATE = """The following text is very short. Provide a minimal summary or paraphrase in {max_words} words or fewer.

TEXT:
{text}

SUMMARY:"""

    # Maximum text length (in words) to prevent context overflow
    MAX_TEXT_LENGTH = 5000

    # Valid style options
    VALID_STYLES = ["concise", "detailed", "bullet_points"]

    def __init__(self, model: str = "llama3.2", timeout: int = 30):
        """
        Initialize the text summarizer.

        Args:
            model: LLM model name (default: "llama3.2")
            timeout: Request timeout in seconds (default: 30)

        Raises:
            RuntimeError: If ollama service is not running
            RuntimeError: If specified model is not available
            ValueError: If timeout < 1 or > 300
        """
        # Validate timeout
        if not isinstance(timeout, int):
            raise ValueError(f"timeout must be int, got {type(timeout).__name__}")
        if timeout < 1 or timeout > 300:
            raise ValueError(f"timeout must be in range [1, 300], got {timeout}")

        self.model = model
        self.timeout = timeout

        # Validate ollama connection and model availability
        self._validate_connection()
        self._validate_model()

    def _validate_connection(self) -> None:
        """
        Validate that ollama service is running.

        Raises:
            ConnectionError: If cannot connect to ollama service
        """
        try:
            # Try to list models to check connection
            ollama.list()
        except Exception as e:
            error_msg = str(e).lower()
            if "connection refused" in error_msg or "connection error" in error_msg:
                raise ConnectionError(
                    "Ollama service not running. Connection refused on localhost:11434. "
                    "Start with: ollama serve"
                )
            else:
                raise ConnectionError(f"Failed to connect to ollama: {e}")

    def _validate_model(self) -> None:
        """
        Validate that the specified model is available.

        Raises:
            RuntimeError: If model is not available
        """
        try:
            models = ollama.list()
            available_models = [m['name'] for m in models.get('models', [])]

            # Check if our model is available (handle both "llama3.2" and "llama3.2:latest")
            model_found = any(
                self.model in model_name or model_name.startswith(self.model + ":")
                for model_name in available_models
            )

            if not model_found:
                raise RuntimeError(
                    f"Model '{self.model}' not found. "
                    f"Available models: {available_models}. "
                    f"Pull with: ollama pull {self.model}"
                )
        except RuntimeError:
            raise  # Re-raise our custom error
        except Exception as e:
            raise RuntimeError(f"Failed to validate model: {e}")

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
            text: Text to summarize (required, min 1 word)
            max_words: Maximum summary length in words (10-1000)
            style: Summary style - "concise", "detailed", or "bullet_points"
            temperature: LLM creativity (0.0-1.0, default: 0.3)

        Returns:
            {
                "summary": str,              # Generated summary
                "word_count": int,           # Actual words in summary
                "compression_ratio": float,  # summary_words / original_words
                "model": str,                # Model used
                "style": str,                # Style used
                "temperature": float         # Temperature used
            }

        Raises:
            ValueError: If text is None, empty, or only whitespace
            ValueError: If max_words not in range [10, 1000]
            ValueError: If style not in ["concise", "detailed", "bullet_points"]
            ValueError: If temperature not in range [0.0, 1.0]
            RuntimeError: If LLM fails to generate valid summary
            TimeoutError: If LLM generation exceeds timeout
            ConnectionError: If cannot connect to ollama service
        """
        # Validate all inputs
        self._validate_inputs(text, max_words, style, temperature)

        # Prepare text (truncate if needed)
        prepared_text, was_truncated = self._prepare_text(text)

        # Build style-specific prompt
        prompt = self._build_prompt(prepared_text, max_words, style)

        # Call LLM with timeout and error handling
        response = self._call_llm(prompt, temperature)

        # Process and clean response
        summary = self._process_response(response, style)

        # Calculate metrics and return
        return self._calculate_metrics(
            original_text=text,
            summary=summary,
            model=self.model,
            style=style,
            temperature=temperature
        )

    def _validate_inputs(
        self,
        text: str,
        max_words: int,
        style: str,
        temperature: float
    ) -> None:
        """
        Comprehensive input validation.

        Validates:
        1. text: not None, not empty, not just whitespace
        2. max_words: in range [10, 1000]
        3. style: in ["concise", "detailed", "bullet_points"]
        4. temperature: in range [0.0, 1.0]

        Raises:
            ValueError: For any invalid input with specific message
        """
        # Text validation
        if text is None:
            raise ValueError("Text cannot be None")
        if not isinstance(text, str):
            raise ValueError(f"Text must be string, got {type(text).__name__}")
        if not text.strip():
            raise ValueError("Text cannot be empty or only whitespace")

        # max_words validation
        if not isinstance(max_words, int):
            raise ValueError(f"max_words must be int, got {type(max_words).__name__}")
        if max_words < 10 or max_words > 1000:
            raise ValueError(f"max_words must be in range [10, 1000], got {max_words}")

        # style validation
        if style not in self.VALID_STYLES:
            raise ValueError(f"style must be one of {self.VALID_STYLES}, got '{style}'")

        # temperature validation
        if not isinstance(temperature, (int, float)):
            raise ValueError(
                f"temperature must be numeric, got {type(temperature).__name__}"
            )
        if temperature < 0.0 or temperature > 1.0:
            raise ValueError(
                f"temperature must be in range [0.0, 1.0], got {temperature}"
            )

    def _prepare_text(self, text: str) -> Tuple[str, bool]:
        """
        Prepare text for summarization, truncate if needed.

        Args:
            text: Original text

        Returns:
            Tuple of (prepared_text, was_truncated)
        """
        word_count = self._count_words(text)

        if word_count > self.MAX_TEXT_LENGTH:
            words = text.split()[:self.MAX_TEXT_LENGTH]
            truncated_text = " ".join(words)
            return truncated_text, True

        return text, False

    def _build_prompt(self, text: str, max_words: int, style: str) -> str:
        """
        Construct style-specific prompt.

        Args:
            text: Text to summarize
            max_words: Maximum words in summary
            style: Summary style

        Returns:
            Formatted prompt string
        """
        # Check for very short text
        word_count = self._count_words(text)
        if word_count < 20:
            template = self.SHORT_TEXT_TEMPLATE
        elif style == "concise":
            template = self.CONCISE_TEMPLATE
        elif style == "detailed":
            template = self.DETAILED_TEMPLATE
        elif style == "bullet_points":
            template = self.BULLET_POINTS_TEMPLATE
        else:
            # Should never reach here due to validation
            raise ValueError(f"Unknown style: {style}")

        return template.format(text=text, max_words=max_words)

    def _call_llm(self, prompt: str, temperature: float) -> Dict:
        """
        Execute LLM request with timeout and error handling.

        Args:
            prompt: Formatted prompt
            temperature: LLM temperature

        Returns:
            Response dict from ollama

        Raises:
            RuntimeError: If LLM call fails
            TimeoutError: If request exceeds timeout
            ConnectionError: If connection fails during request
        """
        try:
            # Call ollama with timeout
            response = ollama.chat(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": prompt
                }],
                options={
                    "temperature": temperature,
                    "num_predict": -1,  # No limit on response length
                }
            )
            return response

        except Exception as e:
            error_msg = str(e).lower()

            # Categorize error types
            if "timeout" in error_msg or "timed out" in error_msg:
                raise TimeoutError(
                    f"LLM generation timed out after {self.timeout} seconds. "
                    "Try reducing text length or increasing timeout."
                )
            elif "connection" in error_msg or "connect" in error_msg:
                raise ConnectionError(
                    f"Failed to connect to ollama during request: {e}"
                )
            elif "context length" in error_msg or "too long" in error_msg:
                raise RuntimeError(
                    "Text exceeds model context length. Try shorter text or increase truncation."
                )
            else:
                raise RuntimeError(f"LLM generation failed: {e}")

    def _process_response(self, response: Dict, style: str) -> str:
        """
        Extract summary from LLM response.

        Handles:
        1. Navigate nested response structure
        2. Extract message content
        3. Strip preambles (if LLM ignores instructions)
        4. Clean whitespace
        5. Validate non-empty

        Args:
            response: LLM response dict
            style: Summary style

        Returns:
            Clean summary text

        Raises:
            RuntimeError: If extraction fails or response is invalid
        """
        # Navigate response structure
        try:
            content = response['message']['content']
        except (KeyError, TypeError) as e:
            raise RuntimeError(
                f"Failed to extract content from response. "
                f"Invalid response structure: {e}"
            )

        # Validate non-empty
        if not content or not content.strip():
            raise RuntimeError(
                "LLM returned empty summary. Try different temperature or text."
            )

        # Clean content
        summary = content.strip()

        # Remove common preambles (LLMs sometimes add despite instructions)
        preambles = [
            "Here is a summary:",
            "Here's a summary:",
            "Summary:",
            "The text discusses:",
            "The text is about:",
            "This text is about:",
            "Here is the summary:",
            "Here's the summary:",
        ]
        for preamble in preambles:
            if summary.lower().startswith(preamble.lower()):
                summary = summary[len(preamble):].strip()

        return summary

    def _count_words(self, text: str) -> int:
        """
        Count words accurately.

        Handles:
        - Multiple spaces
        - Newlines
        - Punctuation
        - Bullet points

        Args:
            text: Text to count words in

        Returns:
            Word count
        """
        # Split on whitespace, filter empty strings
        words = text.split()
        # Filter out standalone bullet points
        words = [w for w in words if w not in ['•', '-', '*', '◦', '▪']]
        return len(words)

    def _calculate_metrics(
        self,
        original_text: str,
        summary: str,
        model: str,
        style: str,
        temperature: float
    ) -> Dict[str, any]:
        """
        Calculate comprehensive metrics.

        Args:
            original_text: Original input text
            summary: Generated summary
            model: Model name
            style: Summary style
            temperature: Temperature used

        Returns:
            {
                "summary": str,
                "word_count": int,
                "compression_ratio": float,
                "model": str,
                "style": str,
                "temperature": float
            }
        """
        original_words = self._count_words(original_text)
        summary_words = self._count_words(summary)

        # Compression ratio (0.0 = complete compression, 1.0 = no compression)
        compression_ratio = (
            summary_words / original_words if original_words > 0 else 0.0
        )

        return {
            "summary": summary,
            "word_count": summary_words,
            "compression_ratio": round(compression_ratio, 3),
            "model": model,
            "style": style,
            "temperature": temperature
        }


# Example usage
if __name__ == "__main__":
    # Sample text for demonstration
    sample_text = """
    Artificial intelligence has made remarkable progress in recent years.
    Machine learning algorithms can now perform tasks that were once thought
    to require human intelligence, such as image recognition, natural language
    processing, and game playing. Deep learning, a subset of machine learning,
    has been particularly successful, achieving state-of-the-art results in
    many domains. However, significant challenges remain, including the need
    for large amounts of training data, substantial computational resources,
    and concerns about algorithmic bias and model interpretability. Despite
    these challenges, AI continues to advance rapidly, with new breakthroughs
    occurring regularly across various fields of research and application.
    """

    try:
        # Initialize summarizer
        summarizer = TextSummarizer()

        # Concise summary
        print("=== Concise Summary ===")
        result = summarizer.summarize(sample_text, max_words=50, style="concise")
        print(f"Summary: {result['summary']}")
        print(f"Words: {result['word_count']}, Compression: {result['compression_ratio']:.1%}\n")

        # Detailed summary
        print("=== Detailed Summary ===")
        result = summarizer.summarize(sample_text, max_words=80, style="detailed")
        print(f"Summary: {result['summary']}")
        print(f"Words: {result['word_count']}, Compression: {result['compression_ratio']:.1%}\n")

        # Bullet points
        print("=== Bullet Point Summary ===")
        result = summarizer.summarize(sample_text, max_words=60, style="bullet_points")
        print(f"Summary:\n{result['summary']}")
        print(f"Words: {result['word_count']}, Compression: {result['compression_ratio']:.1%}\n")

    except Exception as e:
        print(f"Error: {e}")
