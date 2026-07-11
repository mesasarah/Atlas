from app.tools.python_executor import PythonExecutorTool
from app.tools.http_request import HttpRequestTool
from app.tools.web_search import WebSearchTool
from app.tools.csv_tool import CsvAnalyzeTool

# Add new tool classes here - this is the only line that needs to change
# when a new file is dropped into app/tools/.
TOOL_CLASSES = [
    PythonExecutorTool,
    HttpRequestTool,
    WebSearchTool,
    CsvAnalyzeTool,
]

TOOL_REGISTRY = {cls.key: cls() for cls in TOOL_CLASSES}


def get_tool(key: str):
    tool = TOOL_REGISTRY.get(key)
    if not tool:
        raise KeyError(f"Unknown tool: {key}")
    return tool


def list_tools():
    return [
        {
            "key": t.key,
            "name": t.name,
            "description": t.description,
            "input_schema": t.input_schema,
            "dangerous": t.dangerous,
        }
        for t in TOOL_REGISTRY.values()
    ]
