import asyncio
import sys

from copilot import CopilotClient, SessionEventType
from copilot.session import PermissionHandler
from copilot.session_events import AssistantMessageData

"""
To run:
uv run 02_streaming_response.py

This will:

1. Initialize copilot client
2. Create a new session with selecting any model and give approve all permissions with streaming messages
3. Register an event handler which would write any delta produced by the model and then flush standard output
4. Make a model call with a prompt
5. Stop the client once done.
"""


async def main():
    print("Streaming messages example")
    # Init the client
    client = CopilotClient(mode="coding-agent")
    await client.start()

    # Create a conversation session with auto model selection and give
    # auto approve permissions
    session = await client.create_session(
        model="auto",
        permissions={"on_request": PermissionHandler.approve_all},
        # Adding this flag enables streaming messages behavior
        events={"streaming": True},
    )

    # Inner function that takes an event and checks if there is a delta message
    # If yes, writes it to standard output and then flushes so that the next message delta
    # does not have remnants from older text in standard output.
    def handle_event(event):
        if event.type == SessionEventType.ASSISTANT_MESSAGE_DELTA:
            sys.stdout.write(event.data.delta_content)
            sys.stdout.flush()
        if event.type == SessionEventType.SESSION_IDLE:
            print()

    # registers event handler in the session
    session.on(handle_event)
    # This makes a model call and waits for the processing to finish
    await session.send_and_wait("Tell me a poem about software testers")

    # Cleanup and stop the client
    await client.stop()


if __name__ == "__main__":
    asyncio.run(main())
