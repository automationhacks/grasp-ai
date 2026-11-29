import asyncio

from copilot import CopilotClient, PermissionHandler, SessionEventType
from copilot.session_events import (
    AssistantMessageData,
    SessionEvent,
    ToolExecutionCompleteData,
    ToolExecutionStartData,
)


async def main():
    client = CopilotClient(mode="coding-agent")
    await client.start()

    session = await client.create_session(
        model="auto",
        permissions={"on_request": PermissionHandler.approve_all},
        mcp={
            "servers": {
                # Add a local MCP server using stdio
                "weather-mcp-server": {
                    "type": "local",
                    "command": "python",
                    "args": ["weather_mcp.py"],
                    "env": {"DEBUG": "true"},
                    "working_directory": "./mcp/",
                    "tools": ["*"],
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
    response = await session.send_and_wait("What is the weather in new york?")
    if response and isinstance(response.data, AssistantMessageData):
        print(response.data.content)

    # Should call remote MCP server over HTTP
    response = await session.send_and_wait("List my recent Github notifications")
    if response and isinstance(response.data, AssistantMessageData):
        print(response.data.content)

    await client.stop()


if __name__ == "__main__":
    asyncio.run(main())
