"""Tests for configuration loading and validation."""

import tempfile
from pathlib import Path

import pytest
import yaml

from src.utils.config import load_config, validate_config


@pytest.fixture
def valid_config() -> dict:
    """Return a minimal valid configuration."""
    return {
        "pipelines": {
            "summarizer": {"type": "summary"},
        },
        "tasks": [
            {"pipeline": "summarizer"},
        ],
    }


@pytest.fixture
def config_file(valid_config: dict) -> str:
    """Write a valid config to a temporary YAML file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(valid_config, f)
        return f.name


class TestValidateConfig:
    def test_valid_config(self, valid_config: dict) -> None:
        validate_config(valid_config)

    def test_missing_pipelines(self) -> None:
        with pytest.raises(ValueError, match="pipelines"):
            validate_config({"tasks": [{"pipeline": "x"}]})

    def test_missing_tasks(self) -> None:
        with pytest.raises(ValueError, match="tasks"):
            validate_config({"pipelines": {"x": {"type": "summary"}}})

    def test_pipeline_missing_type(self) -> None:
        config = {
            "pipelines": {"x": {"path": "model"}},
            "tasks": [{"pipeline": "x"}],
        }
        with pytest.raises(ValueError, match="type"):
            validate_config(config)

    def test_task_missing_pipeline_and_action(self) -> None:
        config = {
            "pipelines": {"x": {"type": "summary"}},
            "tasks": [{"select": ".*"}],
        }
        with pytest.raises(ValueError, match="pipeline.*action"):
            validate_config(config)

    def test_non_dict_config(self) -> None:
        with pytest.raises(ValueError, match="mapping"):
            validate_config("not a dict")


class TestLoadConfig:
    def test_load_valid_file(self, config_file: str) -> None:
        config = load_config(config_file)
        assert "pipelines" in config
        assert "tasks" in config

    def test_file_not_found(self) -> None:
        with pytest.raises(FileNotFoundError):
            load_config("/nonexistent/path.yaml")
