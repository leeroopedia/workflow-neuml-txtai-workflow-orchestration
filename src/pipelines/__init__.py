"""
Pipeline factory and helpers for instantiating txtai processing pipelines.

Supported pipeline types:
- Textractor: Extract and segment text from files, URLs, and raw content
- Summary: Abstractive text summarization
- Translation: Multi-language text translation
- LLM: Large language model text generation
"""

from src.pipelines.factory import create_pipeline, PipelineConfig

__all__ = ["create_pipeline", "PipelineConfig"]
