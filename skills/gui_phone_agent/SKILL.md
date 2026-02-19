---
name: gui_phone_agent
description: Execute smartphone tasks via natural language using the ADB App Agent. Trigger when user sends "/gui {task}" to perform actions on Android devices (open apps, navigate, search, create content, etc.). The agent understands natural language and uses 50+ atomic capabilities within mobile apps.
---

# GUI Phone Agent Skill

This skill connects the OpenClaw `/gui` command to the aos-host-agent's ADB App Agent MCP server, enabling direct control of Android devices via natural language.

## How It Works

1. User sends `/gui {task}` (e.g., `/gui 打开飞书并查看消息`)
2. Skill parses the task and device selection
3. Skill invokes the MCP server's `adb_app_agent` tool
4. MCP server executes the task on the connected Android device
5. Results (or errors) are returned to the user

## Quick Start

The skill automatically uses the MCP server defined in `aos-host-agent/mcp.json`. Before using, ensure:

1. **ADB is running** and device is connected: `adb devices`
2. **MCP server is running** (or will be spawned on demand)
3. **Aos-host-agent** is in the workspace at expected path

If the MCP server is not running, the skill will attempt to start it using the command from `mcp.json`.

## Script Usage

The main script `scripts/execute_gui_task.py` handles:

- Parsing `/gui` commands
- Listing connected devices (or selecting default)
- Calling the MCP server via stdio
- Formatting and returning results

### Command Format

```
/gui {task_description}
```

Examples:

- `/gui 打开飞书`
- `/gui 在微信中给妈妈发消息说晚上回家吃饭`
- `/gui 打开相机拍张照`
- `/gui 在浏览器中搜索明天上海的天气`

## Device Selection

By default, the skill uses the first connected device (from `adb devices`). If multiple devices are connected, the skill will either:

1. Use a configured default device ID (if set in config)
2. Let the user specify in the task description implicitly (advanced)
3. Prompt the user to clarify (configurable)

## MCP Server Configuration

The MCP server configuration is stored in `aos-host-agent/mcp.json`. The skill reads this to start the server if needed.

Key settings:

- `command`: Usually `uv run ...`
- `args`: Python module path for the MCP server
- `env.AOS_PHONE_USER_ID`: User identifier

## Error Handling

Common errors:

- **No device connected**: Run `adb devices` to check connection
- **MCP server failed to start**: Check `aos-host-agent` installation and dependencies
- **Task execution timeout**: Increase `max_steps` in config or simplify task
- **App not found**: Ensure the app is installed on the device

## Configuration Override

You can override default behavior by editing `references/config_override.yaml` (if created). This allows setting:

**API Keys (Required)**
The ADB App Agent requires API keys for LLM providers. Add them under `api_keys`:

```yaml
api_keys:
    stepcloud: "your_stepcloud_api_key_here"
    stepfun: "your_stepfun_api_key_here"
    models_proxy: "your_models_proxy_api_key_here"
```

Alternatively, set these environment variables in your shell before starting OpenClaw Gateway:

- `STEPCLOUD_API_KEY`
- `STEPFUN_API_KEY`
- `MODELS_PROXY_API_KEY`

**Other overrides**:

- `device_id`: Default device ID (or `auto` for first connected)
- `max_steps`: Maximum agent steps before timeout

## Troubleshooting

### ADB command not found

Ensure Android SDK Platform Tools are installed and `adb` is in PATH. On macOS, you can install via `brew install android-platform-tools`.

### MCP server fails to start

Check that `aos-host-agent` is present and dependencies are installed. Run `uv sync` inside `aos-host-agent` directory.

### No device connected

Ensure Android SDK Platform Tools are installed and `adb` is in PATH. On macOS, you can install via `brew install android-platform-tools`.

### MCP server fails to start

Check that `aos-host-agent` is present and dependencies are installed. Run `uv sync` inside `aos-host-agent` directory.

### No device connected

Run `adb devices` and ensure your device is listed and authorized.

## Implementation Notes

- The skill communicates with the MCP server via stdio (JSON-RPC-like)
- The MCP server uses FastMCP framework
- Agent execution is asynchronous; the skill waits for completion
- All intermediate logs and screenshots are stored per server_config
