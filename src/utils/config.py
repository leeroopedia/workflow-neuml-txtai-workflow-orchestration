"""
Configuration loading and validation utilities.

Handles reading YAML workflow configuration files and validating
their structure against expected schemas.
"""

import logging
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


def load_config(path: str) -> dict[str, Any]:
    """Load a YAML configuration file.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        FileNotFoundError: If the configuration file does not exist.
        yaml.YAMLError: If the file contains invalid YAML.
    """
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    logger.info("Loading configuration from %s", path)
    with open(config_path) as f:
        config = yaml.safe_load(f)

    validate_config(config)
    return config


def validate_config(config: dict[str, Any]) -> None:
    """Validate a workflow configuration dictionary.

    Checks that required top-level keys are present and that pipeline
    and task definitions have the minimum required fields.

    Args:
        config: Configuration dictionary to validate.

    Raises:
        ValueError: If the configuration is missing required fields.
    """
    if not isinstance(config, dict):
        raise ValueError("Configuration must be a YAML mapping (dictionary)")

    if "pipelines" not in config:
        raise ValueError("Configuration must include a 'pipelines' section")

    if "tasks" not in config:
        raise ValueError("Configuration must include a 'tasks' section")

    for name, pipeline_cfg in config["pipelines"].items():
        if "type" not in pipeline_cfg:
            raise ValueError(f"Pipeline '{name}' must specify a 'type' field")

    for i, task_cfg in enumerate(config["tasks"]):
        if "pipeline" not in task_cfg and "action" not in task_cfg:
            raise ValueError(
                f"Task at index {i} must specify a 'pipeline' or 'action' field"
            )

    logger.info(
        "Configuration validated: %d pipelines, %d tasks",
        len(config["pipelines"]),
        len(config["tasks"]),
    )
