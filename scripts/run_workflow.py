#!/usr/bin/env python3
"""
Run a txtai workflow from a YAML configuration file.

Usage:
    python scripts/run_workflow.py --config config/default.yaml --input "https://example.com"
    python scripts/run_workflow.py --config config/default.yaml --input-file urls.txt
    python scripts/run_workflow.py --help

The workflow processes input elements through a configured pipeline of
tasks (text extraction, summarization, translation, etc.) and prints
the results to stdout.
"""

import argparse
import json
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.logging import setup_logging
from src.utils.config import load_config
from src.pipelines.factory import create_pipelines_from_config
from src.tasks.builder import build_tasks
from src.workflows.composer import compose_from_config
from src.workflows.runner import run_workflow

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        required=True,
        help="Path to YAML workflow configuration file",
    )

    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--input",
        nargs="+",
        dest="inputs",
        help="Input elements (URLs, file paths, or text strings)",
    )
    input_group.add_argument(
        "--input-file",
        help="Path to a file containing one input element per line",
    )

    parser.add_argument(
        "--output",
        help="Path to write results as JSON. If not set, prints to stdout.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )

    return parser.parse_args()


def load_inputs(args: argparse.Namespace) -> list[str]:
    """Load input elements from arguments or file."""
    if args.inputs:
        return args.inputs

    input_path = Path(args.input_file)
    if not input_path.exists():
        logger.error("Input file not found: %s", args.input_file)
        sys.exit(1)

    lines = input_path.read_text().strip().splitlines()
    # Filter empty lines and comments
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def main() -> None:
    args = parse_args()
    setup_logging(args.log_level)

    logger.info("Loading configuration from %s", args.config)
    config = load_config(args.config)

    # Step 1: Create pipelines
    logger.info("Creating pipelines...")
    pipelines = create_pipelines_from_config(config["pipelines"])

    # Step 2: Build tasks
    logger.info("Building tasks...")
    tasks = build_tasks(config["tasks"], pipelines)

    # Step 3: Compose workflow
    logger.info("Composing workflow...")
    workflow = compose_from_config(config.get("workflow", {}), tasks)

    # Step 4: Load inputs and execute
    elements = load_inputs(args)
    logger.info("Processing %d input elements...", len(elements))

    results = run_workflow(workflow, elements, collect=True)

    # Output results
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(results, f, indent=2, default=str)
        logger.info("Results written to %s", args.output)
    else:
        for i, result in enumerate(results):
            print(f"\n--- Result {i + 1} ---")
            print(result)

    logger.info("Workflow execution complete")


if __name__ == "__main__":
    main()
