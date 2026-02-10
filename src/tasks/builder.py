"""
Task builder for creating txtai Task objects from configuration.

Tasks wrap pipeline actions and control how data flows through
the workflow, including input filtering, result merging, and
concurrency settings.
"""

import logging
from typing import Any, Callable

from txtai.workflow import Task, UrlTask, FileTask

logger = logging.getLogger(__name__)

# Registry of task type names to their classes
TASK_REGISTRY: dict[str, type] = {
    "task": Task,
    "url": UrlTask,
    "file": FileTask,
}


# Attempt to register optional task types available in txtai
def _register_optional_tasks() -> None:
    """Register optional task types that may not be available in all txtai versions."""
    optional_tasks = {
        "image": "txtai.workflow.ImageTask",
        "retrieve": "txtai.workflow.RetrieveTask",
        "service": "txtai.workflow.ServiceTask",
        "storage": "txtai.workflow.StorageTask",
        "template": "txtai.workflow.TemplateTask",
        "export": "txtai.workflow.ExportTask",
        "console": "txtai.workflow.ConsoleTask",
    }
    for name, path in optional_tasks.items():
        try:
            module_path, class_name = path.rsplit(".", 1)
            import importlib
            module = importlib.import_module(module_path)
            TASK_REGISTRY[name] = getattr(module, class_name)
        except (ImportError, AttributeError):
            pass


_register_optional_tasks()


def build_task(
    action: Callable | list[Callable],
    task_type: str = "task",
    select: str | None = None,
    unpack: bool = True,
    merge: str = "hstack",
    concurrency: str | None = None,
    **kwargs: Any,
) -> Task:
    """Build a single txtai Task wrapping one or more pipeline actions.

    Args:
        action: Pipeline callable or list of callables to execute on elements.
        task_type: Type of task ('task', 'url', 'file', etc.).
        select: Regex pattern to filter which elements this task processes.
        unpack: Whether to extract data from (id, data, tag) tuples.
        merge: Strategy for combining results from multiple actions.
            'hstack' produces tuples, 'vstack' produces lists, 'concat' joins strings.
        concurrency: Execution method ('thread', 'process', or None for sequential).
        **kwargs: Additional keyword arguments passed to the Task constructor.

    Returns:
        Configured Task instance ready for inclusion in a Workflow.

    Raises:
        ValueError: If task_type is not recognized.

    Example:
        >>> from txtai.pipeline import Summary
        >>> summarizer = Summary()
        >>> task = build_task(action=summarizer, task_type="url")
    """
    task_type_lower = task_type.lower()

    if task_type_lower not in TASK_REGISTRY:
        raise ValueError(
            f"Unknown task type: '{task_type}'. "
            f"Supported types: {', '.join(sorted(TASK_REGISTRY.keys()))}"
        )

    task_cls = TASK_REGISTRY[task_type_lower]

    task = task_cls(
        action=action,
        select=select,
        unpack=unpack,
        merge=merge,
        concurrency=concurrency,
        **kwargs,
    )

    logger.info(
        "Built task: type=%s, actions=%d, merge=%s, concurrency=%s",
        task_type,
        len(action) if isinstance(action, list) else 1,
        merge,
        concurrency or "sequential",
    )
    return task


def build_tasks(
    task_configs: list[dict[str, Any]],
    pipelines: dict[str, Callable],
) -> list[Task]:
    """Build a list of Tasks from configuration, resolving pipeline references.

    Args:
        task_configs: List of task configuration dictionaries. Each must contain
            a 'pipeline' key (name referencing a pipeline) or 'action' key
            (direct callable). Optional keys: 'type', 'select', 'merge',
            'concurrency', 'unpack'.
        pipelines: Dictionary mapping pipeline names to instantiated callables.

    Returns:
        Ordered list of Task instances.

    Raises:
        ValueError: If a referenced pipeline name is not found.

    Example:
        >>> tasks = build_tasks(
        ...     [{"pipeline": "summarizer", "type": "url"}],
        ...     {"summarizer": summary_pipeline},
        ... )
    """
    tasks = []

    for i, cfg in enumerate(task_configs):
        # Resolve the action from pipeline name or direct reference
        if "pipeline" in cfg:
            pipeline_name = cfg["pipeline"]
            if pipeline_name not in pipelines:
                raise ValueError(
                    f"Task {i} references pipeline '{pipeline_name}' "
                    f"which was not found. Available: {', '.join(pipelines.keys())}"
                )
            action = pipelines[pipeline_name]
        elif "action" in cfg:
            action = cfg["action"]
        else:
            raise ValueError(f"Task {i} must have 'pipeline' or 'action' key")

        task = build_task(
            action=action,
            task_type=cfg.get("type", "task"),
            select=cfg.get("select"),
            unpack=cfg.get("unpack", True),
            merge=cfg.get("merge", "hstack"),
            concurrency=cfg.get("concurrency"),
        )
        tasks.append(task)

    logger.info("Built %d tasks from configuration", len(tasks))
    return tasks
