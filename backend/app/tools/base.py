from abc import ABC, abstractmethod
from typing import Any


class ToolResult:
    def __init__(self, success: bool, output: Any = None, error: str | None = None):
        self.success = success
        self.output = output
        self.error = error

    def to_dict(self):
        return {"success": self.success, "output": self.output, "error": self.error}


class BaseTool(ABC):
    """
    Every tool implements this interface. To add a new tool:
      1. Create a new file in app/tools/, subclass BaseTool.
      2. Set `key`, `name`, `description`, `input_schema`, `dangerous`.
      3. Implement `run`.
      4. Import it in app/tools/registry.py's TOOL_CLASSES list.
    That's the entire integration surface — no other file needs to change.
    """

    key: str = "base"
    name: str = "Base Tool"
    description: str = ""
    input_schema: dict = {}
    dangerous: bool = False  # if True, nodes using this tool default to requires_approval

    @abstractmethod
    async def run(self, params: dict) -> ToolResult:
        ...
