#!/usr/bin/env python3
"""
Basic example: Summarize text using a txtai workflow.

This example demonstrates the simplest possible workflow — a single
summarization pipeline wrapped in a task and executed as a workflow.

Requirements:
    pip install txtai[pipeline]
"""

from txtai.pipeline import Summary
from txtai.workflow import Task, Workflow


def main() -> None:
    # Step 1: Define the pipeline
    summary = Summary("sshleifer/distilbart-cnn-12-6")

    # Step 2: Wrap in a task
    task = Task(action=summary)

    # Step 3: Compose the workflow
    workflow = Workflow(tasks=[task], batch=10, name="basic-summarization")

    # Step 4: Execute with input text
    articles = [
        (
            "Natural language processing (NLP) is a subfield of linguistics, computer "
            "science, and artificial intelligence concerned with the interactions between "
            "computers and human language, in particular how to program computers to "
            "process and analyze large amounts of natural language data. The result is a "
            "computer capable of understanding the contents of documents, including the "
            "contextual nuances of the language within them. Challenges in NLP frequently "
            "involve speech recognition, natural language understanding, and natural "
            "language generation."
        ),
        (
            "Machine learning is a subset of artificial intelligence that provides systems "
            "the ability to automatically learn and improve from experience without being "
            "explicitly programmed. Machine learning focuses on the development of computer "
            "programs that can access data and use it to learn for themselves. The process "
            "of learning begins with observations or data, such as examples, direct "
            "experience, or instruction, in order to look for patterns in data and make "
            "better decisions in the future."
        ),
    ]

    print("=== Basic Summarization Workflow ===\n")
    for i, result in enumerate(workflow(articles)):
        print(f"Summary {i + 1}: {result}\n")


if __name__ == "__main__":
    main()
