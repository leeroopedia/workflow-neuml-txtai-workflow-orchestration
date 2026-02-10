#!/usr/bin/env python3
"""
Schedule a txtai workflow for recurring execution using cron expressions.

Usage:
    python scripts/schedule_workflow.py --config config/default.yaml \\
        --input-file urls.txt --cron "0 * * * *"
    python scripts/schedule_workflow.py --config config/default.yaml \\
        --input "https://example.com" --cron "*/30 * * * *" --iterations 10
    python scripts/schedule_workflow.py --help

The workflow runs on the specified cron schedule until the iteration limit
is reached or the process is interrupted with Ctrl+C.
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.logging import setup_logging
from src.utils.config import load_config
from src.pipelines.factory import create_pipelines_from_config
from src.tasks.builder import build_tasks
from src.workflows.composer import compose_from_config
from src.workflows.runner import schedule_workflow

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
    parser.add_argument(
        "--cron",
        required=True,
        help='Cron expression for scheduling (e.g., "0 * * * *" for hourly)',
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=None,
        help="Maximum number of runs (default: unlimited)",
    )

    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--input",
        nargs="+",
        dest="inputs",
        help="Input elements to process each run",
    )
    input_group.add_argument(
        "--input-file",
        help="Path to file with one input element per line",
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
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def main() -> None:
    args = parse_args()
    setup_logging(args.log_level)

    logger.info("Loading configuration from %s", args.config)
    config = load_config(args.config)

    # Build the workflow
    pipelines = create_pipelines_from_config(config["pipelines"])
    tasks = build_tasks(config["tasks"], pipelines)
    workflow = compose_from_config(config.get("workflow", {}), tasks)

    # Load inputs and schedule
    elements = load_inputs(args)
    logger.info(
        "Scheduling workflow with cron='%s', %d inputs, iterations=%s",
        args.cron,
        len(elements),
        args.iterations or "unlimited",
    )

    try:
        schedule_workflow(workflow, args.cron, elements, iterations=args.iterations)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")


if __name__ == "__main__":
    main()
