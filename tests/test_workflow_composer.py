"""Tests for workflow composition."""

import pytest

from txtai.workflow import Task, Workflow

from src.workflows.composer import compose_workflow, compose_from_config


class TestComposeWorkflow:
    def test_basic_composition(self) -> None:
        task = Task(action=lambda x: x)
        workflow = compose_workflow([task], name="test")
        assert isinstance(workflow, Workflow)

    def test_empty_tasks_raises(self) -> None:
        with pytest.raises(ValueError, match="at least one task"):
            compose_workflow([])

    def test_custom_batch_size(self) -> None:
        task = Task(action=lambda x: x)
        workflow = compose_workflow([task], batch=50)
        assert workflow is not None


class TestComposeFromConfig:
    def test_config_driven(self) -> None:
        task = Task(action=lambda x: x)
        config = {"batch": 25, "name": "config-test"}
        workflow = compose_from_config(config, [task])
        assert isinstance(workflow, Workflow)
