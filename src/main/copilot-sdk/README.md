# Grasp Copilot SDK

## Setup

```bash
uv sync
uv add microsoft-copilot-sdk
uv run python -m copilot download-runtime --in-process
```

## Concepts

- Copilot runtime can be started in a separate process either locally or on a server and one or more app can connect to it, this can be useful if you want to only restart the python app without impacting the runtime.
- Copilot sdk can also run a copilot runtime and manage it for you, or you can choose to run it standalone if required. Read [this](https://github.com/microsoft/copilot-sdk/blob/main/docs/getting-started.md#connecting-the-sdk-to-the-runtime-server) to know more.

## Resources

- These examples follow the [getting-started](https://github.com/microsoft/copilot-sdk/blob/main/docs/getting-started.md) doc on copilot-sdk repo
- To dive deeper into MCP, read [mcp.md](https://github.com/microsoft/copilot-sdk/blob/main/docs/features/mcp.md)
