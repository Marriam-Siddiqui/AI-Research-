import asyncio
import traceback
from app.services.agent import AgentService

async def main() -> None:
    agent = AgentService()
    print('agent created')
    try:
        reply, calls = await agent.run('Give me a short real-world summary of how AI agents work today')
        print('reply:', reply)
        print('calls:', calls)
    except Exception:
        traceback.print_exc()

asyncio.run(main())
