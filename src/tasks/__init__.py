"""
Task wrappers that control data flow through workflow steps.

Task types:
- Task: Base wrapper for any callable action
- UrlTask: Filters and processes URL-format inputs
- FileTask: Filters and processes local file path inputs
"""

from src.tasks.builder import build_task, build_tasks

__all__ = ["build_task", "build_tasks"]
