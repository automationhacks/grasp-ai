import asyncio

from copilot import CopilotClient, PermissionHandler
from copilot.session_events import AssistantMessageData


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
                    "args": ["./mcp/weather_mcp.py"],
                    "env": {"DEBUG": "true"},
                    "working_directory": "./mcp/servers",
                    "tools": ["*"],
                    "timeout": 30000,
                },
                "github": {
                    "type": "http",
                    "url": "https://api.githubcopilot.com/mcp/",
                    "headers": {"Authorization": "Bearer ${TOKEN}"},
                    "tools": ["*"],
                },
            }
        },
    )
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
