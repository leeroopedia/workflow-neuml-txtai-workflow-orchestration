"""
Workflow execution engine.

Provides functions to run workflows on data elements, collect results,
and optionally schedule recurring execution via cron expressions.
"""

import logging
from typing import Any, Iterable

from txtai.workflow import Workflow

logger = logging.getLogger(__name__)


def run_workflow(
    workflow: Workflow,
    elements: Iterable[Any],
    collect: bool = True,
) -> list[Any] | None:
    """Execute a workflow on input elements.

    Processes elements through all workflow tasks in sequence.
    Each element passes through every task, with tasks optionally
    filtering which elements they process.

    Args:
        workflow: Composed Workflow instance to execute.
        elements: Input data elements (strings, tuples, dicts, etc.).
        collect: If True, collect all results into a list and return them.
            If False, iterate through results (for side effects) and return None.

    Returns:
        List of transformed elements if collect is True, otherwise None.

    Example:
        >>> results = run_workflow(workflow, ["https://example.com/article"])
        >>> for result in results:
        ...     print(result)
    """
    logger.info("Starting workflow execution with %s", _describe_elements(elements))

    if collect:
        results = list(workflow(elements))
        logger.info("Workflow completed: %d results produced", len(results))
        return results

    # Stream mode - process without collecting
    count = 0
    for _ in workflow(elements):
        count += 1

    logger.info("Workflow completed: %d elements processed", count)
    return None


def schedule_workflow(
    workflow: Workflow,
    cron: str,
    elements: Iterable[Any],
    iterations: int | None = None,
) -> None:
    """Schedule a workflow for recurring execution.

    Runs the workflow at intervals defined by a cron expression.
    This is a blocking call that continues until the iteration
    limit is reached or the process is interrupted.

    Args:
        workflow: Composed Workflow instance to execute.
        cron: Cron expression defining the schedule (e.g., '0 * * * *' for hourly).
        elements: Input data elements to process each run.
        iterations: Maximum number of runs. None for indefinite execution.

    Example:
        >>> schedule_workflow(workflow, "*/30 * * * *", urls, iterations=10)
    """
    logger.info(
        "Scheduling workflow '%s' with cron='%s', iterations=%s",
        getattr(workflow, "name", "(unnamed)"),
        cron,
        iterations or "unlimited",
    )
    workflow.schedule(cron=cron, elements=elements, iterations=iterations)


def _describe_elements(elements: Iterable[Any]) -> str:
    """Create a human-readable description of input elements."""
    if isinstance(elements, (list, tuple)):
        return f"{len(elements)} elements"
    return "streamed elements"
