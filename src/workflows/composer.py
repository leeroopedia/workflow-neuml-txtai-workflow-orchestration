"""
Workflow composition - assembling tasks into an executable workflow.

Takes an ordered list of tasks and creates a txtai Workflow instance
with configurable batch processing and concurrency settings.
"""

import logging
from typing import Any, Callable

from txtai.workflow import Workflow, Task

logger = logging.getLogger(__name__)


def compose_workflow(
    tasks: list[Task],
    batch: int = 100,
    workers: int | None = None,
    name: str | None = None,
    stream: Callable | None = None,
) -> Workflow:
    """Compose a txtai Workflow from an ordered list of tasks.

    The workflow chains tasks sequentially: each element passes through
    every task in order. Tasks may filter elements (e.g., UrlTask only
    processes URLs), and unmatched elements pass through unchanged.

    Args:
        tasks: Ordered list of Task instances forming the processing pipeline.
        batch: Number of elements to process per batch. Larger batches
            improve throughput but use more memory. Default is 100.
        workers: Number of concurrent workers for parallel task execution.
            Defaults to the maximum number of actions across all tasks.
        name: Workflow identifier used in logging and scheduling.
        stream: Optional callable to preprocess elements before batching.

    Returns:
        Configured Workflow instance ready for execution.

    Example:
        >>> from txtai.workflow import Task
        >>> from txtai.pipeline import Summary
        >>> tasks = [Task(action=Summary())]
        >>> workflow = compose_workflow(tasks, batch=50, name="summarize-pipeline")
    """
    if not tasks:
        raise ValueError("At least one task is required to compose a workflow")

    workflow = Workflow(
        tasks=tasks,
        batch=batch,
        workers=workers,
        name=name,
        stream=stream,
    )

    logger.info(
        "Composed workflow '%s': %d tasks, batch=%d, workers=%s",
        name or "(unnamed)",
        len(tasks),
        batch,
        workers or "auto",
    )
    return workflow


def compose_from_config(
    config: dict[str, Any],
    tasks: list[Task],
) -> Workflow:
    """Compose a workflow from a configuration dictionary and pre-built tasks.

    Args:
        config: Workflow configuration with optional keys:
            - batch (int): Batch size, default 100
            - workers (int): Concurrent workers
            - name (str): Workflow name
        tasks: Pre-built list of Task instances.

    Returns:
        Configured Workflow instance.
    """
    return compose_workflow(
        tasks=tasks,
        batch=config.get("batch", 100),
        workers=config.get("workers"),
        name=config.get("name"),
    )
