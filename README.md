# txtai Workflow Orchestration

> Compose and execute deterministic multi-step data processing pipelines using txtai's workflow and task framework.

## Overview

### What is this?

This project provides a structured way to build repeatable data processing pipelines that chain multiple AI operations together. Instead of writing custom glue code to connect text extraction, summarization, translation, and other NLP tasks, you define each step declaratively and let the workflow engine handle batching, concurrency, and scheduling.

### Why use this?

Building multi-step NLP pipelines typically requires writing boilerplate code for data flow, error handling, batch processing, and scheduling. This project eliminates that by providing:

- **Declarative configuration** — define pipelines and tasks in YAML instead of code
- **Automatic batching** — process large datasets efficiently without manual chunking
- **Concurrent execution** — parallelize independent task actions with thread or process pools
- **Cron scheduling** — run workflows on recurring schedules without external tools
- **Task filtering** — automatically route URLs, files, and text to the right processing step

### When to use this?

Use this when your processing steps are known in advance and follow a fixed sequence. Workflows are ideal for ETL-style processes where predictability and reproducibility matter more than dynamic decision-making.

**Example use cases:**

- Extract text from web pages, summarize, and translate to another language
- Process a batch of documents through entity extraction and classification
- Schedule hourly ingestion of URLs with automatic text extraction and indexing
- Chain LLM generation with post-processing steps like translation or summarization

---

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-neuml-txtai-workflow-orchestration.git
cd workflow-neuml-txtai-workflow-orchestration
pip install -r requirements.txt
```

### Basic Usage

**Run a workflow from config:**

```bash
python scripts/run_workflow.py \
    --config config/default.yaml \
    --input "https://en.wikipedia.org/wiki/Natural_language_processing"
```

**Run with multiple inputs:**

```bash
python scripts/run_workflow.py \
    --config config/default.yaml \
    --input "https://en.wikipedia.org/wiki/NLP" "https://en.wikipedia.org/wiki/Machine_learning"
```

**Run from an input file:**

```bash
python scripts/run_workflow.py \
    --config config/default.yaml \
    --input-file urls.txt \
    --output results.json
```

**Schedule recurring execution:**

```bash
python scripts/schedule_workflow.py \
    --config config/default.yaml \
    --input "https://en.wikipedia.org/wiki/NLP" \
    --cron "0 * * * *" \
    --iterations 5
```

---

## Project Structure

```
workflow-neuml-txtai-workflow-orchestration/
├── README.md
├── requirements.txt
├── .gitignore
├── config/                        # YAML workflow configurations
│   ├── default.yaml               # URL summarization workflow
│   ├── translation_pipeline.yaml  # Extract → Summarize → Translate
│   └── llm_pipeline.yaml          # URL extraction with LLM processing
├── src/                           # Core library modules
│   ├── pipelines/                 # Pipeline factory and registry
│   │   ├── __init__.py
│   │   └── factory.py             # Create pipeline instances from config
│   ├── tasks/                     # Task builder and type registry
│   │   ├── __init__.py
│   │   └── builder.py             # Wrap pipelines in Task objects
│   ├── workflows/                 # Workflow composition and execution
│   │   ├── __init__.py
│   │   ├── composer.py            # Assemble tasks into workflows
│   │   └── runner.py              # Execute and schedule workflows
│   └── utils/                     # Shared utilities
│       ├── __init__.py
│       ├── config.py              # YAML loading and validation
│       └── logging.py             # Logging configuration
├── scripts/                       # CLI entry points
│   ├── run_workflow.py            # One-shot workflow execution
│   └── schedule_workflow.py       # Cron-scheduled execution
├── examples/                      # Runnable example scripts
│   ├── basic_summarization.py     # Single-pipeline workflow
│   ├── url_extraction_pipeline.py # URL → Summarize pipeline
│   ├── multi_step_pipeline.py     # Extract → Summarize → Translate
│   └── programmatic_workflow.py   # Config-driven composition
└── tests/                         # Unit tests
    ├── test_config.py
    ├── test_pipeline_factory.py
    ├── test_task_builder.py
    └── test_workflow_composer.py
```

**Why this structure?** This follows a data processing/ETL pipeline layout: `src/pipelines/` holds the individual processing components, `src/tasks/` handles data routing and filtering, and `src/workflows/` manages composition and execution. Configuration lives in `config/`, entry points in `scripts/`, and examples demonstrate each pattern independently.

---

## Configuration

Workflows are defined in YAML files with three sections:

### Configuration File Format

```yaml
pipelines:
  textractor:
    type: textractor
    paragraphs: true

  summarizer:
    type: summary
    path: sshleifer/distilbart-cnn-12-6
    minlength: 30
    maxlength: 150

