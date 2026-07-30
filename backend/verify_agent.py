import asyncio
from app.services.agent import AgentService


async def main() -> None:
    service = AgentService()
    reply, calls = await service.run(
        "Research the latest AI developments and summarize them in a short update for Slack."
    )
    print(reply)
    print("calls", len(calls))


if __name__ == "__main__":
    asyncio.run(main())
