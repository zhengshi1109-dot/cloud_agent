import asyncio
import subprocess
import os
from pathlib import Path

async def run_aider(
    session_workspace: Path,
    prompt: str,
    base_url: str,
    api_key: str,
    model_name: str
):
    env = os.environ.copy()
    env["OPENAI_API_KEY"] = api_key
    env["OPENAI_API_BASE"] = base_url

    cmd = [
        "aider",
        "--yes",
        "--no-show-model-warnings",
        "--model", model_name,
        "--message", prompt
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(session_workspace),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=env
    )

    async for line in proc.stdout:
        yield line.decode("utf-8", errors="replace")
    await proc.wait()
