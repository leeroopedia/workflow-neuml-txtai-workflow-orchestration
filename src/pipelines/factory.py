"""
Pipeline factory for creating txtai processing pipeline instances.

Maps pipeline type names to their txtai classes and handles
instantiation with the appropriate configuration parameters.
"""

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

# Registry of supported pipeline types and their txtai module paths
PIPELINE_REGISTRY: dict[str, str] = {
    "textractor": "txtai.pipeline.Textractor",
    "summary": "txtai.pipeline.Summary",
    "translation": "txtai.pipeline.Translation",
    "llm": "txtai.pipeline.LLM",
    "transcription": "txtai.pipeline.Transcription",
    "caption": "txtai.pipeline.Caption",
    "labels": "txtai.pipeline.Labels",
    "similarity": "txtai.pipeline.Similarity",
    "entity": "txtai.pipeline.Entity",
    "tabular": "txtai.pipeline.Tabular",
}


@dataclass
class PipelineConfig:
    """Configuration for a single pipeline instance.

    Attributes:
        type: Pipeline type name (e.g., 'summary', 'translation').
        name: Identifier for this pipeline instance.
        params: Keyword arguments passed to the pipeline constructor.
    """

    type: str
    name: str = ""
    params: dict[str, Any] = field(default_factory=dict)


def create_pipeline(config: PipelineConfig) -> Any:
    """Create a txtai pipeline instance from configuration.

    Args:
        config: Pipeline configuration specifying type and parameters.

    Returns:
        Instantiated txtai pipeline object.

    Raises:
        ValueError: If the pipeline type is not recognized.
        ImportError: If the required txtai module is not installed.

    Example:
        >>> cfg = PipelineConfig(type="summary", params={"path": "sshleifer/distilbart-cnn-12-6"})
        >>> pipeline = create_pipeline(cfg)
    """
    pipeline_type = config.type.lower()

    if pipeline_type not in PIPELINE_REGISTRY:
        raise ValueError(
            f"Unknown pipeline type: '{config.type}'. "
            f"Supported types: {', '.join(sorted(PIPELINE_REGISTRY.keys()))}"
        )

    module_path = PIPELINE_REGISTRY[pipeline_type]
    logger.info("Creating pipeline: type=%s name=%s", config.type, config.name or "(default)")

    cls = _import_class(module_path)
    instance = cls(**config.params)

    logger.info("Pipeline '%s' created successfully", config.name or config.type)
    return instance


def create_pipelines_from_config(config: dict[str, dict]) -> dict[str, Any]:
    """Create multiple pipelines from a configuration dictionary.

    Args:
        config: Mapping of pipeline names to their configuration dicts.
            Each entry must have a 'type' key; remaining keys are constructor params.

    Returns:
        Dictionary mapping pipeline names to instantiated pipeline objects.

    Example:
        >>> pipelines_cfg = {
        ...     "summarizer": {"type": "summary", "path": "sshleifer/distilbart-cnn-12-6"},
        ...     "translator": {"type": "translation"},
        ... }
        >>> pipelines = create_pipelines_from_config(pipelines_cfg)
    """
    pipelines = {}
    for name, cfg in config.items():
        pipeline_type = cfg.pop("type")
        pipeline_config = PipelineConfig(type=pipeline_type, name=name, params=cfg)
        pipelines[name] = create_pipeline(pipeline_config)
        # Restore type key so config remains unmodified for re-use
        cfg["type"] = pipeline_type

    return pipelines


def _import_class(dotted_path: str) -> type:
    """Import a class from a dotted module path.

    Args:
        dotted_path: Full module path like 'txtai.pipeline.Summary'.

    Returns:
        The imported class.

    Raises:
        ImportError: If the module or class cannot be imported.
    """
    module_path, class_name = dotted_path.rsplit(".", 1)

    try:
        import importlib
        module = importlib.import_module(module_path)
        return getattr(module, class_name)
    except (ImportError, AttributeError) as e:
        raise ImportError(
            f"Could not import '{dotted_path}'. "
            f"Ensure txtai is installed: pip install txtai. Error: {e}"
        ) from e
