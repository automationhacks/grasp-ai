import asyncio

from copilot import CopilotClient
from copilot.session import PermissionHandler
from copilot.session_events import AssistantMessageData

"""
To run:
uv run 01_send_message.py

This will:

1. Initialize copilot client
2. Create a new session with selecting any model and give approve all permissions
3. Make a model call with a prompt
4. If response is present, it would print the content
5. Stop the client once done.
"""


async def main():
    print("Hello from copilot-sdk!")
    # Init the client
    client = CopilotClient(mode="coding-agent")
    await client.start()

    # Create a conversation session with auto model selection and give
    # auto approve permissions
    session = await client.create_session(
        model="auto", permissions={"on_request": PermissionHandler.approve_all}
    )

    # This makes a model call and waits for the processing to finish
    response = await session.send_and_wait("What is 2 + 2?")

    # Checks if response is of message data type and print
    if response and isinstance(response.data, AssistantMessageData):
        print(response.data.content)

    # Cleanup and stop the client
    await client.stop()


if __name__ == "__main__":
    asyncio.run(main())
