#!/usr/bin/env python3
"""
Execute GUI phone tasks via the ADB App Agent MCP server.

Supports both CLI testing and OpenClaw gateway integration (stdin JSON).
"""

import asyncio
import json
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

WORKSPACE_ROOT = Path(__file__).parent.parent.parent.parent.absolute()
AGENT_SRC_PATH = WORKSPACE_ROOT / "aos-host-agent"
sys.path.insert(0, str(AGENT_SRC_PATH))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def find_adb_executable() -> Optional[str]:
    adb_paths = [
        "adb",
        str(Path.home() / "Library" / "Android" / "sdk" / "platform-tools" / "adb"),
        "/usr/local/bin/adb",
        "/opt/homebrew/bin/adb",
    ]
    for path in adb_paths:
        if Path(path).exists() or (path == "adb" and shutil.which("adb")):
            return path
    return None


def get_connected_devices() -> list[str]:
    adb = find_adb_executable()
    if not adb:
        logger.error("ADB not found.")
        return []
    try:
        result = subprocess.run(
            [adb, "devices"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        devices = []
        for line in result.stdout.splitlines()[1:]:
            line = line.strip()
            if line and "\t" in line:
                device_id = line.split("\t")[0].strip()
                if device_id and device_id != "List of devices attached":
                    devices.append(device_id)
        return devices
    except Exception as e:
        logger.error(f"Failed to get ADB devices: {e}")
        return []


def load_config_override() -> dict:
    override_path = Path(__file__).parent.parent / "references" / "config_override.yaml"
    if override_path.exists():
        try:
            import yaml
            with open(override_path) as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            logger.warning(f"Failed to load config override: {e}")
    return {}


def select_device(devices: list[str]) -> str:
    if not devices:
        raise RuntimeError("No Android devices connected")
    return devices[0]


async def execute_gui_task(task: str, device_id: Optional[str] = None, max_steps: Optional[int] = None) -> dict:
    """
    Execute a GUI task on an Android device via the MCP server.

    Returns a dict with status, result/error, and device_id.
    """
    devices = get_connected_devices()
    if device_id is None:
        device_id = select_device(devices)
    elif device_id not in devices:
        return {
            "status": "error",
            "error": f"Device {device_id} not found. Connected: {', '.join(devices) if devices else 'none'}",
            "device_id": device_id,
        }

    # Prepare environment for MCP server: include adb in PATH
    server_env = os.environ.copy()
    adb_path = find_adb_executable()
    if adb_path:
        adb_dir = str(Path(adb_path).parent)
        server_env["PATH"] = adb_dir + os.pathsep + server_env.get("PATH", "")

    # Ensure agents_v5 is importable
    pythonpath = server_env.get("PYTHONPATH", "")
    if str(AGENT_SRC_PATH) not in pythonpath:
        server_env["PYTHONPATH"] = str(AGENT_SRC_PATH) + (os.pathsep + pythonpath if pythonpath else "")

    # Inject API keys from config override or environment with fallbacks
    override_cfg = load_config_override()
    api_keys = override_cfg.get("api_keys", {})

    stepcloud_key = (
        api_keys.get("stepcloud") or
        os.environ.get("STEPCLOUD_API_KEY") or
        os.environ.get("STEPCLOUD_PROD_AUTH_TOKEN") or
        ""
    )
    stepfun_key = (
        api_keys.get("stepfun") or
        os.environ.get("STEPFUN_API_KEY") or
        ""
    )
    models_proxy_key = (
        api_keys.get("models_proxy") or
        os.environ.get("MODELS_PROXY_API_KEY") or
        os.environ.get("STEPCAST_API_KEY") or
        os.environ.get("STEPCAST_AUTH_TOKEN") or
        ""
    )

    logger.info(f"API keys: STEPCLOUD={'yes' if stepcloud_key else 'no'}, STEPFUN={'yes' if stepfun_key else 'no'}, MODELS_PROXY={'yes' if models_proxy_key else 'no'}")

    server_env["STEPCLOUD_API_KEY"] = stepcloud_key
    server_env["STEPFUN_API_KEY"] = stepfun_key
    server_env["MODELS_PROXY_API_KEY"] = models_proxy_key

    # Use the aos-host-agent virtual environment Python directly
    venv_python = AGENT_SRC_PATH / ".venv" / "bin" / "python"
    python_exec = str(venv_python) if venv_python.exists() else sys.executable

    server_params = StdioServerParameters(
        command=python_exec,
        args=[
            "-m",
            "agents_v5.tools.mcp_servers.adb_mcp_server",
        ],
        env=server_env,
    )

    try:
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                logger.info("Initializing MCP session...")
                await session.initialize()
                logger.info("MCP session initialized")

                tools = await session.list_tools()
                logger.info(f"Server has {len(tools.tools)} tools")
                adb_tool = next((t for t in tools.tools if t.name == "adb_app_agent"), None)
                if not adb_tool:
                    return {"status": "error", "error": "adb_app_agent tool not found on server", "device_id": device_id}

                arguments = {
                    "device_id": device_id,
                    "task": task,
                    "reset": False,
                }
                if max_steps is not None:
                    arguments["max_steps"] = max_steps

                logger.info(f"Calling adb_app_agent on device {device_id}")
                result = await session.call_tool("adb_app_agent", arguments)

                if result.content and len(result.content) > 0:
                    first_content = result.content[0]
                    output = getattr(first_content, "text", str(first_content))
                else:
                    output = "No content returned"

                return {
                    "status": "success",
                    "result": output,
                    "device_id": device_id,
                }

    except Exception as e:
        logger.exception("Execution failed")
        return {
            "status": "error",
            "error": str(e),
            "device_id": device_id if 'device_id' in locals() else "unknown",
        }


def main():
    # CLI mode: if arguments provided, run as CLI
    if len(sys.argv) > 1:
        import argparse
        parser = argparse.ArgumentParser(description="Execute GUI task via ADB App Agent")
        parser.add_argument("task", help="Natural language task to execute")
        parser.add_argument("--device", help="Specific device ID")
        parser.add_argument("--max-steps", type=int, help="Override max steps")
        parser.add_argument("--verbose", "-v", action="store_true")
        args = parser.parse_args()

        level = logging.INFO if args.verbose else logging.WARNING
        logging.basicConfig(
            level=level,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )
        result = asyncio.run(execute_gui_task(args.task, args.device, args.max_steps))
        if isinstance(result, dict):
            print(json.dumps(result, ensure_ascii=False))
        else:
            print(result)
        return

    # Gateway mode: read JSON from stdin, output JSON to stdout
    logging.basicConfig(
        level=logging.WARNING,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    try:
        input_line = sys.stdin.readline()
        if not input_line:
            logger.error("No input received")
            sys.exit(1)

        data = json.loads(input_line)
        message = data.get("message", "")
        logger.info(f"Received message: {message[:100]}...")

        if message.startswith("/gui "):
            task = message[5:].strip()
        else:
            task = message.strip()

        if not task:
            result = {"status": "error", "error": "Empty task"}
        else:
            result = asyncio.run(execute_gui_task(task))

        print(json.dumps(result, ensure_ascii=False))
        sys.stdout.flush()

    except Exception as e:
        logger.exception("Gateway execution failed")
        error_result = {"status": "error", "error": str(e)}
        print(json.dumps(error_result, ensure_ascii=False))
        sys.stdout.flush()
        sys.exit(1)


if __name__ == "__main__":
    main()
