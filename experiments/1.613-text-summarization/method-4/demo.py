"""
Demo script for TextSummarizer (Method 4)

Run this to test with actual Ollama service.
"""

from text_summarizer import TextSummarizer


def main():
    # Sample text about AI
    text = """
    Artificial intelligence has made remarkable progress in recent years.
    Machine learning algorithms can now perform tasks that were once thought
    to require human intelligence, such as image recognition, natural language
    processing, and game playing. Deep learning, a subset of machine learning,
    has been particularly successful due to its ability to learn hierarchical
    representations from data. However, challenges remain, including the need
    for large amounts of training data, significant computational resources,
    and ongoing concerns about algorithmic bias and model interpretability.
    Despite these challenges, AI continues to advance rapidly, with applications
    spanning healthcare, finance, transportation, and many other domains.
    """

    print("=" * 70)
    print("TextSummarizer Demo - Method 4 (Adaptive TDD)")
    print("=" * 70)
    print()

    try:
        # Initialize summarizer
        print("Initializing TextSummarizer with llama3.2...")
        summarizer = TextSummarizer(model="llama3.2")
        print("✓ Initialized successfully")
        print()

        # Test 1: Concise summary
        print("-" * 70)
        print("Test 1: Concise Summary (50 words)")
        print("-" * 70)
        result = summarizer.summarize(text, max_words=50, style="concise")
        print(f"Summary: {result['summary']}")
        print(f"Word Count: {result['word_count']}")
        print(f"Compression Ratio: {result['compression_ratio']}")
        print(f"Model: {result['model']}")
        print(f"Style: {result['style']}")
        print()

        # Test 2: Bullet points
        print("-" * 70)
        print("Test 2: Bullet Points (75 words)")
        print("-" * 70)
        result = summarizer.summarize(text, max_words=75, style="bullet_points")
        print(f"Summary:\n{result['summary']}")
        print(f"Word Count: {result['word_count']}")
        print(f"Compression Ratio: {result['compression_ratio']}")
        print()

        # Test 3: Detailed summary
        print("-" * 70)
        print("Test 3: Detailed Summary (100 words)")
        print("-" * 70)
        result = summarizer.summarize(text, max_words=100, style="detailed")
        print(f"Summary: {result['summary']}")
        print(f"Word Count: {result['word_count']}")
        print(f"Compression Ratio: {result['compression_ratio']}")
        print()

        # Test 4: Temperature variation
        print("-" * 70)
        print("Test 4: High Temperature (creative, 50 words)")
        print("-" * 70)
        result = summarizer.summarize(text, max_words=50, temperature=0.8)
        print(f"Summary: {result['summary']}")
        print(f"Word Count: {result['word_count']}")
        print()

        print("=" * 70)
        print("All demos completed successfully!")
        print("=" * 70)

    except RuntimeError as e:
        print(f"❌ Runtime Error: {e}")
        print()
        print("Make sure:")
        print("1. Ollama is installed: curl -fsSL https://ollama.com/install.sh | sh")
        print("2. Ollama service is running: ollama serve")
        print("3. Model is pulled: ollama pull llama3.2")

    except ValueError as e:
        print(f"❌ Validation Error: {e}")

    except Exception as e:
        print(f"❌ Unexpected Error: {e}")


if __name__ == "__main__":
    main()
