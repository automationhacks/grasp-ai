import asyncio

from copilot import CopilotClient, PermissionHandler, SessionEventType, ToolSet
from copilot.session_events import (
    AssistantMessageData,
    SessionEvent,
    ToolExecutionCompleteData,
    ToolExecutionStartData,
)

LOCAL_FORECAST_TOOL = "weather-mcp-server-get_forecast"


async def main():
    client = CopilotClient(
        mode="coding-agent",
        # Sdk can configure open telemetry and propogate W3C Trace Context between the sdk and runtime.
        observability={
            "telemetry": {
                # Configures to output telemetry to a local file
                # can alternatively also be configured to write
                # to an endpoint
                # "file_path": "./traces.jsonl",
                # "exporter_type": "file",
                # Configure to push data to a locally hosted graphana instance on docker
                "otlp_endpoint": "http://localhost:4318"
            }
        },
    )
    await client.start()

    session = await client.create_session(
        model="auto",
        permissions={"on_request": PermissionHandler.approve_all},
        tools={"available_tools": ToolSet().add_mcp(LOCAL_FORECAST_TOOL)},
        mcp={
            "servers": {
                # Add a local MCP server using stdio
                "weather-mcp-server": {
                    "type": "local",
                    "command": "python",
                    "args": ["weather_mcp.py"],
                    "env": {"DEBUG": "true"},
                    "working_directory": "./mcp/",
                    # Use below syntax to allow access to all the tools
                    # "tools": ["*"],
                    "tools": ["get_forecast"],
                    "timeout": 30000,
                },
                "github": {
                    "type": "http",
                    "url": "https://api.githubcopilot.com/mcp/",
                    "headers": {"Authorization": "Bearer ${TOKEN}"},
                    "tools": ["*"],
                },
            },
            # We can disable an MCP server by using 'disabled_servers'
            "disabled_servers": ["github"],
        },
    )

    def handle_event(event: SessionEvent) -> None:
        if event.type == SessionEventType.TOOL_EXECUTION_START and isinstance(
            event.data, ToolExecutionStartData
        ):
            data = event.data
            print(
                f"\n[TOOL START] id={data.tool_call_id}"
                f" tool={data.tool_name}"
                f" server={data.mcp_server_name}"
                f" mcp_tool={data.mcp_tool_name}"
                f" args={data.arguments!r}"
            )
        elif event.type == SessionEventType.TOOL_EXECUTION_COMPLETE and isinstance(
            event.data, ToolExecutionCompleteData
        ):
            data = event.data
            print(
                f"\n[TOOL COMPLETE] id={data.tool_call_id}"
                f" success={data.success}"
                f"\nresult={data.result!r}"
                f"\nerror={data.error!r}"
            )

    session.on(handle_event)

    # Should call local MCP server over stdio
    response = await session.send_and_wait(
        "Call the local weather server's get_forecast tool with "
        "latitude=40.7128 and longitude=-74.0060. "
        "Answer using its result. If unavailable, report the failure; "
        "do not answer from memory."
    )
    if response and isinstance(response.data, AssistantMessageData):
        print(response.data.content)

    # Should call remote MCP server over HTTP
    response = await session.send_and_wait("List my recent Github notifications")
    if response and isinstance(response.data, AssistantMessageData):
        print(response.data.content)

    await client.stop()


if __name__ == "__main__":
    asyncio.run(main())
