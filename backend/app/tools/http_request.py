import httpx

from app.tools.base import BaseTool, ToolResult


class HttpRequestTool(BaseTool):
    key = "http_request"
    name = "HTTP Request"
    description = "Makes an HTTP request to a given URL and returns status code and body."
    dangerous = False
    input_schema = {
        "type": "object",
        "properties": {
            "url": {"type": "string"},
            "method": {"type": "string", "default": "GET"},
            "headers": {"type": "object"},
            "json_body": {"type": "object"},
        },
        "required": ["url"],
    }

    async def run(self, params: dict) -> ToolResult:
        url = params.get("url")
        method = params.get("method", "GET").upper()
        headers = params.get("headers") or {}
        json_body = params.get("json_body")

        if not url:
            return ToolResult(False, error="No url provided")

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.request(method, url, headers=headers, json=json_body)
                body = resp.text[:8000]
                return ToolResult(
                    True,
                    output={"status_code": resp.status_code, "body": body},
                )
        except httpx.HTTPError as e:
            return ToolResult(False, error=str(e))
