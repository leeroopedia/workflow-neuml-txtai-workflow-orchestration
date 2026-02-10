"""Tests for the task builder."""

import pytest

from src.tasks.builder import build_task, build_tasks, TASK_REGISTRY


class TestTaskRegistry:
    def test_base_types(self) -> None:
        assert "task" in TASK_REGISTRY
        assert "url" in TASK_REGISTRY
        assert "file" in TASK_REGISTRY


class TestBuildTask:
    def test_build_basic_task(self) -> None:
        action = lambda x: x  # noqa: E731
        task = build_task(action=action, task_type="task")
        assert task is not None

    def test_unknown_task_type(self) -> None:
        with pytest.raises(ValueError, match="Unknown task type"):
            build_task(action=lambda x: x, task_type="nonexistent")


class TestBuildTasks:
    def test_build_from_config(self) -> None:
        dummy_pipeline = lambda x: x  # noqa: E731
        pipelines = {"processor": dummy_pipeline}
        configs = [{"pipeline": "processor", "type": "task"}]

        tasks = build_tasks(configs, pipelines)
        assert len(tasks) == 1

    def test_missing_pipeline_reference(self) -> None:
        configs = [{"pipeline": "missing"}]
        with pytest.raises(ValueError, match="missing"):
            build_tasks(configs, {})

    def test_missing_action_and_pipeline(self) -> None:
        configs = [{"type": "task"}]
        with pytest.raises(ValueError, match="pipeline.*action"):
            build_tasks(configs, {})
