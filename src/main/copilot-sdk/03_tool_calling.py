import asyncio
import random
import sys

from copilot import CopilotClient, PermissionHandler, SessionEventType, define_tool
from pydantic import BaseModel, Field


class GetWeatherParams(BaseModel):
    city: str = Field(description="The name of the city to get weather for")


@define_tool(description="Get the current weather for a city")
async def get_weather(params: GetWeatherParams) -> dict:
    city = params.city
    # In a real app, make a real weather API call here
    conditions = ["sunny", "cloudy", "rainy", "partly cloudy"]
    temp = random.randint(50, 80)
    condition = random.choice(conditions)
    return {"city": city, "temperature": f"{temp}F", "condition": condition}


async def main():
    client = CopilotClient(mode="coding-agent")
    await client.start()

    session = await client.create_session(
        model="auto",
        permissions={"on_request": PermissionHandler.approve_all},
        events={"streaming": True},
        # Define tools that this session can use.
        tools={"definitions": [get_weather]},
    )

    def handle_event(event):
        if event.type == SessionEventType.ASSISTANT_MESSAGE_DELTA:
            sys.stdout.write(event.data.delta_content)
            sys.stdout.flush()
        if event.type == SessionEventType.SESSION_IDLE:
            print()

    session.on(handle_event)
    await session.send_and_wait("What is the weather like in Bangalore and Delhi?")
    await client.stop()


if __name__ == "__main__":
    asyncio.run(main())
