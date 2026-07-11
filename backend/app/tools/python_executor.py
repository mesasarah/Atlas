import asyncio
import tempfile
import os

from app.tools.base import BaseTool, ToolResult

DOCKER_IMAGE = "python:3.11-slim"
CONTAINER_TIMEOUT = 30  # seconds


class PythonExecutorTool(BaseTool):
    key = "python_executor"
    name = "Python Executor"
    description = "Executes a Python snippet inside an isolated, network-disabled Docker container and returns stdout/stderr."
    dangerous = True
    input_schema = {
        "type": "object",
        "properties": {"code": {"type": "string"}},
        "required": ["code"],
    }

    async def run(self, params: dict) -> ToolResult:
        code = params.get("code", "")
        if not code:
            return ToolResult(False, error="No code provided")

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = os.path.join(tmpdir, "script.py")
            with open(script_path, "w") as f:
                f.write(code)

            cmd = [
                "docker", "run", "--rm",
                "--network", "none",
                "--memory", "256m",
                "--cpus", "1",
                "--pids-limit", "128",
                "-v", f"{tmpdir}:/sandbox:ro",
                "-w", "/sandbox",
                DOCKER_IMAGE,
                "python", "script.py",
            ]

            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                try:
                    stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=CONTAINER_TIMEOUT)
                except asyncio.TimeoutError:
                    proc.kill()
                    return ToolResult(False, error=f"Execution timed out after {CONTAINER_TIMEOUT}s")

                if proc.returncode != 0:
                    return ToolResult(False, error=stderr.decode("utf-8", errors="replace")[:4000])

                return ToolResult(True, output={"stdout": stdout.decode("utf-8", errors="replace")[:8000]})
            except FileNotFoundError:
                return ToolResult(
                    False,
                    error="Docker binary not found on host. This tool requires Docker to be installed "
                          "and the Docker socket mounted into the backend container (see docker-compose.yml).",
                )
