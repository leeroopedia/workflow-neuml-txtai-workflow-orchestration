#!/usr/bin/env python3
"""
URL extraction and summarization pipeline.

This example shows a two-step workflow:
1. Extract text from URLs using Textractor
2. Summarize the extracted text using Summary

UrlTask ensures only URL-formatted inputs are processed by the
text extraction step. Non-URL inputs pass through unchanged.

Requirements:
    pip install txtai[pipeline]
"""

from txtai.pipeline import Summary, Textractor
from txtai.workflow import Task, UrlTask, Workflow


def main() -> None:
    # Step 1: Define pipelines
    textractor = Textractor(paragraphs=True)
    summary = Summary("sshleifer/distilbart-cnn-12-6")

    # Step 2: Create tasks
    # UrlTask filters for URL inputs — non-URLs are skipped by this task
    extract_task = UrlTask(action=textractor)
    summarize_task = Task(action=summary)

    # Step 3: Compose the workflow
    workflow = Workflow(
        tasks=[extract_task, summarize_task],
        batch=5,
        name="url-summarization",
    )

    # Step 4: Execute
    urls = [
        "https://en.wikipedia.org/wiki/Natural_language_processing",
        "https://en.wikipedia.org/wiki/Machine_learning",
    ]

    print("=== URL Extraction + Summarization Workflow ===\n")
    for i, result in enumerate(workflow(urls)):
        print(f"Result {i + 1}: {result}\n")


if __name__ == "__main__":
    main()
