"""Tests for the pipeline factory."""

import pytest

from src.pipelines.factory import PipelineConfig, create_pipeline, PIPELINE_REGISTRY


class TestPipelineConfig:
    def test_defaults(self) -> None:
        cfg = PipelineConfig(type="summary")
        assert cfg.type == "summary"
        assert cfg.name == ""
        assert cfg.params == {}

    def test_with_params(self) -> None:
        cfg = PipelineConfig(
            type="translation",
            name="my-translator",
            params={"path": "Helsinki-NLP/opus-mt-en-es"},
        )
        assert cfg.params["path"] == "Helsinki-NLP/opus-mt-en-es"


class TestPipelineRegistry:
    def test_supported_types(self) -> None:
        expected = {"textractor", "summary", "translation", "llm"}
        assert expected.issubset(set(PIPELINE_REGISTRY.keys()))


class TestCreatePipeline:
    def test_unknown_type(self) -> None:
        cfg = PipelineConfig(type="nonexistent")
        with pytest.raises(ValueError, match="Unknown pipeline type"):
            create_pipeline(cfg)
