#!/usr/bin/env python3
"""
Programmatic workflow composition using the src library.

This example shows how to use the project's src modules to build
a workflow from a YAML configuration file, demonstrating the
config-driven approach to workflow orchestration.

Requirements:
    pip install txtai[pipeline]
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config
from src.pipelines.factory import create_pipelines_from_config
from src.tasks.builder import build_tasks
from src.workflows.composer import compose_from_config
from src.workflows.runner import run_workflow


def main() -> None:
    config_path = Path(__file__).resolve().parent.parent / "config" / "default.yaml"

    print("=== Config-Driven Workflow ===\n")
    print(f"Loading configuration from: {config_path}\n")

    # Load and validate configuration
    config = load_config(str(config_path))

    # Create pipelines from config
    pipelines = create_pipelines_from_config(config["pipelines"])
    print(f"Created {len(pipelines)} pipelines: {', '.join(pipelines.keys())}")

    # Build tasks referencing those pipelines
    tasks = build_tasks(config["tasks"], pipelines)
    print(f"Built {len(tasks)} tasks")

    # Compose the workflow
    workflow = compose_from_config(config.get("workflow", {}), tasks)
    print(f"Workflow composed: {config.get('workflow', {}).get('name', 'unnamed')}\n")

    # Execute with sample inputs
    inputs = ["https://en.wikipedia.org/wiki/Workflow"]
    print(f"Processing {len(inputs)} inputs...\n")

    results = run_workflow(workflow, inputs, collect=True)

    for i, result in enumerate(results):
        print(f"--- Result {i + 1} ---")
        print(result)
        print()


if __name__ == "__main__":
    main()
