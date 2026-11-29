import asyncio

from copilot import CopilotClient
from copilot.session import PermissionHandler
from copilot.session_events import AssistantMessageData


async def main():
    print("Hello from copilot-sdk!")
    client = CopilotClient(mode="coding-agent")
    await client.start()

    session = await client.create_session(
        model="auto", permissions={"on_request": PermissionHandler.approve_all}
    )
    response = await session.send_and_wait("What is 2 + 2?")
    if response and isinstance(response.data, AssistantMessageData):
        print(response.data.content)

    await client.stop()


if __name__ == "__main__":
    asyncio.run(main())
