#!/usr/bin/env python3
"""
Multi-step pipeline: Extract, Summarize, and Translate.

Demonstrates chaining three pipelines in a single workflow:
1. Extract text from file paths (FileTask)
2. Summarize the extracted content
3. Translate summaries to Spanish

This is a typical ETL-style workflow for multilingual content processing.

Requirements:
    pip install txtai[pipeline]
"""

from txtai.pipeline import Summary, Textractor, Translation
from txtai.workflow import Task, FileTask, Workflow


def main() -> None:
    # Step 1: Define pipelines
    textractor = Textractor(sentences=True)
    summary = Summary("sshleifer/distilbart-cnn-12-6")
    translate = Translation()

    # Step 2: Create tasks
    extract_task = FileTask(action=textractor)
    summarize_task = Task(action=summary)
    translate_task = Task(action=translate)

    # Step 3: Compose the workflow
    workflow = Workflow(
        tasks=[extract_task, summarize_task, translate_task],
        batch=10,
        name="extract-summarize-translate",
    )

    # Step 4: Execute with file paths
    # Replace these with actual file paths on your system
    files = [
        "/path/to/document1.txt",
        "/path/to/document2.pdf",
    ]

    print("=== Multi-Step Pipeline: Extract → Summarize → Translate ===\n")
    print("NOTE: Replace file paths in this example with real files.\n")

    try:
        for i, result in enumerate(workflow(files)):
            print(f"Result {i + 1}: {result}\n")
    except Exception as e:
        print(f"Expected error with placeholder paths: {e}")
        print("Replace the file paths above with real documents to run this example.")


if __name__ == "__main__":
    main()