tasks:
  - pipeline: textractor
    type: url

  - pipeline: summarizer
    type: task

workflow:
  name: url-summarization
  batch: 10
```

### Key Parameters

| Parameter | Section | Description | Default |
|-----------|---------|-------------|---------|
| `type` | pipelines | Pipeline class name (`textractor`, `summary`, `translation`, `llm`) | required |
| `path` | pipelines | HuggingFace model path for the pipeline | model default |
| `pipeline` | tasks | Name of a pipeline defined in the `pipelines` section | — |
| `type` | tasks | Task type (`task`, `url`, `file`) controlling input filtering | `task` |
| `select` | tasks | Regex pattern to filter inputs | `None` |
| `merge` | tasks | Multi-action merge strategy (`hstack`, `vstack`, `concat`) | `hstack` |
| `concurrency` | tasks | Execution mode (`thread`, `process`, or null) | `null` |
| `batch` | workflow | Elements per processing batch | `100` |
| `workers` | workflow | Concurrent workers for parallel execution | auto |
| `name` | workflow | Workflow identifier for logging | — |

### Supported Pipeline Types

| Type | Description | Key Parameters |
|------|-------------|----------------|
| `textractor` | Extract text from files and URLs | `sentences`, `paragraphs`, `sections`, `backend` |
| `summary` | Abstractive text summarization | `path` (model), `minlength`, `maxlength` |
| `translation` | Multi-language translation | `path` (model), auto-detects source language |
| `llm` | LLM text generation | `path` (model), `method` (framework) |
| `labels` | Zero-shot text classification | `path` (model) |
| `entity` | Named entity recognition | `path` (model) |
| `similarity` | Semantic text similarity | `path` (model) |

### Task Types

| Type | Description |
|------|-------------|
| `task` | Processes all input elements |
| `url` | Filters for URL-formatted inputs only |
| `file` | Filters for existing local file paths only |

---

## Detailed Usage

### Step-by-Step Guide

**1. Define Pipelines** — Choose which NLP operations to include:

```python
from txtai.pipeline import Summary, Textractor, Translation

textractor = Textractor(paragraphs=True)
summary = Summary("sshleifer/distilbart-cnn-12-6")
translate = Translation()
```

**2. Create Tasks** — Wrap pipelines with data routing:

```python
from txtai.workflow import Task, UrlTask

extract_task = UrlTask(action=textractor)    # Only processes URLs
summarize_task = Task(action=summary)        # Processes everything
translate_task = Task(action=translate)       # Processes everything
```

**3. Compose the Workflow** — Chain tasks in order:

```python
from txtai.workflow import Workflow

workflow = Workflow(
    tasks=[extract_task, summarize_task, translate_task],
    batch=10,
    name="extract-summarize-translate",
)
```

**4. Execute** — Run on input data:

```python
results = list(workflow(["https://example.com/article"]))
```

**5. Schedule (optional)** — Run on a cron schedule:

```python
workflow.schedule(cron="0 * * * *", elements=urls, iterations=24)
```

### Advanced Options

**Custom functions as actions:**

```python
def uppercase(texts):
    return [t.upper() for t in texts]

task = Task(action=uppercase)
```

**Multiple actions per task with merging:**

```python
# Run summary and translation in parallel, merge results column-wise
task = Task(action=[summary, translate], merge="hstack", concurrency="thread")
```

**CLI flags:**

| Flag | Description |
|------|-------------|
| `--config` | Path to YAML configuration |
| `--input` | Space-separated input elements |
| `--input-file` | File with one input per line |
| `--output` | Write JSON results to file |
| `--log-level` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `--cron` | Cron expression (schedule script only) |
| `--iterations` | Max scheduled runs (schedule script only) |

---

## Development

### Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

### Code Style

The project uses type hints throughout and follows standard Python conventions. Docstrings use Google style with Args/Returns/Raises sections.

---

## References

- [txtai GitHub Repository](https://github.com/neuml/txtai)
- [txtai Workflow Documentation](https://neuml.github.io/txtai/workflow/)
- [txtai Task Reference](https://neuml.github.io/txtai/workflow/task/)
- [txtai Pipeline Documentation](https://neuml.github.io/txtai/pipeline/)

---

## License

MIT
